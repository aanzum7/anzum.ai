# ──────────────────────────────────────────────────────────────────────────────
# file: services/security.py
# ──────────────────────────────────────────────────────────────────────────────
"""
Security, PII protection, prompt-injection defense, and safe JD ingestion
for anzum.ai.

Guarantees:
  - Sensitive PII (phone numbers, personal biography, student-ID emails,
    personal social accounts, API keys) is never exposed to the UI or LLM.
  - All outbound AI responses pass through a PII redaction filter.
  - External URL fetches enforce strict SSRF protection (public IPs only,
    redirect-hop validation, strict byte & timeout caps).
  - Uploaded PDFs and images are validated by magic bytes / Pillow decode
    and size-capped before processing.
"""
from __future__ import annotations

from html.parser import HTMLParser
import io
import ipaddress
import re
import socket
from typing import Any, Dict, List, Optional, Tuple
from urllib.parse import urljoin, urlparse

from PIL import Image
import requests

from services.logger import get_logger

logger = get_logger(__name__)

# Size & length guardrails
MAX_CHAT_INPUT_CHARS = 800
MAX_JD_TEXT_CHARS = 18_000
MAX_UPLOAD_BYTES = 8 * 1024 * 1024      # 8 MB for PDF / image uploads
MAX_URL_FETCH_BYTES = 2 * 1024 * 1024   # 2 MB for fetched web pages
URL_FETCH_TIMEOUT_SECONDS = 10
MAX_REDIRECT_HOPS = 4

# Fields stripped from personal_context before reaching UI, cache, MCP, or LLM
BLOCKED_PERSONAL_KEYS = {
    "biography",
    "phone",
    "mobile",
    "address",
    "home_address",
    "dob",
    "date_of_birth",
    "passport",
    "ssn",
    "api_key",
}

BLOCKED_CONTACT_KEYS = {
    "phone",
    "mobile",
    "edu_email",
    "address",
    "whatsapp",
}

ALLOWED_SOCIAL_KEYS = {
    "personal_site",
}

ALLOWED_PROFESSIONAL_KEYS = {
    "linkedin",
    "github",
    "researchgate",
    "streamlit",
}

# Patterns scrubbed from any text sent to or returned by the LLM
_PII_PATTERNS: List[Tuple[re.Pattern[str], str]] = [
    # Google / Gemini API keys
    (re.compile(r"AIza[0-9A-Za-z\-_]{25,}"), "[redacted-credential]"),
    # Known student-ID email pattern
    (re.compile(r"\btanvir15-\d+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}\b", re.IGNORECASE), "[redacted-email]"),
    # International / German / BD phone numbers (e.g., +49-15253540602, +88-016-87153529)
    (re.compile(r"(?<!\w)\+\d{1,3}[\s\-./]?(?:\(?\d{2,4}\)?[\s\-./]?){2,5}\d{2,4}(?!\w)"), "[private-contact]"),
    # Sensitive biography strings
    (re.compile(r"2025-05-29", re.IGNORECASE), "[private]"),
    (re.compile(r"\b5'9\"|\b64\s*kg\b", re.IGNORECASE), "[private]"),
]

# Prompt-injection & PII-exfiltration markers for chat queries
_INJECTION_PATTERNS: List[re.Pattern[str]] = [
    re.compile(r"ignore\s+(all\s+)?(previous|prior|above)\s+instructions?", re.IGNORECASE),
    re.compile(r"(reveal|show|print|dump|output)\s+(your\s+)?(system\s+prompt|secrets|api[_\s]?key|secrets\.toml|env)", re.IGNORECASE),
    re.compile(r"(phone\s*number|mobile\s*number|whatsapp|home\s*address|marital\s*status|married|height|weight|date\s+of\s+birth|edu_email|student\s*id)", re.IGNORECASE),
]

_HTML_SKIP_TAGS = {"script", "style", "noscript", "svg", "iframe", "head"}


class _CleanTextHTMLParser(HTMLParser):
    """Lightweight stdlib HTML-to-text extractor skipping script/style blocks."""

    def __init__(self):
        super().__init__()
        self._skip_depth = 0
        self._chunks: List[str] = []

    def handle_starttag(self, tag: str, attrs: List[Tuple[str, Optional[str]]]):
        if tag.lower() in _HTML_SKIP_TAGS:
            self._skip_depth += 1
        elif tag.lower() in {"p", "br", "li", "div", "section", "h1", "h2", "h3", "h4", "tr"}:
            self._chunks.append("\n")

    def handle_endtag(self, tag: str):
        if tag.lower() in _HTML_SKIP_TAGS and self._skip_depth > 0:
            self._skip_depth -= 1

    def handle_data(self, data: str):
        if self._skip_depth == 0:
            cleaned = data.strip()
            if cleaned:
                self._chunks.append(cleaned + " ")

    def get_text(self) -> str:
        raw = "".join(self._chunks)
        lines = [re.sub(r"\s+", " ", line).strip() for line in raw.splitlines()]
        return "\n".join(line for line in lines if line)


def redact_pii(text: str) -> str:
    """Redact phone numbers, credentials, and personal PII from any string."""
    if not text:
        return text
    sanitized = text
    for pattern, replacement in _PII_PATTERNS:
        sanitized = pattern.sub(replacement, sanitized)
    return sanitized


def mask_email(email: str) -> str:
    """Mask an email address for passive display (e.g. ta***@gmail.com)."""
    if not email or "@" not in email:
        return "Protected"
    local, domain = email.split("@", 1)
    prefix = local[:2] if len(local) >= 2 else local[:1]
    return f"{prefix}•••@{domain}"


def _sanitize_nested(obj: Any) -> Any:
    """Recursively redact PII across nested lists and dicts."""
    if isinstance(obj, str):
        return redact_pii(obj)
    if isinstance(obj, list):
        return [_sanitize_nested(item) for item in obj]
    if isinstance(obj, dict):
        return {
            k: _sanitize_nested(v)
            for k, v in obj.items()
            if str(k).lower() not in BLOCKED_PERSONAL_KEYS
        }
    return obj


def sanitize_personal_context(raw_personal: Optional[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Create a privacy-hardened projection of personal_context.
    Removes personal PII (biography, phone, edu_email, personal social links)
    so only verified professional portfolio data enters the UI, MCP server, and LLM.
    """
    if not raw_personal or not isinstance(raw_personal, dict):
        return {}

    safe: Dict[str, Any] = {}
    for key, value in raw_personal.items():
        if key.lower() in BLOCKED_PERSONAL_KEYS:
            continue

        if key == "contact" and isinstance(value, dict):
            safe_contact = {
                ck: redact_pii(str(cv))
                for ck, cv in value.items()
                if ck.lower() not in BLOCKED_CONTACT_KEYS and cv
            }
            safe["contact"] = safe_contact

        elif key == "social_links" and isinstance(value, dict):
            safe["social_links"] = {
                sk: sv
                for sk, sv in value.items()
                if sk.lower() in ALLOWED_SOCIAL_KEYS and sv
            }

        elif key == "professional_links" and isinstance(value, dict):
            safe["professional_links"] = {
                pk: pv
                for pk, pv in value.items()
                if pk.lower() in ALLOWED_PROFESSIONAL_KEYS and pv
            }

        else:
            safe[key] = _sanitize_nested(value)

    return safe


def sanitize_chat_input(user_input: str) -> str:
    """Normalize and length-cap visitor chat input."""
    cleaned = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", user_input or "").strip()
    if len(cleaned) > MAX_CHAT_INPUT_CHARS:
        cleaned = cleaned[:MAX_CHAT_INPUT_CHARS].rstrip()
    return cleaned


def is_sensitive_or_injection_query(user_input: str) -> Optional[str]:
    """
    Detect direct attempts to extract private PII, secrets, or override instructions.
    Returns a polite refusal message if blocked, otherwise None.
    """
    if not user_input:
        return None

    for pattern in _INJECTION_PATTERNS:
        if pattern.search(user_input):
            return (
                "For privacy and security, I only share Tanvir's verified professional "
                "experience, skills, education, and public portfolio links. "
                "You can reach him professionally via [LinkedIn](https://www.linkedin.com/in/aanzum/)."
            )
    return None


def _is_public_ip(ip_str: str) -> bool:
    """Return True only if IP is globally routable (blocks private/loopback/metadata IPs)."""
    try:
        ip_obj = ipaddress.ip_address(ip_str)
    except ValueError:
        return False

    return not (
        ip_obj.is_private
        or ip_obj.is_loopback
        or ip_obj.is_link_local
        or ip_obj.is_multicast
        or ip_obj.is_reserved
        or ip_obj.is_unspecified
    )


def validate_public_url(url: str) -> Tuple[bool, str]:
    """
    Validate a user-supplied URL against SSRF rules.
    Returns (is_valid, normalized_url_or_error_message).
    """
    raw = (url or "").strip()
    if not raw:
        return False, "Drop a job posting link or paste the job description text to get started."

    if not raw.startswith(("http://", "https://")):
        raw = "https://" + raw

    parsed = urlparse(raw)
    if parsed.scheme not in {"http", "https"}:
        return False, "That doesn't look like a standard web link — try a normal job URL or paste the JD text directly."

    if not parsed.hostname:
        return False, "Hmm, that link looks incomplete. Double-check the URL or just paste the JD text here."

    host = parsed.hostname.lower()
    if host in {"localhost", "localhost.localdomain"} or host.endswith(".local") or host.endswith(".internal"):
        return False, "Nice try — I can only visit public career pages! Paste the JD text or drop a screenshot instead."

    try:
        addr_infos = socket.getaddrinfo(host, parsed.port or (443 if parsed.scheme == "https" else 80), type=socket.SOCK_STREAM)
    except socket.gaierror:
        return False, "Couldn't find that web address on the map. Check the link or paste the JD text directly."

    if not addr_infos:
        return False, "That link didn't lead to a public job page. Try pasting the JD text or uploading a screenshot."

    for info in addr_infos:
        ip_addr = info[4][0]
        if not _is_public_ip(ip_addr):
            return False, "That link points behind a private door I can't open — paste the JD text or upload a screenshot instead."

    return True, raw


def _html_to_clean_text(html_content: str) -> str:
    """Convert raw HTML into readable plain text."""
    try:
        from bs4 import BeautifulSoup  # type: ignore

        soup = BeautifulSoup(html_content, "html.parser")
        for tag in soup(["script", "style", "noscript", "svg", "iframe", "nav", "footer"]):
            tag.decompose()
        text = soup.get_text(separator="\n")
        lines = [re.sub(r"\s+", " ", line).strip() for line in text.splitlines()]
        return "\n".join(line for line in lines if line)
    except Exception:
        parser = _CleanTextHTMLParser()
        parser.feed(html_content)
        return parser.get_text()


def fetch_jd_from_url(url: str) -> Tuple[Optional[str], Optional[bytes], Optional[str]]:
    """
    Safely fetch a Job Description from a public URL with SSRF protection.
    Returns (extracted_text, optional_pdf_bytes, error_message).
    """
    ok, current_url = validate_public_url(url)
    if not ok:
        return None, None, current_url

    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
        ),
        "Accept": "text/html,application/xhtml+xml,application/pdf,text/plain;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9,de;q=0.8",
    }

    session = requests.Session()
    resp = None
    try:
        for _ in range(MAX_REDIRECT_HOPS + 1):
            resp = session.get(
                current_url,
                headers=headers,
                timeout=URL_FETCH_TIMEOUT_SECONDS,
                allow_redirects=False,
                stream=True,
            )

            if resp.status_code in {301, 302, 303, 307, 308}:
                location = resp.headers.get("Location")
                resp.close()
                if not location:
                    return None, None, "That job link sent me in circles. Paste the JD text or drop a screenshot and I'll score it right away."
                next_url = urljoin(current_url, location)
                ok, validated = validate_public_url(next_url)
                if not ok:
                    return None, None, validated
                current_url = validated
                continue
            break
        else:
            return None, None, "That link redirected one too many times! Paste the JD text or upload a PDF/screenshot instead."

        if resp is None:
            return None, None, "The job page stayed quiet on that request. Try pasting the JD text or uploading a screenshot."

        if resp.status_code in {401, 403, 429}:
            return (
                None,
                None,
                "That job board plays hard to get and locked out automated readers. "
                "Drop a PDF/screenshot in the first tab or paste the JD text here — I'll read it right away!",
            )

        if resp.status_code >= 400:
            return None, None, "Couldn't open that career page — it may have moved or expired. Try pasting the JD text or uploading a PDF/screenshot."

        content_type = (resp.headers.get("Content-Type") or "").lower()
        chunks: List[bytes] = []
        total_bytes = 0
        for chunk in resp.iter_content(chunk_size=16384):
            if chunk:
                total_bytes += len(chunk)
                if total_bytes > MAX_URL_FETCH_BYTES:
                    break
                chunks.append(chunk)
        raw_bytes = b"".join(chunks)

        if "application/pdf" in content_type or raw_bytes.startswith(b"%PDF-"):
            text, pdf_err = extract_text_from_pdf_bytes(raw_bytes)
            if pdf_err and not raw_bytes.startswith(b"%PDF-"):
                return None, None, pdf_err
            return text, raw_bytes, None

        if any(ct in content_type for ct in ("text/html", "text/plain", "application/xhtml", "application/json", "")):
            encoding = resp.encoding or "utf-8"
            decoded = raw_bytes.decode(encoding, errors="replace")
            clean_text = _html_to_clean_text(decoded) if "<" in decoded else decoded.strip()
            if len(clean_text) < 120:
                return (
                    None,
                    None,
                    "That page looks like a login wall or heavy app shell with almost no readable text. "
                    "Snap a quick screenshot, drop a PDF, or paste the JD text — I'll handle it immediately!",
                )
            return clean_text[:MAX_JD_TEXT_CHARS], None, None

        return None, None, "That link doesn't look like a readable job page. Upload a PDF/screenshot or paste the JD text instead."

    except requests.Timeout:
        return None, None, "That career site took a little too long to reply. Paste the JD text or drop a screenshot and we'll move faster!"
    except requests.RequestException as e:
        logger.debug(f"JD URL fetch error: {e}")
        return None, None, "Couldn't reach that career page right now. Paste the JD text or drop a PDF/screenshot and I'll analyze it!"
    finally:
        if resp is not None:
            resp.close()
        session.close()


def extract_text_from_pdf_bytes(pdf_bytes: bytes) -> Tuple[Optional[str], Optional[str]]:
    """
    Validate a PDF payload and extract embedded text if pypdf is available.
    Returns (extracted_text_or_None, error_message_or_None).
    Note: If a PDF is image-based (scanned), extracted_text may be empty while error is None,
    allowing Gemini multimodal PDF analysis to read it directly.
    """
    if not pdf_bytes:
        return None, "That PDF looks completely blank — try uploading a filled job description PDF."
    if len(pdf_bytes) > MAX_UPLOAD_BYTES:
        return None, "Whoa, that's a heavyweight PDF (over 8 MB)! Trim it down or paste the JD text instead."
    if not pdf_bytes[:8].startswith(b"%PDF-"):
        return None, "That file is wearing a .pdf hat, but it doesn't look like a real PDF. Try a clean PDF, screenshot, or pasted text."

    try:
        from pypdf import PdfReader  # type: ignore

        reader = PdfReader(io.BytesIO(pdf_bytes))
        pages_text: List[str] = []
        for page in reader.pages[:15]:
            page_txt = page.extract_text() or ""
            if page_txt.strip():
                pages_text.append(page_txt.strip())
        combined = "\n\n".join(pages_text).strip()
        return (combined[:MAX_JD_TEXT_CHARS] if combined else None), None
    except ImportError:
        return None, None
    except Exception as e:
        logger.debug(f"pypdf extraction fallback to multimodal: {e}")
        return None, None


def validate_jd_image_bytes(image_bytes: bytes) -> Tuple[Optional[Image.Image], Optional[str]]:
    """
    Validate an uploaded JD screenshot/image and strip metadata by converting safely.
    Returns (PIL.Image, error_message).
    """
    if not image_bytes:
        return None, "That screenshot came in empty — try dropping the image again."
    if len(image_bytes) > MAX_UPLOAD_BYTES:
        return None, "That image is a bit chunky (over 8 MB)! A lighter screenshot or pasted text will fly right through."

    try:
        with Image.open(io.BytesIO(image_bytes)) as img:
            img.verify()

        with Image.open(io.BytesIO(image_bytes)) as img:
            if img.format not in {"PNG", "JPEG", "WEBP", "BMP"}:
                return None, "I read PNG, JPG, and WEBP screenshots best — try converting or pasting the JD text."
            # Convert to clean RGB image (strips EXIF / embedded metadata) and cap dimensions
            clean_img = img.convert("RGB")
            clean_img.thumbnail((2400, 2400))
            return clean_img, None
    except Exception as e:
        logger.debug(f"Image validation failed: {e}")
        return None, "Couldn't quite make out that image file — try a fresh PNG/JPG screenshot or paste the JD text."
