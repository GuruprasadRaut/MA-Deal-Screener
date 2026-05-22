import streamlit as st
from groq import Groq
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from datetime import datetime
import io
import json

st.set_page_config(
    page_title="M&A Deal Screener",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="collapsed"
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Mono:wght@400;700&family=DM+Sans:wght@300;400;500;600;700&display=swap');
:root {
    --bg: #0a0e1a; --card: #0f1929; --border: #1e2d45;
    --accent: #00d4ff; --accent2: #ff6b35; --text: #e2e8f0; --muted: #64748b;
}
html, body, [class*="css"] { background-color: var(--bg) !important; color: var(--text) !important; font-family: 'DM Sans', sans-serif; }
.stApp { background-color: var(--bg) !important; }
.hero-header { text-align: center; padding: 2rem 0 1.4rem 0; border-bottom: 1px solid var(--border); margin-bottom: 1.8rem; }
.hero-title { font-family: 'Space Mono', monospace; font-size: 2rem; font-weight: 700; color: var(--accent); letter-spacing: -1px; margin: 0; text-shadow: 0 0 30px rgba(0,212,255,0.25); }
.hero-sub { font-size: 0.9rem; color: var(--muted); margin-top: 0.4rem; }
.input-label { font-family: 'Space Mono', monospace; font-size: 0.68rem; font-weight: 700; letter-spacing: 2px; color: var(--accent); text-transform: uppercase; margin-bottom: 0.3rem; }
.stTextInput > div > div > input { background-color: var(--card) !important; border: 1px solid var(--border) !important; border-radius: 8px !important; color: var(--text) !important; font-family: 'DM Sans', sans-serif !important; font-size: 0.95rem !important; padding: 0.65rem 0.9rem !important; }
.stTextInput > div > div > input:focus { border-color: var(--accent) !important; box-shadow: 0 0 0 2px rgba(0,212,255,0.12) !important; }
.stTextInput > div > div > input::placeholder { color: var(--muted) !important; }
.stSelectbox > div > div { background-color: var(--card) !important; border: 1px solid var(--border) !important; border-radius: 8px !important; color: var(--text) !important; }
.stButton > button { background: linear-gradient(135deg, #00d4ff 0%, #0077cc 100%) !important; color: #000 !important; font-family: 'Space Mono', monospace !important; font-size: 0.78rem !important; font-weight: 700 !important; letter-spacing: 1.5px !important; text-transform: uppercase !important; border: none !important; border-radius: 8px !important; width: 100% !important; padding: 0.65rem !important; margin-top: 0.4rem; }
.stButton > button:hover { transform: translateY(-1px) !important; box-shadow: 0 6px 20px rgba(0,212,255,0.3) !important; }
.stDownloadButton > button { background: linear-gradient(135deg, #ff6b35 0%, #cc4400 100%) !important; color: #fff !important; font-family: 'Space Mono', monospace !important; font-size: 0.78rem !important; font-weight: 700 !important; letter-spacing: 1.5px !important; text-transform: uppercase !important; border: none !important; border-radius: 8px !important; width: 100% !important; padding: 0.65rem !important; }
.stTabs [data-baseweb="tab-list"] { background-color: var(--card) !important; border-bottom: 1px solid var(--border) !important; gap: 0 !important; padding: 0 1rem !important; }
.stTabs [data-baseweb="tab"] { background-color: transparent !important; color: var(--muted) !important; font-family: 'Space Mono', monospace !important; font-size: 0.68rem !important; font-weight: 700 !important; letter-spacing: 1.5px !important; text-transform: uppercase !important; border-bottom: 2px solid transparent !important; padding: 0.8rem 1rem !important; }
.stTabs [aria-selected="true"] { color: var(--accent) !important; border-bottom: 2px solid var(--accent) !important; }
.stTabs [data-baseweb="tab-panel"] { background-color: var(--bg) !important; padding: 1.2rem 0 !important; }
.analysis-card { background: var(--card); border: 1px solid var(--border); border-radius: 12px; padding: 1.3rem; margin-bottom: 1rem; }
.card-title { font-family: 'Space Mono', monospace; font-size: 0.68rem; font-weight: 700; letter-spacing: 2.5px; text-transform: uppercase; margin-bottom: 0.8rem; padding-bottom: 0.6rem; border-bottom: 1px solid var(--border); }
.card-body { font-size: 0.92rem; line-height: 1.8; color: var(--text); }
.metric-row { display: flex; justify-content: space-between; align-items: center; padding: 5px 0; border-bottom: 1px solid #111827; font-size: 0.88rem; }
.metric-row:last-child { border-bottom: none; }
.metric-label { color: var(--muted); }
.metric-val { font-family: 'Space Mono', monospace; font-size: 0.85rem; font-weight: 700; }
.step-card { background: var(--card); border: 1px solid var(--border); border-radius: 12px; padding: 1.2rem; margin-bottom: 1rem; display: flex; gap: 1rem; align-items: flex-start; }
.step-num { width: 34px; height: 34px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-family: 'Space Mono', monospace; font-size: 0.8rem; font-weight: 700; flex-shrink: 0; }
.step-tag { display: inline-block; font-size: 0.62rem; font-weight: 700; letter-spacing: 1px; padding: 2px 8px; border-radius: 8px; font-family: 'Space Mono', monospace; margin-bottom: 5px; text-transform: uppercase; }
#MainMenu { visibility: hidden; } footer { visibility: hidden; } header { visibility: hidden; }
</style>
""", unsafe_allow_html=True)

for key in ["deal_data", "acquirer", "industry", "region", "objective", "budget"]:
    if key not in st.session_state:
        st.session_state[key] = None


def get_groq_client():
    try:
        return Groq(api_key=st.secrets["GROQ_API_KEY"])
    except Exception:
        st.error("GROQ_API_KEY not found. Please add it to your Streamlit secrets.")
        st.stop()


def screen_deals(acquirer, industry, region, objective, budget):
    client = get_groq_client()
    system_prompt = """You are a senior M&A analyst at a top-tier investment bank with 20+ years of deal experience across Asia, India, and global markets. You identify acquisition targets, score them rigorously, and produce consultant-grade deal analysis.

Return ONLY valid JSON with this exact structure — no preamble, no markdown:
{
  "acquirer_summary": "2-3 sentences describing the acquirer's strategic position and why they are pursuing M&A",
  "targets": [
    {
      "name": "Target Company Name",
      "description": "One line: sector, revenue figure, key asset",
      "strategic_fit": <integer 1-10>,
      "financial_attractiveness": <integer 1-10>,
      "integration_complexity": "Low" or "Medium" or "High",
      "risk_level": "Low" or "Moderate" or "High",
      "deal_score": <integer 1-100>,
      "recommended": true or false,
      "why_recommended": "1-2 sentences on why this is the top pick (only for recommended=true target)"
    }
  ],
  "deep_dive": {
    "target_name": "name of recommended target",
    "overview": "3-4 detailed paragraphs on why this target is strategically compelling for this acquirer. Name specific assets, capabilities, products, and synergies.",
    "synergies": {
      "revenue_synergy": "estimated revenue synergy with figure",
      "cost_synergy": "estimated cost synergy with figure",
      "distribution_leverage": "High / Medium / Low",
      "brand_complementarity": "Strong / Moderate / Weak",
      "valuation_range": "estimated valuation range",
      "ev_revenue_multiple": "estimated EV/Revenue multiple"
    },
    "risks": "3-4 sentences on specific deal risks, valuation risks, integration risks, and deal breakers. Be specific — name real risks not generic ones.",
    "due_diligence": [
      {"item": "specific DD item", "priority": "high" or "medium" or "low"},
      {"item": "specific DD item", "priority": "high" or "medium" or "low"},
      {"item": "specific DD item", "priority": "high" or "medium" or "low"},
      {"item": "specific DD item", "priority": "high" or "medium" or "low"},
      {"item": "specific DD item", "priority": "high" or "medium" or "low"},
      {"item": "specific DD item", "priority": "high" or "medium" or "low"}
    ]
  },
  "recommendation": {
    "verdict": "GO" or "NO-GO" or "CONDITIONAL GO",
    "verdict_title": "short punchy title e.g. Proceed to term sheet — conditional go",
    "rationale": "3-4 sentences of deal rationale. Specific to this acquirer, target, and objective.",
    "steps": [
      {"number": "01", "timing": "Do this now", "timing_tag": "now", "heading": "specific action", "description": "3-4 sentences of specific, actionable guidance with real numbers and names."},
      {"number": "02", "timing": "Next 30 days", "timing_tag": "30", "heading": "specific action", "description": "3-4 sentences of specific, actionable guidance."},
      {"number": "03", "timing": "Next 90 days", "timing_tag": "90", "heading": "specific action", "description": "3-4 sentences of specific, actionable guidance."}
    ]
  }
}

Rules:
- Name REAL companies as targets — actual companies that exist in the relevant sector and region
- Be highly specific to the acquirer, industry, region, objective, and budget
- Exactly ONE target must have recommended=true — the best fit
- Scores must be honest — not inflated
- Return ONLY valid JSON"""

    user_msg = f"""Screen M&A acquisition targets for:
Acquirer: {acquirer}
Industry: {industry}
Region: {region}
Deal Objective: {objective}
Deal Size Budget: {budget}

Identify 3 realistic acquisition targets and produce a full deal analysis."""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "system", "content": system_prompt}, {"role": "user", "content": user_msg}],
        max_tokens=3500,
        temperature=0.3
    )
    raw = response.choices[0].message.content.strip()
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    return json.loads(raw.strip())


def score_color(score):
    if score >= 8: return "#00e676"
    if score >= 6: return "#ffd600"
    return "#ff6b35"

def complexity_color(val):
    return {"Low": "#00e676", "Medium": "#ffd600", "High": "#ff6b35"}.get(val, "#ffd600")

def priority_color(p):
    return {"high": "#ff6b35", "medium": "#ffd600", "low": "#00e676"}.get(p.lower(), "#ffd600")

def deal_score_color(s):
    if s >= 75: return "#00e676"
    if s >= 55: return "#ffd600"
    return "#ff6b35"

def verdict_color(v):
    return {"GO": "#00e676", "NO-GO": "#ff1744", "CONDITIONAL GO": "#ffd600"}.get(v, "#ffd600")

def tag_style(t):
    return {
        "now": "background:rgba(255,23,68,0.12);color:#ff4d6d;border:1px solid rgba(255,23,68,0.3);",
        "30":  "background:rgba(255,214,0,0.12);color:#ffd600;border:1px solid rgba(255,214,0,0.3);",
        "90":  "background:rgba(0,230,118,0.12);color:#00e676;border:1px solid rgba(0,230,118,0.3);"
    }.get(t, "background:rgba(255,23,68,0.12);color:#ff4d6d;border:1px solid rgba(255,23,68,0.3);")

def step_color(n):
    return {"01": "#00d4ff", "02": "#ff6b35", "03": "#00e676"}.get(n, "#00d4ff")


def generate_pdf(d, acquirer, industry, region, objective, budget):
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4,
        rightMargin=0.75*inch, leftMargin=0.75*inch, topMargin=0.75*inch, bottomMargin=0.75*inch)

    navy     = colors.HexColor("#0D1B2A")
    accent   = colors.HexColor("#0077B6")
    accent2  = colors.HexColor("#E05C1A")
    green_c  = colors.HexColor("#1A7A4A")
    yellow_c = colors.HexColor("#996600")
    red_c    = colors.HexColor("#B52A2A")
    light_bg = colors.HexColor("#F0F4F8")
    mid_bg   = colors.HexColor("#DDE6EF")
    white    = colors.white
    dark_txt = colors.HexColor("#1A1A2E")
    muted    = colors.HexColor("#4A5568")

    title_s   = ParagraphStyle("ts", fontSize=20, fontName="Helvetica-Bold", textColor=accent, alignment=TA_CENTER, spaceAfter=4)
    sub_s     = ParagraphStyle("ss", fontSize=10, fontName="Helvetica", textColor=muted, alignment=TA_CENTER, spaceAfter=4)
    section_s = ParagraphStyle("sec", fontSize=9, fontName="Helvetica-Bold", textColor=accent, spaceAfter=5, spaceBefore=10)
    body_s    = ParagraphStyle("bs", fontSize=10, fontName="Helvetica", textColor=dark_txt, leading=16, spaceAfter=6)
    bullet_s  = ParagraphStyle("buls", fontSize=10, fontName="Helvetica", textColor=dark_txt, leading=16, spaceAfter=4, leftIndent=14)
    part_s    = ParagraphStyle("pts", fontSize=11, fontName="Helvetica-Bold", textColor=white, spaceAfter=6, spaceBefore=8, backColor=navy, borderPad=6)

    story = []
    story.append(Spacer(1, 0.1*inch))
    story.append(Paragraph("M&A DEAL SCREENER", title_s))
    story.append(Paragraph("AI-Powered Acquisition Intelligence Report", sub_s))
    story.append(Spacer(1, 0.1*inch))

    verdict  = d.get("recommendation", {}).get("verdict", "")
    v_title  = d.get("recommendation", {}).get("verdict_title", "")
    rec_name = d.get("deep_dive", {}).get("target_name", "")

    meta = [
        ["Acquirer", acquirer, "Industry", industry],
        ["Region", region, "Deal Objective", objective],
        ["Budget", budget, "Recommended Target", rec_name],
        ["Verdict", verdict, "Generated", datetime.now().strftime("%B %d, %Y")],
    ]
    mt = Table(meta, colWidths=[1.2*inch, 2.4*inch, 1.2*inch, 2.4*inch])
    mt.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,-1), light_bg),
        ("TEXTCOLOR",  (0,0), (-1,-1), dark_txt),
        ("TEXTCOLOR",  (0,0), (0,-1), accent),
        ("TEXTCOLOR",  (2,0), (2,-1), accent),
        ("FONTNAME",   (0,0), (0,-1), "Helvetica-Bold"),
        ("FONTNAME",   (2,0), (2,-1), "Helvetica-Bold"),
        ("FONTSIZE",   (0,0), (-1,-1), 9),
        ("GRID",       (0,0), (-1,-1), 0.5, mid_bg),
        ("ROWBACKGROUNDS", (0,0), (-1,-1), [light_bg, white]),
        ("PADDING",    (0,0), (-1,-1), 7),
    ]))
    story.append(mt)
    story.append(HRFlowable(width="100%", thickness=1, color=accent, spaceAfter=8, spaceBefore=12))

    # Acquirer summary
    story.append(Paragraph("ACQUIRER OVERVIEW", section_s))
    story.append(HRFlowable(width="100%", thickness=0.5, color=mid_bg, spaceAfter=5))
    story.append(Paragraph(d.get("acquirer_summary", ""), body_s))

    # PART 1 — Targets
    story.append(Paragraph("PART 1 — DEAL SCREENER: ACQUISITION TARGETS", part_s))
    targets = d.get("targets", [])
    for t in targets:
        rec_label = " [RECOMMENDED]" if t.get("recommended") else ""
        t_data = [
            [Paragraph(f"{t.get('name','')}{rec_label}", ParagraphStyle("tn", fontSize=10, fontName="Helvetica-Bold", textColor=accent if t.get("recommended") else dark_txt)),
             Paragraph(t.get("description",""), ParagraphStyle("td", fontSize=9, fontName="Helvetica", textColor=muted))],
            [Paragraph(f"Strategic Fit: {t.get('strategic_fit',0)}/10  |  Financial Attractiveness: {t.get('financial_attractiveness',0)}/10  |  Integration: {t.get('integration_complexity','')}  |  Risk: {t.get('risk_level','')}  |  Deal Score: {t.get('deal_score',0)}/100",
              ParagraphStyle("ts2", fontSize=9, fontName="Helvetica-Bold", textColor=green_c if t.get("deal_score",0)>=75 else yellow_c)), ""]
        ]
        tt = Table(t_data, colWidths=[3.0*inch, 4.2*inch])
        tt.setStyle(TableStyle([
            ("BACKGROUND", (0,0), (-1,-1), colors.HexColor("#EAF4FB") if t.get("recommended") else light_bg),
            ("BOX",        (0,0), (-1,-1), 1, colors.HexColor("#90CAE8") if t.get("recommended") else mid_bg),
            ("SPAN",       (0,1), (-1,1)),
            ("PADDING",    (0,0), (-1,-1), 8),
            ("VALIGN",     (0,0), (-1,-1), "TOP"),
        ]))
        story.append(tt)
        story.append(Spacer(1, 0.06*inch))

    # PART 2 — Deep Dive
    story.append(Spacer(1, 0.1*inch))
    story.append(HRFlowable(width="100%", thickness=1, color=accent, spaceAfter=8))
    story.append(Paragraph("PART 2 — DEAL ANALYSIS: DEEP DIVE", part_s))
    dd = d.get("deep_dive", {})
    story.append(Paragraph(f"Target: {dd.get('target_name','')}", ParagraphStyle("ddt", fontSize=11, fontName="Helvetica-Bold", textColor=accent, spaceAfter=6, spaceBefore=4)))
    story.append(Paragraph("STRATEGIC OVERVIEW", section_s))
    story.append(HRFlowable(width="100%", thickness=0.5, color=mid_bg, spaceAfter=5))
    for para in dd.get("overview","").split("\n\n"):
        if para.strip():
            story.append(Paragraph(para.strip(), body_s))

    story.append(Paragraph("SYNERGY ANALYSIS", section_s))
    story.append(HRFlowable(width="100%", thickness=0.5, color=mid_bg, spaceAfter=5))
    syn = dd.get("synergies", {})
    syn_data = [
        ["Revenue Synergy",          syn.get("revenue_synergy","—"),   "Cost Synergy",             syn.get("cost_synergy","—")],
        ["Distribution Leverage",    syn.get("distribution_leverage","—"), "Brand Complementarity", syn.get("brand_complementarity","—")],
        ["Valuation Range",          syn.get("valuation_range","—"),    "EV/Revenue Multiple",      syn.get("ev_revenue_multiple","—")],
    ]
    st2 = Table(syn_data, colWidths=[1.5*inch, 2.1*inch, 1.5*inch, 2.1*inch])
    st2.setStyle(TableStyle([
        ("BACKGROUND",  (0,0), (-1,-1), light_bg),
        ("TEXTCOLOR",   (0,0), (0,-1), accent),
        ("TEXTCOLOR",   (2,0), (2,-1), accent),
        ("TEXTCOLOR",   (1,0), (1,-1), dark_txt),
        ("TEXTCOLOR",   (3,0), (3,-1), dark_txt),
        ("FONTNAME",    (0,0), (0,-1), "Helvetica-Bold"),
        ("FONTNAME",    (2,0), (2,-1), "Helvetica-Bold"),
        ("FONTSIZE",    (0,0), (-1,-1), 9),
        ("GRID",        (0,0), (-1,-1), 0.5, mid_bg),
        ("ROWBACKGROUNDS", (0,0), (-1,-1), [light_bg, white]),
        ("PADDING",     (0,0), (-1,-1), 7),
    ]))
    story.append(st2)

    story.append(Paragraph("RISKS & DEAL BREAKERS", ParagraphStyle("rs", fontSize=9, fontName="Helvetica-Bold", textColor=red_c, spaceAfter=5, spaceBefore=10)))
    story.append(HRFlowable(width="100%", thickness=0.5, color=mid_bg, spaceAfter=5))
    story.append(Paragraph(dd.get("risks",""), body_s))

    story.append(Paragraph("DUE DILIGENCE CHECKLIST", section_s))
    story.append(HRFlowable(width="100%", thickness=0.5, color=mid_bg, spaceAfter=5))
    for item in dd.get("due_diligence", []):
        p_color = {"high": red_c, "medium": yellow_c, "low": green_c}.get(item.get("priority","").lower(), yellow_c)
        story.append(Paragraph(f"[{item.get('priority','').upper()}]  {item.get('item','')}", ParagraphStyle("dd",
            fontSize=9, fontName="Helvetica", textColor=dark_txt, leading=15, spaceAfter=4, leftIndent=10)))

    # PART 3 — Recommendation
    story.append(Spacer(1, 0.15*inch))
    story.append(HRFlowable(width="100%", thickness=1, color=accent, spaceAfter=8))
    story.append(Paragraph("PART 3 — DEAL RECOMMENDATION", part_s))
    rec = d.get("recommendation", {})
    v_color_pdf = {"GO": green_c, "NO-GO": red_c, "CONDITIONAL GO": yellow_c}.get(rec.get("verdict",""), yellow_c)
    v_bg = {"GO": colors.HexColor("#EAF7EE"), "NO-GO": colors.HexColor("#FCEBEB"), "CONDITIONAL GO": colors.HexColor("#FAEEDA")}.get(rec.get("verdict",""), colors.HexColor("#FAEEDA"))
    v_border = {"GO": colors.HexColor("#A8D5B5"), "NO-GO": colors.HexColor("#F7C1C1"), "CONDITIONAL GO": colors.HexColor("#FAC775")}.get(rec.get("verdict",""), colors.HexColor("#FAC775"))

    v_data = [
        [Paragraph(f"Verdict: {rec.get('verdict','')} — {rec.get('verdict_title','')}", ParagraphStyle("vt", fontSize=11, fontName="Helvetica-Bold", textColor=v_color_pdf))],
        [Paragraph(rec.get("rationale",""), body_s)]
    ]
    vt = Table(v_data, colWidths=[7.0*inch])
    vt.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,-1),v_bg),("BOX",(0,0),(-1,-1),1,v_border),("PADDING",(0,0),(-1,-1),10)]))
    story.append(vt)
    story.append(Spacer(1, 0.1*inch))

    step_bgs    = {"01": colors.HexColor("#EAF4FB"), "02": colors.HexColor("#FDF0EA"), "03": colors.HexColor("#EAF7EE")}
    step_bdr    = {"01": colors.HexColor("#90CAE8"), "02": colors.HexColor("#F0B08A"), "03": colors.HexColor("#A8D5B5")}
    step_colors = {"01": accent, "02": accent2, "03": green_c}

    for step in rec.get("steps", []):
        num = step.get("number","01")
        sd = [[Paragraph(f"Step {num} — {step.get('timing','')}  |  {step.get('heading','')}", ParagraphStyle("sh", fontSize=10, fontName="Helvetica-Bold", textColor=step_colors.get(num,accent)))],
              [Paragraph(step.get("description",""), ParagraphStyle("sd", fontSize=9, fontName="Helvetica", textColor=dark_txt, leading=15))]]
        st3 = Table(sd, colWidths=[7.0*inch])
        st3.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,-1),step_bgs.get(num,light_bg)),("BOX",(0,0),(-1,-1),1,step_bdr.get(num,mid_bg)),("PADDING",(0,0),(-1,-1),10)]))
        story.append(st3)
        story.append(Spacer(1, 0.07*inch))

    story.append(Spacer(1, 0.15*inch))
    story.append(HRFlowable(width="100%", thickness=0.5, color=muted, spaceAfter=5))
    story.append(Paragraph("This report is AI-generated for strategic reference. Validate with licensed financial advisors before executing any M&A transaction.",
        ParagraphStyle("foot", fontSize=8, fontName="Helvetica", textColor=muted, alignment=TA_CENTER)))

    doc.build(story)
    buffer.seek(0)
    return buffer


# ── HEADER ────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero-header">
    <div class="hero-title">🏦 M&A DEAL SCREENER</div>
    <div class="hero-sub">AI-powered acquisition target screening · Deep deal analysis · Strategic recommendations</div>
</div>
""", unsafe_allow_html=True)

# ── INPUTS ────────────────────────────────────────────────────────────────────
c1, c2, c3 = st.columns(3)
with c1:
    st.markdown('<div class="input-label">🏢 Acquirer Company</div>', unsafe_allow_html=True)
    acquirer = st.text_input("acq", label_visibility="collapsed", placeholder="e.g. Tata Consumer, Reliance, Infosys...", key="acq_input")
with c2:
    st.markdown('<div class="input-label">🏭 Industry</div>', unsafe_allow_html=True)
    industry = st.text_input("ind", label_visibility="collapsed", placeholder="e.g. FMCG, Tech, Pharma...", key="ind_input")
with c3:
    st.markdown('<div class="input-label">🌍 Region</div>', unsafe_allow_html=True)
    region = st.text_input("reg", label_visibility="collapsed", placeholder="e.g. India, Southeast Asia...", key="reg_input")

c4, c5, c6 = st.columns(3)
with c4:
    st.markdown('<div class="input-label">🎯 Deal Objective</div>', unsafe_allow_html=True)
    objective = st.selectbox("obj", options=["Market Expansion","Technology Acquisition","Vertical Integration","Talent Acquisition","Diversification"], label_visibility="collapsed", key="obj_input")
with c5:
    st.markdown('<div class="input-label">💰 Deal Size Budget</div>', unsafe_allow_html=True)
    budget = st.selectbox("bud", options=["Under $10M","$10M–$50M","$50M–$200M","$200M+"], label_visibility="collapsed", key="bud_input")
with c6:
    st.markdown('<div class="input-label">&nbsp;</div>', unsafe_allow_html=True)
    screen_btn = st.button("🔍 SCREEN TARGETS", use_container_width=True)

# ── SCREEN ────────────────────────────────────────────────────────────────────
if screen_btn:
    if not acquirer.strip() or not industry.strip() or not region.strip():
        st.warning("Please fill in Acquirer Company, Industry, and Region before screening.")
    else:
        with st.spinner(f"Screening acquisition targets for {acquirer.strip()}..."):
            try:
                st.session_state.deal_data  = screen_deals(acquirer.strip(), industry.strip(), region.strip(), objective, budget)
                st.session_state.acquirer   = acquirer.strip()
                st.session_state.industry   = industry.strip()
                st.session_state.region     = region.strip()
                st.session_state.objective  = objective
                st.session_state.budget     = budget
            except Exception as e:
                st.error(f"Screening failed. Please try again. Error: {str(e)}")

# ── RESULTS ───────────────────────────────────────────────────────────────────
if st.session_state.deal_data:
    d   = st.session_state.deal_data
    acq = st.session_state.acquirer or acquirer.strip()
    ind = st.session_state.industry or industry.strip()
    reg = st.session_state.region   or region.strip()
    obj = st.session_state.objective or objective
    bud = st.session_state.budget   or budget

    tab1, tab2, tab3 = st.tabs(["🎯 Deal Screener", "🔬 Deal Analysis", "✅ Deal Recommendation"])

    # ── TAB 1 ─────────────────────────────────────────────────────────────────
    with tab1:
        st.markdown(f"""
        <div style="background:var(--card);border:1px solid var(--border);border-top:2px solid var(--accent);border-radius:12px;padding:1.2rem 1.4rem;margin-bottom:1.2rem;">
            <div style="font-family:'Space Mono',monospace;font-size:1rem;font-weight:700;color:var(--text);">{acq} — Acquisition Target Screening</div>
            <div style="font-size:0.8rem;color:var(--muted);margin-top:3px;">{obj} · Budget: {bud} · Region: {reg}</div>
            <div style="font-size:0.9rem;color:#c8d8f0;line-height:1.75;margin-top:0.8rem;">{d.get("acquirer_summary","")}</div>
        </div>
        """, unsafe_allow_html=True)

        targets = d.get("targets", [])
        cols = st.columns(3)
        for i, t in enumerate(targets[:3]):
            with cols[i]:
                is_rec     = t.get("recommended", False)
                border_top = "border-top:2px solid #00d4ff;" if is_rec else "border-top:2px solid var(--border);"
                border_box = "border:2px solid #00d4ff;" if is_rec else "border:1px solid var(--border);"
                rec_html   = '<span style="background:rgba(0,212,255,0.1);color:#00d4ff;border:1px solid rgba(0,212,255,0.3);font-size:0.65rem;font-weight:700;letter-spacing:1px;padding:2px 8px;border-radius:8px;font-family:monospace;display:inline-block;margin-bottom:6px;">RECOMMENDED</span><br>' if is_rec else '<div style="height:20px;"></div>'
                st.markdown(f"""
                <div style="background:var(--card);{border_box}border-radius:12px;padding:1.3rem;height:100%;">
                    {rec_html}
                    <div style="font-family:'Space Mono',monospace;font-size:0.95rem;font-weight:700;color:var(--text);margin-bottom:3px;">{t.get("name","")}</div>
                    <div style="font-size:0.78rem;color:var(--muted);margin-bottom:12px;">{t.get("description","")}</div>
                    <div class="metric-row"><span class="metric-label">Strategic Fit</span><span class="metric-val" style="color:{score_color(t.get('strategic_fit',0))};">{t.get("strategic_fit",0)}/10</span></div>
                    <div class="metric-row"><span class="metric-label">Financial Attractiveness</span><span class="metric-val" style="color:{score_color(t.get('financial_attractiveness',0))};">{t.get("financial_attractiveness",0)}/10</span></div>
                    <div class="metric-row"><span class="metric-label">Integration Complexity</span><span class="metric-val" style="color:{complexity_color(t.get('integration_complexity',''))};">{t.get("integration_complexity","")}</span></div>
                    <div class="metric-row" style="border-bottom:none;"><span class="metric-label">Risk Level</span><span class="metric-val" style="color:{complexity_color(t.get('risk_level',''))};">{t.get("risk_level","")}</span></div>
                    <div style="display:flex;justify-content:space-between;align-items:center;margin-top:10px;padding-top:8px;border-top:1px solid var(--border);">
                        <span style="font-family:'Space Mono',monospace;font-size:0.65rem;color:var(--muted);letter-spacing:1px;text-transform:uppercase;">Deal Score</span>
                        <span style="font-family:'Space Mono',monospace;font-size:1.4rem;font-weight:700;color:{deal_score_color(t.get('deal_score',0))};">{t.get("deal_score",0)}/100</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)

    # ── TAB 2 ─────────────────────────────────────────────────────────────────
    with tab2:
        dd  = d.get("deep_dive", {})
        syn = dd.get("synergies", {})

        st.markdown(f"""
        <div class="analysis-card" style="border-top:2px solid var(--accent);">
            <div class="card-title" style="color:var(--accent);">🔬 Deep Dive — {dd.get("target_name","")}</div>
            <div class="card-body">{dd.get("overview","")}</div>
        </div>
        """, unsafe_allow_html=True)

        left2, right2 = st.columns(2)
        with left2:
            st.markdown(f"""
            <div class="analysis-card">
                <div class="card-title" style="color:#00e676;">📈 Synergy Analysis</div>
                <div class="metric-row"><span class="metric-label">Revenue Synergy</span><span class="metric-val" style="color:#00e676;">{syn.get("revenue_synergy","—")}</span></div>
                <div class="metric-row"><span class="metric-label">Cost Synergy</span><span class="metric-val" style="color:#00e676;">{syn.get("cost_synergy","—")}</span></div>
                <div class="metric-row"><span class="metric-label">Distribution Leverage</span><span class="metric-val" style="color:#00d4ff;">{syn.get("distribution_leverage","—")}</span></div>
                <div class="metric-row"><span class="metric-label">Brand Complementarity</span><span class="metric-val" style="color:#00d4ff;">{syn.get("brand_complementarity","—")}</span></div>
                <div class="metric-row"><span class="metric-label">Valuation Range</span><span class="metric-val" style="color:#ffd600;">{syn.get("valuation_range","—")}</span></div>
                <div class="metric-row"><span class="metric-label">EV/Revenue Multiple</span><span class="metric-val" style="color:#ffd600;">{syn.get("ev_revenue_multiple","—")}</span></div>
            </div>
            """, unsafe_allow_html=True)

        with right2:
            st.markdown(f"""
            <div class="analysis-card">
                <div class="card-title" style="color:#ff6b35;">⚠️ Risks & Deal Breakers</div>
                <div class="card-body">{dd.get("risks","")}</div>
            </div>
            """, unsafe_allow_html=True)

        dd_items = dd.get("due_diligence", [])
        items_html = "".join([
            f'<div style="display:flex;align-items:center;gap:10px;font-size:0.88rem;color:var(--text);padding:6px 8px;background:rgba(0,212,255,0.03);border-radius:6px;margin-bottom:5px;border-left:3px solid {priority_color(item.get("priority","medium"))};">'
            f'<span style="font-family:monospace;font-size:0.65rem;font-weight:700;color:{priority_color(item.get("priority","medium"))};text-transform:uppercase;white-space:nowrap;">{item.get("priority","").upper()}</span>'
            f'<span>{item.get("item","")}</span></div>'
            for item in dd_items
        ])
        st.markdown(f"""
        <div class="analysis-card">
            <div class="card-title" style="color:var(--accent);">📋 Due Diligence Checklist</div>
            <div class="card-body">{items_html}</div>
        </div>
        """, unsafe_allow_html=True)

    # ── TAB 3 ─────────────────────────────────────────────────────────────────
    with tab3:
        rec     = d.get("recommendation", {})
        verdict = rec.get("verdict", "CONDITIONAL GO")
        vc      = verdict_color(verdict)

        st.markdown(f"""
        <div style="background:var(--card);border:1px solid var(--border);border-top:2px solid {vc};border-radius:12px;padding:1.4rem;margin-bottom:1rem;">
            <div style="display:flex;align-items:center;gap:16px;">
                <div style="font-family:'Space Mono',monospace;font-size:1.6rem;font-weight:700;color:{vc};min-width:fit-content;">{verdict}</div>
                <div>
                    <div style="font-family:'Space Mono',monospace;font-size:0.95rem;font-weight:700;color:{vc};margin-bottom:5px;">{rec.get("verdict_title","")}</div>
                    <div style="font-size:0.9rem;color:#c8d8f0;line-height:1.8;">{rec.get("rationale","")}</div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown('<div style="font-family:Space Mono,monospace;font-size:0.68rem;font-weight:700;letter-spacing:2px;color:var(--accent);text-transform:uppercase;margin-bottom:0.8rem;">Next 3 steps</div>', unsafe_allow_html=True)

        for step in rec.get("steps", []):
            num   = step.get("number","01")
            color = step_color(num)
            ts    = tag_style(step.get("timing_tag","now"))
            st.markdown(f"""
            <div class="step-card">
                <div class="step-num" style="background:rgba(0,212,255,0.08);color:{color};border:1px solid {color}33;">{num}</div>
                <div style="flex:1;">
                    <span class="step-tag" style="{ts}">{step.get("timing","")}</span>
                    <div style="font-family:'Space Mono',monospace;font-size:0.85rem;font-weight:700;color:var(--text);margin-bottom:5px;">{step.get("heading","")}</div>
                    <div style="font-size:0.88rem;color:#c8d8f0;line-height:1.75;">{step.get("description","")}</div>
                </div>
            </div>
            """, unsafe_allow_html=True)

    # ── PDF ───────────────────────────────────────────────────────────────────
    st.markdown("---")
    st.markdown("<p style='color:#64748b;font-size:13px;text-align:center;'>📄 Download the full M&A analysis as a professional PDF report</p>", unsafe_allow_html=True)
    pc1, pc2, pc3 = st.columns([1,2,1])
    with pc2:
        with st.spinner("Preparing PDF..."):
            pdf_buf = generate_pdf(d, acq, ind, reg, obj, bud)
        fname = f"MA_Deal_Report_{acq.replace(' ','_')}_{datetime.now().strftime('%Y%m%d')}.pdf"
        st.download_button(
            label="📥 DOWNLOAD FULL REPORT AS PDF",
            data=pdf_buf,
            file_name=fname,
            mime="application/pdf",
            use_container_width=True
        )

else:
    st.markdown("""
    <div style="text-align:center;padding:4rem 0;opacity:0.3;">
        <div style="font-size:3.5rem;margin-bottom:1rem;">🏦</div>
        <div style="font-family:'Space Mono',monospace;font-size:0.75rem;color:#64748b;letter-spacing:2px;">
            ENTER ACQUIRER DETAILS AND HIT SCREEN TARGETS
        </div>
    </div>
    """, unsafe_allow_html=True)
