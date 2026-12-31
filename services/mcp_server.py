# ──────────────────────────────────────────────────────────────────────────────
# file: services/mcp_server.py
# ──────────────────────────────────────────────────────────────────────────────
"""
Model Context Protocol (MCP) Knowledge Server for anzum.ai.

Provides structured, indexed memory retrieval for Tanvir Anzum's AI Twin,
decoupling raw context from input prompts to drastically reduce token usage
and prevent rate limit/quota exhaustion on the Gemini API.

Can be imported directly as a service or executed as a standalone JSON-RPC
MCP server over stdio for external MCP clients (Cursor, Claude, Antigravity).
"""
from __future__ import annotations

import json
import re
import sys
from difflib import SequenceMatcher
from typing import Any, Dict, List, Optional, Set, Tuple

from services.logger import get_logger
from services.security import sanitize_personal_context, redact_pii

logger = get_logger(__name__)

STOPWORDS: Set[str] = {
    "a", "about", "an", "and", "are", "as", "at", "be", "by", "can", "could",
    "do", "does", "for", "from", "how", "i", "in", "is", "it", "me", "my",
    "of", "on", "or", "tell", "the", "to", "was", "what", "when", "where",
    "which", "who", "why", "with", "would", "you", "your"
}


def _tokenize(text: str) -> List[str]:
    """Extract lowercase words."""
    return re.findall(r"\b\w+\b", text.lower())


def _significant_tokens(text: str) -> Set[str]:
    """Extract non-stopword tokens."""
    tokens = _tokenize(text)
    meaningful = {w for w in tokens if w not in STOPWORDS}
    return meaningful if meaningful else set(tokens)


class MCPKnowledgeBase:
    """
    Structured Memory & MCP Tool provider for Tanvir Anzum.
    Indexes personal history, skills, research, and FAQs into discrete memory cards.
    """

    def __init__(self, personal_context: Dict[str, Any], faq_data: List[Dict[str, Any]]):
        self.raw_personal = sanitize_personal_context(personal_context or {})
        self.raw_faq = faq_data or []
        self.memory_cards: Dict[str, Dict[str, Any]] = {}
        self._build_memory_index()

    def _build_memory_index(self):
        """Parse raw and structured CV context into organized, agent-ready memory cards."""
        personal = self.raw_personal
        opp = personal.get("opportunities", {}) if isinstance(personal.get("opportunities"), dict) else {}
        domains_cfg = personal.get("domains", {}) if isinstance(personal.get("domains"), dict) else {}
        langs = personal.get("languages", {}) if isinstance(personal.get("languages"), dict) else {}
        skills_det = personal.get("skills_detailed", {}) if isinstance(personal.get("skills_detailed"), dict) else {}
        exp_det = personal.get("experience_detailed", []) if isinstance(personal.get("experience_detailed"), list) else []
        edu_det = personal.get("education_detailed", []) if isinstance(personal.get("education_detailed"), list) else []
        pub_det = personal.get("publications_detailed", []) if isinstance(personal.get("publications_detailed"), list) else []

        # 1. Summary & Domains
        industries = ", ".join(domains_cfg.get("industries", ["Gaming", "Media", "FinTech"]))
        open_to = ", ".join(
            opp.get(
                "also_open_to",
                [
                    "Remote opportunities",
                    "Full-Time opportunities (if sponsorship provided)",
                    "Relocation (if sponsorship provided)",
                    "PhD opportunities (US)",
                ],
            )
        )
        summary_text = (
            f"Tanvir Anzum: {personal.get('introduction', 'Data analyst and engineer with 5+ years of experience.')}\n"
            f"Industries: {industries}.\n"
            f"Current status: {personal.get('professional_current_role', '')}\n"
            f"Open opportunities: {opp.get('availability_note', personal.get('aspirations', ''))} (Also open to: {open_to})."
        )
        self.memory_cards["summary"] = {
            "title": "Tanvir Anzum Summary & Current Status",
            "keywords": {"summary", "who", "tanvir", "anzum", "about", "bio", "overview", "introduction", "current", "gaming", "media", "fintech"},
            "content": redact_pii(summary_text),
        }

        # 2. Structured Work Experience (Overall + Per-Company Agent Cards)
        if exp_det:
            overview_lines = [
                f"Current Status: {personal.get('professional_current_role', '')}",
                f"Career Track: {personal.get('professional_previous_role', '')}",
                "Detailed Work Experience:",
            ]
            for entry in exp_det:
                if not isinstance(entry, dict):
                    continue
                comp = str(entry.get("company", "")).strip()
                role = str(entry.get("role", "")).strip()
                team = str(entry.get("team", "")).strip()
                period = str(entry.get("period", "")).strip()
                loc = str(entry.get("location", "")).strip()
                domain = str(entry.get("domain", "")).strip()
                highlights = entry.get("highlights", []) or []
                tools = entry.get("tools", []) or []

                header = f"{comp} — {role}" + (f" ({team})" if team else "") + f" [{period} | {loc}]"
                card_lines = [header]
                if domain:
                    card_lines.append(f"Domain: {domain}")
                for h in highlights:
                    card_lines.append(f"- {h}")
                if tools:
                    card_lines.append(f"Tools & Stack: {', '.join(str(t) for t in tools)}")

                card_body = redact_pii("\n".join(card_lines))
                overview_lines.append(card_body)

                # Register dedicated per-company memory card for targeted agent fetches
                slug = re.sub(r"[^a-z0-9]+", "_", comp.lower()).strip("_")
                if slug:
                    comp_tokens = _significant_tokens(f"{comp} {role} {team} {domain} {' '.join(str(t) for t in tools)}")
                    self.memory_cards[f"exp_{slug}"] = {
                        "title": f"Experience: {comp} ({role})",
                        "keywords": comp_tokens | {"experience", "work", "project", "role"},
                        "content": card_body,
                    }

            exp_text = "\n\n".join(overview_lines)
        else:
            exp_text = (
                f"Current Role: {personal.get('professional_current_role', '')}\n"
                f"Previous Roles: {personal.get('professional_previous_role', '')}\n"
                "Key Achievements:\n"
                "- Brain Station 23 (Software Engineer II, Data Engineering, 05/2026–08/2026, UK client): Cleaned casino player data (MariaDB/MySQL), built Python churn & LTV models, automated cleaning & Streamlit data-quality dashboards, ClickUp Agile sprints with Gemini Pro & Antigravity.\n"
                "- Prothom Alo (Data Analyst, IT, 05/2023–05/2026, Google News Initiative): Built local-news recommender ('Kankhito Khobor Apnar Kachhe') using collaborative filtering & Word2Vec (~50% less memory, 90m -> 15m runtime, met all funding milestones), Gemini low-resource language tagger (~75% match vs. human SEO), GCP BigQuery pipelines & live Looker Studio GA4 dashboards.\n"
                "- Sheba Platform Limited (Data Analyst, DSAi, 04/2021–04/2023): Role-based SQL fraud checks catching a third-party gateway breach early, RFM/E segmentation supporting 120+ telesales agents (~65% marketplace sales), Metabase & Looker Studio dashboards for Sheba Pay, support & app stability (crashes/ANRs) with automated KPI alerts & C-suite North Star reports."
            )

        self.memory_cards["experience"] = {
            "title": "Professional Experience & Key Achievements",
            "keywords": {"experience", "work", "job", "career", "prothom", "alo", "brain", "station", "sheba", "recommender", "recommendation", "churn", "ltv", "fraud", "rfm", "metabase", "role", "roles"},
            "content": redact_pii(exp_text),
        }

        # 3. Education & Academics
        if edu_det:
            edu_lines = [f"Education Summary: {personal.get('education_summary', '')}"]
            for e in edu_det:
                if not isinstance(e, dict):
                    continue
                line = f"- {e.get('degree', '')} | {e.get('institution', '')} ({e.get('period', '')}, {e.get('location', '')})"
                if e.get("grade"):
                    line += f" — Grade: {e['grade']}"
                if e.get("thesis"):
                    line += f" — Thesis: {e['thesis']}"
                if e.get("notes"):
                    line += f" ({e['notes']})"
                edu_lines.append(line)
            edu_text = "\n".join(edu_lines)
        else:
            edu_text = (
                f"Education Summary: {personal.get('education_summary', '')}\n"
                "- M.Sc. Information and Communication Systems | Hamburg University of Technology (TUHH), Germany (10/2026 – Present, expected graduation 08/2028).\n"
                "- B.Sc. Computer Science and Engineering | Daffodil International University (05/2016 – 08/2020, GPA 3.89/4.00, German equiv 1.2 'sehr gut', Thesis: Traffic Sign Recognition System: SVM and CNN).\n"
                "- ACMP 4.0 | IBA, University of Dhaka (10/2024 – 01/2025)."
            )
        self.memory_cards["education"] = {
            "title": "Education & Academic Credentials",
            "keywords": {"education", "academic", "university", "degree", "tuhh", "hamburg", "daffodil", "diu", "iba", "bsc", "masters", "master", "gpa", "graduation", "grade", "thesis"},
            "content": redact_pii(edu_text),
        }

        # 4. Technical Skills & Tools
        if skills_det:
            skill_lines = ["Core Technical Skills & Tools:"]
            label_map = {
                "data_and_cloud": "Data & Cloud",
                "python_and_ml": "Python & ML",
                "bi_and_business": "BI & Business",
                "delivery_and_ai_tools": "Workflows & AI Tools",
            }
            for k, vals in skills_det.items():
                if isinstance(vals, list) and vals:
                    skill_lines.append(f"- {label_map.get(k, k)}: {', '.join(str(v) for v in vals)}")
            skills_text = "\n".join(skill_lines)
        else:
            skills_text = (
                "Core Technical Skills & Stack:\n"
                "- Data & Cloud: SQL (BigQuery, MySQL, MariaDB), ETL/ELT pipelines, schema validation, GCP (BigQuery, Compute Engine, Cloud Functions, Cloud Scheduler), Git/GitLab\n"
                "- Python & ML: Python (Pandas, NumPy, scikit-learn), Jupyter, Streamlit, EDA, feature engineering, classification/regression, churn & LTV, collaborative filtering, Word2Vec/NLP, GenAI (Gemini), SVM, KNN, CNN\n"
                "- BI & Business: Looker Studio, Metabase, GA4, CleverTap, Excel, Google Sheets, RFM/E segmentation, KPI/North Star reporting, stakeholder management"
            )
        self.memory_cards["skills"] = {
            "title": "Technical Stack, Skills & Tools",
            "keywords": {"skills", "tech", "stack", "tools", "python", "sql", "ml", "machine", "learning", "streamlit", "bigquery", "looker", "metabase", "clevertap", "gemini", "gcp", "ga4", "etl", "elt", "pandas", "sklearn", "scikit", "gitlab", "git", "clickup", "programming"},
            "content": redact_pii(skills_text),
        }

        # 5. Research & Publications
        if pub_det:
            pub_lines = [f"Research Interests: {personal.get('interests', '')}", "Published Research:"]
            for p in pub_det:
                if isinstance(p, dict):
                    pub_lines.append(f"- [{p.get('year', '')} · {p.get('venue', '')}] {p.get('title', '')}: {p.get('summary', '')}")
            pub_lines.append("Open to PhD research opportunities as well.")
            research_text = "\n".join(pub_lines)
        else:
            research_text = (
                f"Interests & Research: {personal.get('interests', '')}\n"
                "Published Research:\n"
                "- [2021 · IEEE] Machine Learning Algorithm to Predict Fraudulent Loan Requests — KNN classifier for financial risk detection (83.75% accuracy).\n"
                "- [2020 · Springer] Traffic Sign Recognition System (TSRS): SVM and CNN — Recognition of 12 traffic signs (SVM 98.33%, CNN 96.40%).\n"
                "Open to PhD research opportunities."
            )
        self.memory_cards["research"] = {
            "title": "Research Interests, Publications & PhD",
            "keywords": {"research", "publications", "papers", "thesis", "study", "scholar", "researchgate", "ieee", "springer", "fraud", "traffic", "vision", "knn", "svm", "cnn", "phd", "scientific"},
            "content": redact_pii(research_text),
        }

        # 6. Languages
        lang_lines = ["Languages:"]
        if langs:
            for lname, lval in langs.items():
                lang_lines.append(f"- {lname.capitalize()}: {lval}")
        else:
            lang_lines.extend([
                "- Bengali: Native",
                "- English: C1 listening, B2 reading/speaking/writing",
                "- German: A1.1 (currently learning)",
            ])
        self.memory_cards["languages"] = {
            "title": "Spoken Languages & Proficiency",
            "keywords": {"language", "languages", "english", "german", "deutsch", "bengali", "speak", "fluent", "cefr", "a1", "b2", "c1"},
            "content": redact_pii("\n".join(lang_lines)),
        }

        # 7. Hamburg & Open Opportunities (1st Werkstudent -> 2nd Full-Time / Remote / Relocation with visa sponsorship -> 3rd USA PhD)
        p1 = opp.get("priority_1", "Werkstudent role in Data Analytics, BI, Data Engineering, or Applied AI in Hamburg")
        p2 = opp.get("priority_2", "Full-Time, Remote, or Relocation opportunities (with visa sponsorship)")
        p3 = opp.get("priority_3", "PhD offers in the USA")
        opp_text = (
            "Opportunities & Priority Order (use this exact priority framing when asked what Tanvir is looking for):\n"
            f"1st (Primary): {p1}.\n"
            f"2nd (Also open to): {p2}.\n"
            f"3rd (Also open to): {p3}.\n"
            f"Target Roles: {', '.join(opp.get('target_roles', ['Data Analyst', 'Data Engineer', 'BI Analyst', 'Applied AI / ML Engineer', 'Werkstudent', 'PhD Researcher (USA)']))}\n"
            f"Summary: {opp.get('availability_note', personal.get('aspirations', ''))}"
        )
        self.memory_cards["opportunities"] = {
            "title": "Opportunities, Priority Order, Visa Sponsorship & USA PhD",
            "keywords": {"hamburg", "werkstudent", "student", "germany", "seeking", "opportunity", "opportunities", "hire", "job", "internship", "fulltime", "full", "remote", "relocation", "relocate", "sponsor", "sponsorship", "visa", "phd", "us", "usa", "available", "availability", "looking"},
            "content": redact_pii(opp_text),
        }

        # 8. Contact & Links (Privacy-hardened: no phone, no student-ID email, no personal socials)
        prof_links = personal.get("professional_links", {})
        soc_links = personal.get("social_links", {})
        contact_text = (
            "Public Professional Contact Channels (private phone/personal details are protected):\n"
            f"- LinkedIn (preferred): {prof_links.get('linkedin', 'https://www.linkedin.com/in/aanzum/')}\n"
            f"- GitHub: {prof_links.get('github', 'https://github.com/aanzum7')}\n"
            f"- ResearchGate: {prof_links.get('researchgate', 'https://www.researchgate.net/profile/Tanvir-Anzum')}\n"
            f"- Portfolio: {soc_links.get('personal_site', 'https://sites.google.com/view/anzum7')}\n"
            "- Direct email is available via the Email button in the sidebar."
        )
        self.memory_cards["contact"] = {
            "title": "Public Professional Links & Contact",
            "keywords": {"contact", "email", "linkedin", "github", "connect", "reach", "portfolio", "hire", "talk"},
            "content": redact_pii(contact_text),
        }

        logger.debug(f"MCP KnowledgeBase indexed {len(self.memory_cards)} memory cards and {len(self.raw_faq)} FAQs.")

    def search_knowledge_base(self, query: str, max_results: int = 2) -> str:
        """
        MCP Tool: Retrieve the most relevant memory cards and FAQ answers matching a query.
        Returns concise, verified knowledge without token bloat.
        """
        if not query or not query.strip():
            return "No query specified."

        tokens = _significant_tokens(query)
        scored_cards: List[Tuple[float, str, str]] = []

        # 1. Score memory cards
        for key, card in self.memory_cards.items():
            card_title = card["title"]
            card_content = card["content"]
            keywords = card["keywords"]

            # Overlap score
            overlap = len(tokens.intersection(keywords))
            ratio = SequenceMatcher(None, query.lower(), card_title.lower()).ratio()
            content_lower = card_content.lower()

            containment = sum(1.0 for t in tokens if t in content_lower)
            score = (overlap * 2.0) + (ratio * 1.5) + containment

            if score > 0.8:
                scored_cards.append((score, card_title, card_content))

        # 2. Check FAQs for direct match
        for faq in self.raw_faq:
            q_str = str(faq.get("question", ""))
            a_str = str(faq.get("answer", ""))
            q_tokens = _significant_tokens(q_str)
            intersection = len(tokens.intersection(q_tokens))
            seq_ratio = SequenceMatcher(None, query.lower(), q_str.lower()).ratio()
            score = (intersection * 2.2) + (seq_ratio * 2.0)

            if score > 1.2:
                scored_cards.append((score, f"FAQ: {q_str}", a_str))

        if not scored_cards:
            # Fallback to summary
            summary = self.memory_cards.get("summary", {})
            return f"[{summary.get('title', 'Overview')}]: {summary.get('content', '')}"

        # Sort descending by score
        scored_cards.sort(key=lambda x: x[0], reverse=True)
        top = scored_cards[:max_results]

        results = [f"=== {title} ===\n{content}" for _, title, content in top]
        return "\n\n".join(results)

    def get_profile_topic(self, topic: str) -> str:
        """
        MCP Tool: Retrieve a specific profile section by topic name.
        Supported topics: 'experience', 'education', 'skills', 'projects', 'contact', 'hamburg', 'summary', 'research'.
        """
        topic_clean = topic.strip().lower()

        # Topic alias mapping
        mapping = {
            "work": "experience",
            "job": "experience",
            "career": "experience",
            "prothom": "exp_prothom_alo",
            "prothom_alo": "exp_prothom_alo",
            "brainstation": "exp_brain_station_23",
            "brain_station_23": "exp_brain_station_23",
            "sheba": "exp_sheba_platform_limited",
            "academic": "education",
            "university": "education",
            "degree": "education",
            "tuhh": "education",
            "tech": "skills",
            "stack": "skills",
            "tools": "skills",
            "python": "skills",
            "papers": "research",
            "publications": "research",
            "phd": "opportunities",
            "sponsor": "opportunities",
            "sponsorship": "opportunities",
            "us": "opportunities",
            "language": "languages",
            "german": "languages",
            "english": "languages",
            "werkstudent": "opportunities",
            "hamburg": "opportunities",
            "germany": "opportunities",
            "fulltime": "opportunities",
            "remote": "opportunities",
            "relocation": "opportunities",
            "email": "contact",
            "links": "contact",
            "bio": "summary",
            "about": "summary",
        }

        key = mapping.get(topic_clean, topic_clean)
        if key in self.memory_cards:
            card = self.memory_cards[key]
            return f"=== {card['title']} ===\n{card['content']}"

        # Fallback to search
        return self.search_knowledge_base(topic, max_results=1)

    def get_verified_faq(self, question_or_topic: str) -> str:
        """
        MCP Tool: Search verified portfolio FAQs for a direct answer.
        """
        if not question_or_topic or not self.raw_faq:
            return "No matching FAQ found."

        tokens = _significant_tokens(question_or_topic)
        best_faq = None
        best_score = 0.0

        for faq in self.raw_faq:
            q = str(faq.get("question", ""))
            q_tokens = _significant_tokens(q)
            overlap = len(tokens.intersection(q_tokens)) / max(len(tokens), 1)
            ratio = SequenceMatcher(None, question_or_topic.lower(), q.lower()).ratio()
            score = (overlap * 0.6) + (ratio * 0.4)

            if score > best_score:
                best_score = score
                best_faq = faq

        if best_faq and best_score >= 0.45:
            return f"Q: {best_faq.get('question')}\nA: {best_faq.get('answer')}"

        return "No specific verified FAQ matched. Use search_knowledge_base for broader context."

    def get_tools_manifest(self) -> List[Dict[str, Any]]:
        """Return MCP compliant JSON Schema tool declarations."""
        return [
            {
                "name": "search_knowledge_base",
                "description": (
                    "Search Tanvir Anzum's verified knowledge base for facts about his experience, "
                    "recommender system projects, skills, education at TUHH, research, or contact information."
                ),
                "parameters": {
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": "Specific query or keywords to look up in the knowledge base.",
                        }
                    },
                    "required": ["query"],
                },
            },
            {
                "name": "get_profile_topic",
                "description": (
                    "Retrieve a full specific section of Tanvir's profile. "
                    "Topics: 'experience', 'education', 'skills', 'hamburg', 'research', 'contact', 'summary'."
                ),
                "parameters": {
                    "type": "object",
                    "properties": {
                        "topic": {
                            "type": "string",
                            "description": "The section name to retrieve.",
                        }
                    },
                    "required": ["topic"],
                },
            },
            {
                "name": "get_verified_faq",
                "description": "Lookup verified frequently asked questions and official answers about Tanvir Anzum.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "question_or_topic": {
                            "type": "string",
                            "description": "The FAQ question or topic.",
                        }
                    },
                    "required": ["question_or_topic"],
                },
            },
        ]


class MCPServer:
    """
    Model Context Protocol (MCP) Server.
    Provides standard MCP JSON-RPC protocol handling and Python function bindings.
    """

    def __init__(self, personal_context: Dict[str, Any], faq_data: List[Dict[str, Any]]):
        self.kb = MCPKnowledgeBase(personal_context=personal_context, faq_data=faq_data)

    # Directly callable Python methods for Gemini tools=[...]
    def search_knowledge_base(self, query: str) -> str:
        """Search Tanvir Anzum's verified knowledge base for facts about his work, skills, projects, or background."""
        return self.kb.search_knowledge_base(query=query)

    def get_profile_topic(self, topic: str) -> str:
        """Retrieve a specific section of Tanvir's profile ('experience', 'education', 'skills', 'hamburg', 'contact', 'summary')."""
        return self.kb.get_profile_topic(topic=topic)

    def get_verified_faq(self, question_or_topic: str) -> str:
        """Lookup verified frequently asked questions and official answers about Tanvir Anzum."""
        return self.kb.get_verified_faq(question_or_topic=question_or_topic)

    def get_python_tools(self) -> List[Any]:
        """Return list of Python callable functions suitable for Google Gemini tools parameter."""
        return [
            self.search_knowledge_base,
            self.get_profile_topic,
            self.get_verified_faq,
        ]

    def handle_jsonrpc(self, request: Dict[str, Any]) -> Dict[str, Any]:
        """Handle standard JSON-RPC 2.0 requests per MCP specification."""
        req_id = request.get("id")
        method = request.get("method")
        params = request.get("params", {})

        if method == "initialize":
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "protocolVersion": "2024-11-05",
                    "serverInfo": {"name": "anzum-ai-mcp-server", "version": "1.0.0"},
                    "capabilities": {"tools": {}},
                },
            }

        elif method == "tools/list":
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {"tools": self.kb.get_tools_manifest()},
            }

        elif method == "tools/call":
            tool_name = params.get("name")
            arguments = params.get("arguments", {})

            result_text = ""
            if tool_name == "search_knowledge_base":
                result_text = self.search_knowledge_base(query=str(arguments.get("query", "")))
            elif tool_name == "get_profile_topic":
                result_text = self.get_profile_topic(topic=str(arguments.get("topic", "")))
            elif tool_name == "get_verified_faq":
                result_text = self.get_verified_faq(
                    question_or_topic=str(arguments.get("question_or_topic", ""))
                )
            else:
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "error": {"code": -32601, "message": f"Unknown tool: {tool_name}"},
                }

            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": result_text}]
                },
            }

        elif method == "ping":
            return {"jsonrpc": "2.0", "id": req_id, "result": {}}

        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "error": {"code": -32601, "message": f"Method not supported: {method}"},
        }

    def run_stdio(self):
        """Run MCP JSON-RPC server loop reading from stdin and writing to stdout."""
        for line in sys.stdin:
            line = line.strip()
            if not line:
                continue
            try:
                req = json.loads(line)
                res = self.handle_jsonrpc(req)
                sys.stdout.write(json.dumps(res) + "\n")
                sys.stdout.flush()
            except Exception as e:
                err_res = {
                    "jsonrpc": "2.0",
                    "id": None,
                    "error": {"code": -32700, "message": str(e)},
                }
                sys.stdout.write(json.dumps(err_res) + "\n")
                sys.stdout.flush()


def create_mcp_server(personal_context: Dict[str, Any], faq_data: List[Dict[str, Any]]) -> MCPServer:
    """Factory helper to instantiate an MCPServer."""
    return MCPServer(personal_context=personal_context, faq_data=faq_data)


if __name__ == "__main__":
    # Standalone execution via stdio (e.g. for external MCP clients)
    try:
        from services.config import load_configuration
        faqs, personal, _ = load_configuration()
    except Exception:
        faqs, personal = [], {}

    server = create_mcp_server(personal, faqs)
    server.run_stdio()
