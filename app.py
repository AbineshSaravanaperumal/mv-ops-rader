import html
import json
import re
from datetime import datetime, timedelta
from pathlib import Path
import streamlit as st

st.set_page_config(
    page_title="MV Ops Radar",
    page_icon="📡",
    layout="wide",
    initial_sidebar_state="collapsed",
)

RELATIONSHIP_LABELS = {
    "flagship": ("Flagship", "#38BDF8", "rgba(56, 189, 248, 0.14)"),
    "co-build": ("Co-Build", "#A78BFA", "rgba(167, 139, 250, 0.14)"),
    "angel": ("Angel", "#34D399", "rgba(52, 211, 153, 0.14)"),
    "advisor": ("Advisor", "#FBBF24", "rgba(251, 191, 36, 0.14)"),
    "saas_academy": ("SaaS Academy", "#F472B6", "rgba(244, 114, 182, 0.14)"),
}

STATUS_META = {
    "flag": {
        "label": "Flag",
        "emoji": "🔴",
        "color": "#F87171",
        "bg": "rgba(248, 113, 113, 0.14)",
        "border": "rgba(248, 113, 113, 0.38)",
        "order": 0,
    },
    "strong": {
        "label": "Strong",
        "emoji": "🟢",
        "color": "#34D399",
        "bg": "rgba(52, 211, 153, 0.14)",
        "border": "rgba(52, 211, 153, 0.38)",
        "order": 1,
    },
    "watch": {
        "label": "Watch",
        "emoji": "🟡",
        "color": "#FBBF24",
        "bg": "rgba(251, 191, 36, 0.14)",
        "border": "rgba(251, 191, 36, 0.32)",
        "order": 2,
    },
}

CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
}

.stApp {
    background: radial-gradient(circle at top right, rgba(56, 189, 248, 0.08), transparent 36%),
                radial-gradient(circle at top left, rgba(167, 139, 250, 0.06), transparent 32%),
                #090D16;
}

.block-container {
    max-width: 1240px;
    padding-top: 3.4rem;
    padding-bottom: 3rem;
}

/* Hero Banner */
.hero-card {
    background: linear-gradient(135deg, rgba(17, 24, 39, 0.96), rgba(15, 23, 42, 0.88));
    border: 1px solid rgba(148, 163, 184, 0.16);
    border-radius: 16px;
    padding: 24px 28px;
    margin-bottom: 20px;
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: center;
    gap: 16px;
    box-shadow: 0 12px 32px rgba(0, 0, 0, 0.28);
}

.hero-eyebrow {
    display: inline-block;
    font-size: 0.7rem;
    font-weight: 700;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: #38BDF8;
    background: rgba(56, 189, 248, 0.12);
    border: 1px solid rgba(56, 189, 248, 0.25);
    border-radius: 999px;
    padding: 4px 10px;
    margin-bottom: 10px;
}

.hero-title {
    font-size: 1.85rem;
    font-weight: 700;
    color: #F8FAFC;
    margin: 0;
    line-height: 1.2;
    letter-spacing: -0.02em;
}

.hero-subtitle {
    font-size: 0.92rem;
    color: #94A3B8;
    margin: 6px 0 0 0;
}

.hero-status-stack {
    display: flex;
    flex-direction: column;
    align-items: flex-end;
    gap: 8px;
}

.refresh-badge {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    background: rgba(15, 23, 42, 0.9);
    border: 1px solid rgba(148, 163, 184, 0.2);
    border-radius: 999px;
    padding: 7px 14px;
    font-size: 0.8rem;
    font-weight: 500;
    color: #E2E8F0;
}

.live-dot {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: #34D399;
    box-shadow: 0 0 8px rgba(52, 211, 153, 0.8);
    display: inline-block;
    animation: pulse 2.2s infinite;
}

.updated-meta {
    font-size: 0.78rem;
    color: #94A3B8;
}

@keyframes pulse {
    0% { opacity: 1; transform: scale(1); }
    50% { opacity: 0.4; transform: scale(0.92); }
    100% { opacity: 1; transform: scale(1); }
}

/* KPI Grid */
.kpi-grid {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 14px;
    margin-bottom: 14px;
}

.kpi-card {
    background: rgba(17, 24, 39, 0.85);
    border: 1px solid rgba(148, 163, 184, 0.14);
    border-top: 3px solid var(--accent, #38BDF8);
    border-radius: 14px;
    padding: 16px 18px;
    transition: transform 0.15s ease, border-color 0.15s ease;
}

.kpi-label {
    font-size: 0.76rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: #94A3B8;
    display: flex;
    align-items: center;
    gap: 6px;
}

.kpi-value-row {
    display: flex;
    align-items: baseline;
    justify-content: space-between;
    margin-top: 8px;
}

.kpi-value {
    font-size: 1.95rem;
    font-weight: 700;
    color: #F8FAFC;
    line-height: 1;
}

.kpi-sub {
    font-size: 0.78rem;
    font-weight: 500;
    color: var(--accent, #94A3B8);
}

/* Health bar */
.health-bar-wrap {
    background: rgba(17, 24, 39, 0.75);
    border: 1px solid rgba(148, 163, 184, 0.12);
    border-radius: 12px;
    padding: 10px 14px;
    margin-bottom: 18px;
}

.health-bar-header {
    display: flex;
    justify-content: space-between;
    font-size: 0.76rem;
    color: #94A3B8;
    margin-bottom: 7px;
}

.health-bar-track {
    width: 100%;
    height: 8px;
    border-radius: 999px;
    overflow: hidden;
    display: flex;
    background: rgba(148, 163, 184, 0.12);
}

/* Tabs styling */
.stTabs [data-baseweb="tab-list"] {
    gap: 8px;
    border-bottom: 1px solid rgba(148, 163, 184, 0.16);
    padding-bottom: 4px;
    margin-bottom: 16px;
}

.stTabs [data-baseweb="tab"] {
    background: transparent;
    border-radius: 8px;
    padding: 8px 16px;
    font-weight: 600;
    color: #94A3B8;
}

.stTabs [aria-selected="true"] {
    background: rgba(56, 189, 248, 0.12) !important;
    color: #F8FAFC !important;
}

/* Expanders */
div[data-testid="stExpander"] {
    background: rgba(17, 24, 39, 0.78);
    border: 1px solid rgba(148, 163, 184, 0.14);
    border-radius: 12px;
    margin-bottom: 10px;
    overflow: hidden;
}

div[data-testid="stExpander"]:hover {
    border-color: rgba(148, 163, 184, 0.3);
}

div[data-testid="stExpander"] summary {
    padding: 12px 16px;
    font-size: 0.94rem;
}

/* Company Brief Card Inside Expander */
.brief-meta-row {
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: center;
    gap: 10px;
    padding-bottom: 12px;
    margin-bottom: 12px;
    border-bottom: 1px solid rgba(148, 163, 184, 0.12);
}

.brief-badges {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 8px;
}

.pill-badge {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    font-size: 0.74rem;
    font-weight: 600;
    padding: 3px 10px;
    border-radius: 999px;
}

.brief-links {
    display: flex;
    flex-wrap: wrap;
    gap: 12px;
    font-size: 0.8rem;
}

.brief-links a {
    color: #38BDF8;
    text-decoration: none;
    font-weight: 500;
}

.brief-links a:hover {
    text-decoration: underline;
}

.company-desc {
    font-size: 0.84rem;
    color: #94A3B8;
    margin-bottom: 14px;
    line-height: 1.45;
}

.signal-callout {
    background: rgba(15, 23, 42, 0.85);
    border-left: 3px solid var(--status-color, #38BDF8);
    border-radius: 8px;
    padding: 12px 14px;
    margin-bottom: 14px;
}

.section-kicker {
    font-size: 0.7rem;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: #94A3B8;
    margin-bottom: 4px;
}

.signal-text {
    font-size: 0.93rem;
    color: #F1F5F9;
    line-height: 1.5;
    margin: 0;
}

.panels-two-col {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 12px;
    margin-bottom: 14px;
}

.panel-box {
    background: rgba(15, 23, 42, 0.65);
    border: 1px solid rgba(148, 163, 184, 0.12);
    border-radius: 10px;
    padding: 12px 14px;
}

.panel-list {
    margin: 6px 0 0 0;
    padding-left: 18px;
    color: #CBD5E1;
    font-size: 0.86rem;
    line-height: 1.5;
}

.panel-list li {
    margin-bottom: 5px;
}

.muted-empty {
    font-size: 0.84rem;
    color: #64748B;
    font-style: italic;
    margin: 6px 0 0 0;
}

.rec-box {
    background: rgba(56, 189, 248, 0.08);
    border: 1px solid rgba(56, 189, 248, 0.22);
    border-radius: 10px;
    padding: 11px 14px;
}

.rec-text {
    font-size: 0.88rem;
    color: #E2E8F0;
    line-height: 1.5;
    margin: 0;
}

/* Digest Cards */
.digest-card {
    background: rgba(17, 24, 39, 0.82);
    border: 1px solid rgba(148, 163, 184, 0.14);
    border-left: 4px solid var(--digest-accent, #38BDF8);
    border-radius: 12px;
    padding: 18px 20px;
    margin-bottom: 14px;
}

.digest-title {
    font-size: 0.98rem;
    font-weight: 700;
    color: #F8FAFC;
    margin: 0 0 8px 0;
}

.digest-body {
    font-size: 0.92rem;
    color: #CBD5E1;
    line-height: 1.65;
    margin: 0;
}

/* Directory Card */
.dir-card {
    background: rgba(17, 24, 39, 0.8);
    border: 1px solid rgba(148, 163, 184, 0.14);
    border-radius: 12px;
    padding: 16px 18px;
    height: 100%;
    margin-bottom: 12px;
}

.dir-header {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    gap: 8px;
    margin-bottom: 8px;
}

.dir-name {
    font-size: 1rem;
    font-weight: 700;
    color: #F8FAFC;
    margin: 0;
}

@media (max-width: 768px) {
    .kpi-grid {
        grid-template-columns: repeat(2, minmax(0, 1fr));
    }
    .panels-two-col {
        grid-template-columns: 1fr;
    }
    .hero-status-stack {
        align-items: flex-start;
    }
}
</style>
"""


def list_available_reports() -> list[Path]:
    reports_dir = Path("data/reports")
    if not reports_dir.exists():
        return []
    return sorted(reports_dir.glob("report_*.json"), reverse=True)


@st.cache_data(ttl=60)
def load_json_file(path_str: str):
    with open(path_str, encoding="utf-8") as f:
        return json.load(f)


def load_companies_map() -> dict[str, dict]:
    companies_path = Path("companies.json")
    if not companies_path.exists():
        return {}
    companies = load_json_file(str(companies_path))
    return {c["name"]: c for c in companies if "name" in c}


def get_status_key(brief_text: str) -> str:
    if "🔴" in brief_text or re.search(r"\bSTATUS:\s*.*Flag\b", brief_text, re.IGNORECASE):
        return "flag"
    if "🟢" in brief_text or re.search(r"\bSTATUS:\s*.*Strong\b", brief_text, re.IGNORECASE):
        return "strong"
    return "watch"


def clean_bullets(lines: list[str]) -> list[str]:
    items = []
    for raw in lines:
        cleaned = re.sub(r"^[\s\*\-•]+", "", raw).strip()
        if not cleaned or cleaned.lower() in {"none", "none.", "n/a", "no notable wins.", "no notable risks."}:
            continue
        items.append(cleaned)
    return items


def parse_brief(brief_text: str) -> dict:
    status_key = get_status_key(brief_text)
    sections = {"key_signal": "", "wins": [], "risks": [], "recommendation": "", "raw": brief_text}
    current = None
    buffers = {"KEY SIGNAL": [], "WINS": [], "RISKS": [], "RECOMMENDATION": []}

    for line in brief_text.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        upper = stripped.upper()
        if upper.startswith("STATUS:"):
            current = None
        elif upper.startswith("KEY SIGNAL:"):
            current = "KEY SIGNAL"
            remainder = stripped[len("KEY SIGNAL:"):].strip()
            if remainder:
                buffers[current].append(remainder)
        elif upper.startswith("WINS:"):
            current = "WINS"
            remainder = stripped[len("WINS:"):].strip()
            if remainder:
                buffers[current].append(remainder)
        elif upper.startswith("RISKS:"):
            current = "RISKS"
            remainder = stripped[len("RISKS:"):].strip()
            if remainder:
                buffers[current].append(remainder)
        elif upper.startswith("RECOMMENDATION:"):
            current = "RECOMMENDATION"
            remainder = stripped[len("RECOMMENDATION:"):].strip()
            if remainder:
                buffers[current].append(remainder)
        elif current:
            buffers[current].append(stripped)

    sections["key_signal"] = " ".join(buffers["KEY SIGNAL"]).strip()
    sections["wins"] = clean_bullets(buffers["WINS"])
    sections["risks"] = clean_bullets(buffers["RISKS"])
    sections["recommendation"] = " ".join(buffers["RECOMMENDATION"]).strip()
    sections["status_key"] = status_key
    sections["is_quiet"] = "quiet week" in sections["key_signal"].lower() or "no notable activity" in sections["key_signal"].lower()
    return sections


def next_monday(from_date: datetime) -> datetime:
    days_ahead = (7 - from_date.weekday()) % 7
    if days_ahead == 0:
        days_ahead = 7
    return from_date + timedelta(days=days_ahead)


def format_next_refresh(generated_at: str) -> str:
    if not generated_at:
        return "Weekly refresh active"
    try:
        last_run = datetime.strptime(generated_at, "%Y-%m-%d %H:%M")
        next_run = next_monday(last_run)
        days_until = (next_run.date() - datetime.now().date()).days
        if days_until <= 0:
            next_label = "due today"
        elif days_until == 1:
            next_label = "tomorrow"
        else:
            next_label = f"in {days_until} days"
        return f"Refreshes Mondays · Next run {next_label}"
    except ValueError:
        return "Weekly refresh active"


def format_report_label(filename: str) -> str:
    stem = Path(filename).stem.replace("report_", "")
    try:
        dt = datetime.strptime(stem, "%Y%m%d")
        return dt.strftime("%b %d, %Y")
    except ValueError:
        return filename


def render_company_brief_html(name: str, parsed: dict, company_meta: dict) -> str:
    status = STATUS_META[parsed["status_key"]]
    rel_key = company_meta.get("mv_relationship", "")
    rel_label, rel_color, rel_bg = RELATIONSHIP_LABELS.get(
        rel_key, ("Portfolio", "#94A3B8", "rgba(148, 163, 184, 0.14)")
    )

    founder = company_meta.get("founder", "")
    twitter = company_meta.get("twitter", "")
    website = company_meta.get("website", "")
    careers_url = company_meta.get("careers_url", "")
    description = company_meta.get("description", "")

    links_parts = []
    if website:
        links_parts.append(f'<a href="{html.escape(website)}" target="_blank">Website ↗</a>')
    if careers_url and careers_url != website:
        links_parts.append(f'<a href="{html.escape(careers_url)}" target="_blank">Careers ↗</a>')
    if twitter:
        links_parts.append(
            f'<a href="https://x.com/{html.escape(twitter)}" target="_blank">@{html.escape(twitter)} ↗</a>'
        )
    links_html = "".join(links_parts)

    founder_pill = (
        f'<span class="pill-badge" style="color:#CBD5E1;background:rgba(148,163,184,0.12);">Founder: {html.escape(founder)}</span>'
        if founder
        else ""
    )

    desc_html = f'<div class="company-desc">{html.escape(description)}</div>' if description else ""

    if not parsed["key_signal"] and not parsed["recommendation"]:
        return (
            f'<div class="brief-meta-row"><div class="brief-badges">'
            f'<span class="pill-badge" style="color:{status["color"]};background:{status["bg"]};">{status["emoji"]} {status["label"]}</span>'
            f'<span class="pill-badge" style="color:{rel_color};background:{rel_bg};">{html.escape(rel_label)}</span>'
            f'{founder_pill}</div><div class="brief-links">{links_html}</div></div>'
            f'{desc_html}'
            f'<div class="signal-callout" style="--status-color:{status["color"]};">'
            f'<div class="section-kicker">Brief</div>'
            f'<p class="signal-text">{html.escape(parsed["raw"])}</p></div>'
        )

    wins_html = (
        "<ul class=\"panel-list\">" + "".join(f"<li>{html.escape(w)}</li>" for w in parsed["wins"]) + "</ul>"
        if parsed["wins"]
        else '<p class="muted-empty">No notable wins recorded this week.</p>'
    )
    risks_html = (
        "<ul class=\"panel-list\">" + "".join(f"<li>{html.escape(r)}</li>" for r in parsed["risks"]) + "</ul>"
        if parsed["risks"]
        else '<p class="muted-empty">No specific risk signals flagged.</p>'
    )

    rec_block = ""
    if parsed["recommendation"]:
        rec_block = (
            f'<div class="rec-box">'
            f'<div class="section-kicker" style="color:#38BDF8;">Studio Recommendation</div>'
            f'<p class="rec-text">{html.escape(parsed["recommendation"])}</p>'
            f"</div>"
        )

    return (
        f'<div class="brief-meta-row">'
        f'<div class="brief-badges">'
        f'<span class="pill-badge" style="color:{status["color"]};background:{status["bg"]};">{status["emoji"]} {status["label"]}</span>'
        f'<span class="pill-badge" style="color:{rel_color};background:{rel_bg};">{html.escape(rel_label)}</span>'
        f'{founder_pill}'
        f'</div>'
        f'<div class="brief-links">{links_html}</div>'
        f'</div>'
        f'{desc_html}'
        f'<div class="signal-callout" style="--status-color:{status["color"]};">'
        f'<div class="section-kicker">Key Signal</div>'
        f'<p class="signal-text">{html.escape(parsed["key_signal"] or "No signal extracted.")}</p>'
        f'</div>'
        f'<div class="panels-two-col">'
        f'<div class="panel-box"><div class="section-kicker" style="color:#34D399;">Wins</div>{wins_html}</div>'
        f'<div class="panel-box"><div class="section-kicker" style="color:#F87171;">Risks & Watchouts</div>{risks_html}</div>'
        f'</div>'
        f'{rec_block}'
    )


def build_markdown_export(generated_at: str, digest: str, parsed_briefs: dict[str, dict]) -> str:
    lines = [
        f"# MV Ops Radar — Weekly Portfolio Brief",
        f"Generated: {generated_at}",
        "",
        "## Executive Digest",
        digest,
        "",
        "## Company Briefs",
    ]
    for name, parsed in parsed_briefs.items():
        status = STATUS_META[parsed["status_key"]]
        lines.append(f"### {status['emoji']} {name} ({status['label']})")
        if parsed["key_signal"]:
            lines.append(f"**Key Signal:** {parsed['key_signal']}")
        if parsed["wins"]:
            lines.append("**Wins:**")
            lines.extend(f"- {w}" for w in parsed["wins"])
        if parsed["risks"]:
            lines.append("**Risks:**")
            lines.extend(f"- {r}" for r in parsed["risks"])
        if parsed["recommendation"]:
            lines.append(f"**Recommendation:** {parsed['recommendation']}")
        lines.append("")
    return "\n".join(lines)


# ── Inject Styles ────────────────────────────────────────
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

report_files = list_available_reports()
if not report_files:
    st.markdown(
        '<div class="hero-card"><div><span class="hero-eyebrow">Martell Ventures</span>'
        '<h1 class="hero-title">📡 MV Ops Radar</h1>'
        '<p class="hero-subtitle">Portfolio Signal Intelligence</p></div></div>',
        unsafe_allow_html=True,
    )
    st.info("No report found in `data/reports/`. Pipeline runs automatically every Monday.")
    st.stop()

# ── Report Selector & Load ───────────────────────────────
report_options = {p.name: p for p in report_files}
selected_report_path = report_files[0]
if len(report_files) > 1:
    _, top_right = st.columns([4, 1.3])
    with top_right:
        selected_name = st.selectbox(
            "Report Week",
            options=list(report_options.keys()),
            format_func=format_report_label,
            label_visibility="collapsed",
        )
        selected_report_path = report_options[selected_name]

report = load_json_file(str(selected_report_path))
companies_map = load_companies_map()
generated_at = report.get("generated_at", "")
refresh_label = format_next_refresh(generated_at)

# ── Hero Header ──────────────────────────────────────────
st.markdown(
    f"""
<div class="hero-card">
<div>
<span class="hero-eyebrow">Martell Ventures · Venture Studio</span>
<h1 class="hero-title">📡 MV Ops Radar</h1>
<p class="hero-subtitle">Weekly portfolio signal intelligence across news, hiring momentum, and founder activity.</p>
</div>
<div class="hero-status-stack">
<div class="refresh-badge"><span class="live-dot"></span>{html.escape(refresh_label)}</div>
<div class="updated-meta">Last updated: {html.escape(generated_at or "Unknown")}</div>
</div>
</div>
""",
    unsafe_allow_html=True,
)

# ── Parse All Briefs & Compute KPIs ──────────────────────
raw_briefs = report.get("company_briefs", {})
parsed_briefs = {name: parse_brief(text) for name, text in raw_briefs.items()}

total_count = len(parsed_briefs)
flag_count = sum(1 for p in parsed_briefs.values() if p["status_key"] == "flag")
strong_count = sum(1 for p in parsed_briefs.values() if p["status_key"] == "strong")
watch_count = sum(1 for p in parsed_briefs.values() if p["status_key"] == "watch")
active_signal_count = sum(1 for p in parsed_briefs.values() if not p["is_quiet"])

def pct(val: int) -> str:
    return f"{round((val / total_count) * 100)}%" if total_count else "0%"

flag_w = (flag_count / total_count * 100) if total_count else 0
strong_w = (strong_count / total_count * 100) if total_count else 0
watch_w = (watch_count / total_count * 100) if total_count else 0

st.markdown(
    f"""
<div class="kpi-grid">
<div class="kpi-card" style="--accent:#38BDF8;">
<div class="kpi-label">Companies Tracked</div>
<div class="kpi-value-row"><span class="kpi-value">{total_count}</span><span class="kpi-sub">{active_signal_count} active signals</span></div>
</div>
<div class="kpi-card" style="--accent:#F87171;">
<div class="kpi-label">🔴 Flag · Urgent</div>
<div class="kpi-value-row"><span class="kpi-value">{flag_count}</span><span class="kpi-sub">{pct(flag_count)} of portfolio</span></div>
</div>
<div class="kpi-card" style="--accent:#34D399;">
<div class="kpi-label">🟢 Strong · Momentum</div>
<div class="kpi-value-row"><span class="kpi-value">{strong_count}</span><span class="kpi-sub">{pct(strong_count)} of portfolio</span></div>
</div>
<div class="kpi-card" style="--accent:#FBBF24;">
<div class="kpi-label">🟡 Watch · Monitoring</div>
<div class="kpi-value-row"><span class="kpi-value">{watch_count}</span><span class="kpi-sub">{pct(watch_count)} of portfolio</span></div>
</div>
</div>
<div class="health-bar-wrap">
<div class="health-bar-header">
<span>Portfolio Signal Distribution</span>
<span>{flag_count} Flag · {strong_count} Strong · {watch_count} Watch</span>
</div>
<div class="health-bar-track">
<div style="width:{flag_w:.1f}%;background:#F87171;" title="Flag"></div>
<div style="width:{strong_w:.1f}%;background:#34D399;" title="Strong"></div>
<div style="width:{watch_w:.1f}%;background:#FBBF24;" title="Watch"></div>
</div>
</div>
""",
    unsafe_allow_html=True,
)

# ── Tabs ─────────────────────────────────────────────────
tab_radar, tab_digest, tab_directory = st.tabs(
    ["📊 Portfolio Overview", "📋 Weekly Digest", "🏢 Portfolio Directory"]
)

with tab_radar:
    f1, f2, f3, f4 = st.columns([2.2, 1.1, 1.2, 1.2])
    with f1:
        search_query = st.text_input(
            "Search",
            placeholder="Search company, founder, or signal...",
            label_visibility="collapsed",
        )
    with f2:
        status_filter = st.selectbox(
            "Status",
            options=["All Statuses", "🔴 Flag", "🟢 Strong", "🟡 Watch"],
            label_visibility="collapsed",
        )
    with f3:
        rel_options = ["All Relationships"] + [v[0] for v in RELATIONSHIP_LABELS.values()]
        rel_filter = st.selectbox(
            "Relationship",
            options=rel_options,
            label_visibility="collapsed",
        )
    with f4:
        sort_by = st.selectbox(
            "Sort",
            options=["Priority (Flag → Strong → Watch)", "Active Signals First", "Alphabetical (A–Z)"],
            label_visibility="collapsed",
        )

    def matches_filters(name: str, parsed: dict) -> bool:
        meta = companies_map.get(name, {})
        if status_filter != "All Statuses":
            wanted = status_filter.split()[-1].lower()
            if parsed["status_key"] != wanted:
                return False
        if rel_filter != "All Relationships":
            rel_label = RELATIONSHIP_LABELS.get(meta.get("mv_relationship", ""), ("Portfolio",))[0]
            if rel_label != rel_filter:
                return False
        if search_query.strip():
            q = search_query.strip().lower()
            haystack = " ".join(
                [
                    name,
                    meta.get("founder", ""),
                    meta.get("description", ""),
                    parsed.get("raw", ""),
                ]
            ).lower()
            if q not in haystack:
                return False
        return True

    filtered_items = [(name, p) for name, p in parsed_briefs.items() if matches_filters(name, p)]

    if sort_by == "Alphabetical (A–Z)":
        filtered_items.sort(key=lambda item: item[0].lower())
    elif sort_by == "Active Signals First":
        filtered_items.sort(
            key=lambda item: (
                1 if item[1]["is_quiet"] else 0,
                STATUS_META[item[1]["status_key"]]["order"],
                item[0].lower(),
            )
        )
    else:
        filtered_items.sort(
            key=lambda item: (STATUS_META[item[1]["status_key"]]["order"], item[0].lower())
        )

    st.caption(f"Showing {len(filtered_items)} of {total_count} companies · Priority signals are expanded by default.")

    if not filtered_items:
        st.info("No companies match your current search or filter criteria.")
    else:
        for company_name, parsed in filtered_items:
            meta = companies_map.get(company_name, {})
            status = STATUS_META[parsed["status_key"]]
            rel_label = RELATIONSHIP_LABELS.get(meta.get("mv_relationship", ""), ("Portfolio",))[0]
            signal_preview = parsed["key_signal"] or "No signal extracted."
            if len(signal_preview) > 135:
                signal_preview = signal_preview[:132].rstrip() + "..."

            default_open = parsed["status_key"] in {"flag", "strong"}
            expander_label = f"{status['emoji']} **{company_name}** · `{rel_label}` — {signal_preview}"
            with st.expander(expander_label, expanded=default_open):
                st.markdown(
                    render_company_brief_html(company_name, parsed, meta),
                    unsafe_allow_html=True,
                )

with tab_digest:
    digest = report.get("executive_digest", "No digest available.")
    paragraphs = [p.strip() for p in digest.split("\n\n") if p.strip()]
    digest_sections = [
        ("📊 Portfolio Health", "#F87171"),
        ("📈 Emerging Patterns", "#38BDF8"),
        ("🎯 Leadership Focus Areas", "#34D399"),
    ]

    col_digest, col_actions = st.columns([1.85, 1.15], gap="large")

    with col_digest:
        st.markdown("#### Executive Digest")
        st.caption("Cross-portfolio intelligence brief for venture studio leadership")
        for i, para in enumerate(paragraphs):
            title, accent = (
                digest_sections[i] if i < len(digest_sections) else (f"Section {i + 1}", "#A78BFA")
            )
            st.markdown(
                f'<div class="digest-card" style="--digest-accent:{accent};">'
                f'<div class="digest-title">{html.escape(title)}</div>'
                f'<p class="digest-body">{html.escape(para)}</p>'
                f"</div>",
                unsafe_allow_html=True,
            )

    with col_actions:
        st.markdown("#### Priority Action Queue")
        st.caption("Companies flagged for action or momentum this week")

        priority_items = [
            (name, p)
            for name, p in parsed_briefs.items()
            if p["status_key"] in {"flag", "strong"}
        ]
        if not priority_items:
            priority_items = [(name, p) for name, p in parsed_briefs.items() if not p["is_quiet"]][:4]

        for name, p in priority_items:
            status = STATUS_META[p["status_key"]]
            rec = p["recommendation"] or p["key_signal"] or "Review brief."
            st.markdown(
                f'<div class="digest-card" style="--digest-accent:{status["color"]};padding:14px 16px;">'
                f'<div class="digest-title" style="font-size:0.9rem;">{status["emoji"]} {html.escape(name)} · {status["label"]}</div>'
                f'<p class="digest-body" style="font-size:0.84rem;">{html.escape(rec)}</p>'
                f"</div>",
                unsafe_allow_html=True,
            )

        st.markdown("#### Export Brief")
        md_export = build_markdown_export(generated_at, digest, parsed_briefs)
        c_dl1, c_dl2 = st.columns(2)
        with c_dl1:
            st.download_button(
                "⬇ Markdown",
                data=md_export,
                file_name=f"mv_ops_radar_{selected_report_path.stem}.md",
                mime="text/markdown",
                use_container_width=True,
            )
        with c_dl2:
            st.download_button(
                "⬇ JSON",
                data=json.dumps(report, indent=2),
                file_name=selected_report_path.name,
                mime="application/json",
                use_container_width=True,
            )

    with st.expander("📧 Copy-ready Full Email Report"):
        separator = "\n\n" + "=" * 50 + "\n\n"
        all_briefs_text = separator.join(
            [f"{name}\n{'-' * len(name)}\n{brief}" for name, brief in raw_briefs.items()]
        )
        st.text_area(
            "Full report (copy for email)",
            value=f"MV OPS RADAR — {generated_at}\n\n{digest}{separator}{all_briefs_text}",
            height=360,
            label_visibility="collapsed",
        )

with tab_directory:
    st.markdown("#### Tracked Portfolio Companies")
    st.caption("Company metadata, relationship tier, founder handles, and current weekly status")

    dir_rel = st.selectbox(
        "Filter by relationship tier",
        options=["All Relationships"] + [v[0] for v in RELATIONSHIP_LABELS.values()],
        key="dir_rel_filter",
    )

    dir_companies = list(companies_map.values())
    if not dir_companies:
        dir_companies = [{"name": n} for n in parsed_briefs.keys()]

    if dir_rel != "All Relationships":
        dir_companies = [
            c
            for c in dir_companies
            if RELATIONSHIP_LABELS.get(c.get("mv_relationship", ""), ("Portfolio",))[0] == dir_rel
        ]

    cols = st.columns(3, gap="medium")
    for idx, company in enumerate(dir_companies):
        cname = company["name"]
        parsed = parsed_briefs.get(cname)
        status = STATUS_META[parsed["status_key"]] if parsed else STATUS_META["watch"]
        rel_label, rel_color, rel_bg = RELATIONSHIP_LABELS.get(
            company.get("mv_relationship", ""), ("Portfolio", "#94A3B8", "rgba(148,163,184,0.14)")
        )
        founder = company.get("founder", "—")
        desc = company.get("description", "No description available.")
        website = company.get("website", "")
        careers = company.get("careers_url", "")
        twitter = company.get("twitter", "")

        links = []
        if website:
            links.append(f'<a href="{html.escape(website)}" target="_blank">Website ↗</a>')
        if careers and careers != website:
            links.append(f'<a href="{html.escape(careers)}" target="_blank">Careers ↗</a>')
        if twitter:
            links.append(f'<a href="https://x.com/{html.escape(twitter)}" target="_blank">@{html.escape(twitter)}</a>')

        with cols[idx % 3]:
            st.markdown(
                f"""
<div class="dir-card">
<div class="dir-header">
<div class="dir-name">{html.escape(cname)}</div>
<span class="pill-badge" style="color:{status['color']};background:{status['bg']};">{status['emoji']} {status['label']}</span>
</div>
<div style="display:flex;flex-wrap:wrap;gap:6px;margin-bottom:10px;">
<span class="pill-badge" style="color:{rel_color};background:{rel_bg};">{html.escape(rel_label)}</span>
<span class="pill-badge" style="color:#CBD5E1;background:rgba(148,163,184,0.12);">{html.escape(founder)}</span>
</div>
<div class="company-desc" style="margin-bottom:10px;">{html.escape(desc)}</div>
<div class="brief-links">{"".join(links)}</div>
</div>
""",
                unsafe_allow_html=True,
            )
