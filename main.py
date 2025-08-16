
from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field
from typing import List, Literal, Optional

app = FastAPI(title="Cold Email Builder API", version="1.0.0")

# Static & templates
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

Tone = Literal["formal", "neutral", "friendly", "bold"]
CTA = Literal["light", "standard", "direct"]
TemplateName = Literal["data_scientist", "ml_engineer", "data_analyst", "intern"]

class GeneratePayload(BaseModel):
    company: str = Field("", description="Company name")
    role: str = Field("Data Scientist", description="Target role")
    recipient_name: str = ""
    recipient_title: str = ""
    company_focus: str = ""
    opener_type: Literal["contextual", "impact", "referral"] = "contextual"
    tone: Tone = "neutral"
    template: TemplateName = "data_scientist"
    achievements: List[str] = Field(default_factory=list)
    bulleted_achievements: bool = True
    cta: CTA = "standard"
    add_ps: bool = False
    ps_text: str = "Happy to share a brief Loom demo if useful."
    sender_name: str = "Akshit Anand"
    phone: str = "+91 9205545406"
    include_links: bool = False
    github: str = "https://github.com/akanand03"
    linkedin: str = "https://linkedin.com/in/akshit-anand"
    include_email: bool = False
    sender_email: str = ""

DEFAULT_ACH = [
    "Built GPT-4-powered NIC Code Finder to reduce manual lookup time",
    "Trained CNN-based CAPTCHA model; improved accuracy & speed",
    "Shipped LangChain + Flask SQL chatbot; cut decision time by ~40%",
]

def gen_subjects(company: str, role: str, tone: Tone) -> List[str]:
    base = f"{role} at {company or 'your team'}" if role else f"Opportunity at {company or 'your team'}"
    opts = [
        f"Application: {base}",
        f"Interested in {base}",
        f"Exploring {role or 'a role'} — {company or 'Team'}",
    ]
    if tone == "bold":
        opts.insert(0, f"{(company + ': ') if company else ''}{role or 'Data Science'} — I can add value fast")
    return opts

def opener_line(recipient_name: str, company: str, role: str, opener_type: str, tone: Tone, company_focus: str) -> str:
    greet = f"Greetings{(' ' + recipient_name) if recipient_name else ''},"
    opener_map = {
        "contextual": [
            f"I’ve been following {company or 'your'} work{(' on ' + company_focus) if company_focus else ''} and would love to contribute as a {role or 'Data Scientist'}.",
            f"{company or 'Your team'}’s focus{(' on ' + company_focus) if company_focus else ''} really resonates with me—I'd like to help as a {role or 'Data Scientist'}.",
        ],
        "impact": [
            f"I build lean, production-grade ML features fast—keen to do the same as a {role or 'Data Scientist'} at {company or 'your team'}.",
            f"I ship measurable results with ML/NLP; I’d like to bring the same momentum as a {role or 'Data Scientist'}.",
        ],
        "referral": [
            f"I was advised to reach out for {role or 'a role'} at {company or 'your team'}.",
        ],
    }
    pool = opener_map.get(opener_type, opener_map["contextual"])
    line = pool[0]
    tone_adj = "\n\nHope you’re doing well! " if tone == "friendly" else ("\n\nLet’s keep this short: " if tone == "bold" else "\n\n")
    return f"{greet}{tone_adj}{line}"

def template_line(name: TemplateName) -> str:
    return {
        "data_scientist": "I focus on practical ML: problem framing, clean data pipelines, lean modeling, and observable deployments.",
        "ml_engineer": "I design reliable ML systems: retrieval (RAG), vector stores, evals, and scalable APIs with strong monitoring.",
        "data_analyst": "I turn raw data into decisions using SQL, Python, and BI—clear dashboards, crisp insights, real business impact.",
        "intern": "I’m looking for a 6-month internship to contribute hands-on while learning fast in a product-first environment.",
    }.get(name, "I build useful, shippable data products end-to-end.")

def achievements_text(items: List[str], bullets: bool) -> str:
    clean = [s.strip() for s in items if s and s.strip()]
    if not clean:
        return ""
    if bullets:
        return "\n\nHighlights:\n" + "\n".join([f"• {x}" for x in clean])
    return "\n\nRecent highlights: " + "; ".join(clean) + "."

def value_line(company: str, company_focus: str) -> str:
    if not company and not company_focus:
        return ""
    if company and company_focus:
        return f"\n\nWhat excites me about {company} is your work on {company_focus}."
    if company:
        return f"\n\nI’m impressed by {company}’s trajectory and would love to contribute."
    return f"\n\nYour focus on {company_focus} aligns with what I love building."

def cta_line(cta: CTA, role: str) -> str:
    if cta == "light":
        return "\n\nIf this could be relevant, I’d be happy to share a concise portfolio or chat briefly."
    if cta == "standard":
        return f"\n\nWould you be open to a quick call to discuss the {role or 'role'}?"
    return f"\n\nAre you available for a 15-minute call this week to discuss the {role or 'role'}?"

def signature_block(sender_name: str, phone: str, include_links: bool, github: str, linkedin: str, include_email: bool, sender_email: str) -> str:
    lines = ["Best regards,", sender_name or "", phone or ""]
    if include_email and sender_email:
        lines.append(sender_email)
    if include_links and github:
        lines.append(f"GitHub: {github}")
    if include_links and linkedin:
        lines.append(f"LinkedIn: {linkedin}")
    return "\n".join([l for l in lines if l])

def build_email(payload: GeneratePayload):
    subjects = gen_subjects(payload.company, payload.role, payload.tone)
    ach = payload.achievements or DEFAULT_ACH
    body_parts = [
        opener_line(payload.recipient_name, payload.company, payload.role, payload.opener_type, payload.tone, payload.company_focus),
        template_line(payload.template),
        achievements_text(ach, payload.bulleted_achievements),
        value_line(payload.company, payload.company_focus),
        (f"\n\nP.S. {payload.ps_text}" if (payload.add_ps and payload.ps_text) else ""),
        cta_line(payload.cta, payload.role),
        "\n\n" + signature_block(payload.sender_name, payload.phone, payload.include_links, payload.github, payload.linkedin, payload.include_email, payload.sender_email),
    ]
    body = "\n\n".join([p for p in body_parts if p])
    return subjects, body

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/generate", response_class=JSONResponse)
async def generate(payload: GeneratePayload):
    subjects, body = build_email(payload)
    return JSONResponse({"subjects": subjects, "body": body})
