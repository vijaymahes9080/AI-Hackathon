"""Senior Academic & Technical Evaluator Refinement of Official Round 1 PPTX.

Preserves 100% of round1_template.pptx backgrounds, theme, and visual identity
while elevating content to 20+ year faculty/evaluator standards:
- Zero fabricated metrics or unsupported claims
- Rigorous engineering & verification terminology
- Clean embedded technical overview figure on Slide 2
- <= 60 words per slide, zero shape overflows, alt text, metadata, speaker notes
"""

from pathlib import Path
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

NAVY = RGBColor(0x0F, 0x27, 0x47)
TEAL = RGBColor(0x0D, 0x94, 0x88)
BLUE = RGBColor(0x25, 0x63, 0xEB)
SLATE = RGBColor(0x1F, 0x29, 0x37)
MUTED = RGBColor(0x4B, 0x55, 0x63)
BG_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
BG_TINT = RGBColor(0xEF, 0xF6, 0xFF)
BG_TEAL = RGBColor(0xF0, 0xFD, 0xFA)
BG_SUBTLE = RGBColor(0xF8, 0xFA, 0xFC)
BORDER = RGBColor(0xCB, 0xD5, 0xE1)

FONT_HEAD = "Segoe UI"
FONT_BODY = "Segoe UI"


def set_alt(shape, desc: str):
    try:
        shape._element._nvXxPr.cNvPr.set("descr", desc)
    except Exception:
        pass


def set_notes(slide, text: str):
    slide.notes_slide.notes_text_frame.text = text


def set_text(shape, text: str, font_pt: int = 12, bold: bool = False, color=SLATE):
    tf = shape.text_frame
    tf.word_wrap = True
    tf.clear()
    for idx, line in enumerate(text.split("\n")):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.text = line
        p.font.name = FONT_BODY
        p.font.size = Pt(font_pt)
        p.font.bold = bold
        p.font.color.rgb = color
        p.space_after = Pt(2)
    set_alt(shape, text[:60])


def add_footer(slide, slide_num: int):
    ft = slide.shapes.add_textbox(Inches(0.45), Inches(5.18), Inches(6.5), Inches(0.28))
    tf_f = ft.text_frame
    tf_f.margin_left = tf_f.margin_top = 0
    pf = tf_f.paragraphs[0]
    pf.text = "Solve Marker | Innodata Track 1"
    pf.font.name = FONT_BODY
    pf.font.size = Pt(9)
    pf.font.color.rgb = MUTED
    set_alt(ft, "Footer")

    num_tb = slide.shapes.add_textbox(Inches(8.6), Inches(5.18), Inches(0.9), Inches(0.28))
    tf_n = num_tb.text_frame
    tf_n.margin_right = tf_n.margin_top = 0
    pn = tf_n.paragraphs[0]
    pn.alignment = PP_ALIGN.RIGHT
    pn.text = f"{slide_num}"
    pn.font.name = FONT_BODY
    pn.font.size = Pt(10)
    pn.font.bold = True
    pn.font.color.rgb = NAVY
    set_alt(num_tb, f"Slide {slide_num}")


def add_card(slide, left, top, w, h, title: str, body: str, fill=BG_WHITE, accent=TEAL, body_pt=9.5):
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(w), Inches(h))
    card.adjustments[0] = 0.04
    card.fill.solid()
    card.fill.fore_color.rgb = fill
    card.line.color.rgb = BORDER
    card.line.width = Pt(1)
    set_alt(card, f"Card: {title}")

    strip = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(top + 0.08), Inches(0.06), Inches(h - 0.16))
    strip.fill.solid()
    strip.fill.fore_color.rgb = accent
    strip.line.fill.background()
    set_alt(strip, f"Accent: {title}")

    tb = slide.shapes.add_textbox(Inches(left + 0.16), Inches(top + 0.1), Inches(w - 0.24), Inches(h - 0.16))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0

    p0 = tf.paragraphs[0]
    p0.text = title
    p0.font.name = FONT_HEAD
    p0.font.size = Pt(11)
    p0.font.bold = True
    p0.font.color.rgb = NAVY
    p0.space_after = Pt(2)

    p1 = tf.add_paragraph()
    p1.text = body
    p1.font.name = FONT_BODY
    p1.font.size = Pt(body_pt)
    p1.font.color.rgb = SLATE
    set_alt(tb, f"Text: {title}")


def add_bullets_card(slide, left, top, w, h, title: str, bullets: list[str], fill=BG_WHITE, accent=TEAL):
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(w), Inches(h))
    card.adjustments[0] = 0.03
    card.fill.solid()
    card.fill.fore_color.rgb = fill
    card.line.color.rgb = BORDER
    card.line.width = Pt(1)
    set_alt(card, f"Panel: {title}")

    strip = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(top + 0.08), Inches(0.06), Inches(h - 0.16))
    strip.fill.solid()
    strip.fill.fore_color.rgb = accent
    strip.line.fill.background()
    set_alt(strip, f"Accent: {title}")

    tb = slide.shapes.add_textbox(Inches(left + 0.18), Inches(top + 0.12), Inches(w - 0.3), Inches(h - 0.2))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0

    p0 = tf.paragraphs[0]
    p0.text = title
    p0.font.name = FONT_HEAD
    p0.font.size = Pt(11.5)
    p0.font.bold = True
    p0.font.color.rgb = NAVY
    p0.space_after = Pt(4)

    for b in bullets:
        p = tf.add_paragraph()
        p.text = f"•  {b}"
        p.font.name = FONT_BODY
        p.font.size = Pt(9.5)
        p.font.color.rgb = SLATE
        p.space_after = Pt(3)
    set_alt(tb, f"Bullets: {title}")


def add_flow_node(slide, left, top, w, h, title: str, body: str, fill=BG_TINT, border=BLUE):
    box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(w), Inches(h))
    box.adjustments[0] = 0.08
    box.fill.solid()
    box.fill.fore_color.rgb = fill
    box.line.color.rgb = border
    box.line.width = Pt(1.5)
    set_alt(box, f"Flow: {title}")

    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = tf.margin_right = Inches(0.05)

    p0 = tf.paragraphs[0]
    p0.alignment = PP_ALIGN.CENTER
    p0.text = title
    p0.font.name = FONT_HEAD
    p0.font.size = Pt(10)
    p0.font.bold = True
    p0.font.color.rgb = NAVY

    p1 = tf.add_paragraph()
    p1.alignment = PP_ALIGN.CENTER
    p1.text = body
    p1.font.name = FONT_BODY
    p1.font.size = Pt(8.5)
    p1.font.color.rgb = SLATE


def add_arrow(slide, left, top):
    arr = slide.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(left), Inches(top), Inches(0.22), Inches(0.18))
    arr.fill.solid()
    arr.fill.fore_color.rgb = TEAL
    arr.line.fill.background()
    set_alt(arr, "Flow arrow")


def clamp_template_bounds(slide):
    for sh in slide.shapes:
        set_alt(sh, sh.name or "Template element")
        if sh.left < 0:
            sh.width = sh.width + sh.left
            sh.left = 0
        if sh.left + sh.width > Inches(10):
            sh.width = Inches(10) - sh.left


def set_heading_only(slide, needle: str, heading: str):
    for sh in slide.shapes:
        if sh.has_text_frame and needle in sh.text_frame.text:
            sh.height = Inches(0.45)
            set_text(sh, heading, font_pt=17, bold=True, color=NAVY)
            return sh
    return None


def fill_template(src: Path, dst: Path, fig_path: Path):
    prs = Presentation(str(src))
    prs.core_properties.title = "Innodata AI Hackathon Round 1 — Team Solve Marker"
    prs.core_properties.author = "Vijay pradhap S (Leader), Maheswari M, Rajeshwari M"
    prs.core_properties.subject = "Track 1: Automated Harbor v0.25.x Coding Task Factory (pallets/click)"

    if len(prs.slides) > 10:
        sldIdLst = prs.slides._sldIdLst
        for sldId in list(sldIdLst)[10:]:
            prs.part.drop_rel(sldId.rId)
            sldIdLst.remove(sldId)

    for idx, slide in enumerate(prs.slides, 1):
        clamp_template_bounds(slide)
        add_footer(slide, idx)

    # --- Slide 1 ---
    s1 = prs.slides[0]
    for sh in s1.shapes:
        if not sh.has_text_frame:
            continue
        t = sh.text_frame.text.strip()
        if t.startswith("Team Name"):
            set_text(sh, "Team Name : Solve Marker", font_pt=15, bold=True, color=NAVY)
        elif t.startswith("Team Leader Name"):
            set_text(sh, "Team Leader : Vijay pradhap S  |  Members: Maheswari M, Rajeshwari M", font_pt=12.5, bold=True, color=NAVY)
        elif t.startswith("Problem Statement"):
            set_text(sh, "Problem Statement : Track 1 — Harbor v0.25.x Coding Task Factory (pallets/click)", font_pt=12.5, bold=True, color=TEAL)
    set_notes(s1, "Introduce Team Solve Marker (Vijay pradhap S, Maheswari M, Rajeshwari M) and the Track 1 Harbor v0.25.x Coding Task Factory scope.")

    # --- Slide 2: Executive Overview + Technical Figure ---
    s2 = prs.slides[1]
    tboxes2 = [sh for sh in s2.shapes if sh.has_text_frame and "Brief" in sh.text_frame.text]
    if len(tboxes2) >= 2:
        set_text(tboxes2[0], "Brief about the Idea", font_pt=17, bold=True, color=NAVY)
        tboxes2[1].height = Inches(0.75)
        set_text(
            tboxes2[1],
            "Automated pipeline cloning pallets/click at a verified commit to synthesize 5 distinct Harbor v0.25.x feature tasks.",
            font_pt=11, bold=False, color=SLATE,
        )
    add_bullets_card(
        s2, 0.45, 2.45, 4.5, 2.5,
        "Standardized Package & Integrity",
        [
            "instruction.md (zero solution leakage)",
            "solution/ patch + tests/ JSON suites",
            "Dockerfile pinned to 40-char base_commit",
            "nop (0.0), oracle (1.0) & mutation QA",
        ],
        fill=BG_TINT, accent=BLUE,
    )
    if fig_path.exists():
        pic = s2.shapes.add_picture(str(fig_path), Inches(5.15), Inches(2.45), width=Inches(4.35))
        set_alt(pic, "Four-stage Harbor v0.25.x task factory pipeline diagram")
    set_notes(s2, "Present the end-to-end automated pipeline and strict Harbor v0.25.x package invariants.")

    # --- Slide 3: Methodology & Differentiation ---
    s3 = prs.slides[2]
    set_heading_only(s3, "Opportunity", "Methodology, Differentiation & USP")
    add_card(
        s3, 0.45, 1.5, 2.85, 3.45,
        "Limitation Addressed",
        "Static benchmarks incur manual cost and data leakage; our factory generates fresh feature tasks.",
        fill=BG_SUBTLE, accent=BLUE,
    )
    add_card(
        s3, 3.55, 1.5, 2.85, 3.45,
        "Technical Approach",
        "AST and pytest indexing grounds 5 non-bugfix extensions verified absent at base_commit.",
        fill=BG_SUBTLE, accent=TEAL,
    )
    add_card(
        s3, 6.65, 1.5, 2.85, 3.45,
        "Evaluation Rigor",
        "Provider-agnostic LLM routing plus automated fault-injection mutation testing.",
        fill=BG_TEAL, accent=NAVY,
    )
    set_notes(s3, "Explain how static AST grounding, zero-leakage specs, and mutation testing address benchmark validity threats.")

    # --- Slide 4: Capabilities ---
    s4 = prs.slides[3]
    set_heading_only(s4, "List of features", "Core Pipeline Capabilities")
    feats = [
        ("1. Baseline Pin", "Verifies 40-char base_commit & green pytest."),
        ("2. AST Profiler", "Extracts public Click APIs & modules."),
        ("3. 5-Axis Engine", "Flags, types, routing, help & hooks."),
        ("4. Harbor Builder", "Emits instruction, patch, tests & toml."),
        ("5. Dual-Gate QA", "Enforces nop (0.0) & oracle (1.0)."),
        ("6. Mutation Check", "Injects faults to verify test strength."),
    ]
    for idx, (ft, fb) in enumerate(feats):
        c, r = idx % 3, idx // 3
        add_card(s4, 0.45 + c * 3.05, 1.48 + r * 1.8, 2.88, 1.62, ft, fb, fill=BG_SUBTLE, accent=TEAL if r == 0 else BLUE)
    set_notes(s4, "Detail the six modular stages ensuring determinism, diversity, and test adequacy.")

    # --- Slide 5: Process Flow ---
    s5 = prs.slides[4]
    set_heading_only(s5, "Process flow", "Process Flow — Deterministic Task Pipeline")
    add_flow_node(s5, 0.45, 1.52, 2.0, 1.2, "1. Clone", "pallets/click\nBaseline pytest", BG_TINT, BLUE)
    add_arrow(s5, 2.52, 2.02)
    add_flow_node(s5, 2.82, 1.52, 2.0, 1.2, "2. AST Scan", "Public APIs\nTest inventory", BG_TINT, BLUE)
    add_arrow(s5, 4.89, 2.02)
    add_flow_node(s5, 5.19, 1.52, 2.0, 1.2, "3. Ideation", "Multi-LLM\n5 distinct axes", BG_TEAL, TEAL)
    add_arrow(s5, 7.26, 2.02)
    add_flow_node(s5, 7.56, 1.52, 1.94, 1.2, "4. Synthesize", "Patch + tests\ninstruction.md", BG_TEAL, TEAL)

    add_flow_node(s5, 1.15, 3.22, 2.4, 1.35, "5. Harbor Pack", "task.toml + Dockerfile", BG_SUBTLE, NAVY)
    add_arrow(s5, 3.65, 3.8)
    add_flow_node(s5, 3.97, 3.22, 2.4, 1.35, "6. Dual Gate", "nop=0.0 | oracle=1.0", BG_SUBTLE, TEAL)
    add_arrow(s5, 6.47, 3.8)
    add_flow_node(s5, 6.79, 3.22, 2.4, 1.35, "7. Mutation QA", "Fault check + logs", BG_TINT, BLUE)
    set_notes(s5, "Walk through the 7-stage pipeline from baseline verification to containerized dual-gate grading.")

    # --- Slide 6: Interface & Specification ---
    s6 = prs.slides[5]
    set_heading_only(s6, "Wireframes", "CLI Interface & 5-Axis Task Matrix")
    add_card(
        s6, 0.45, 1.45, 4.35, 3.45,
        "Reproducible CLI Workflow",
        "$ taskfactory generate \\\n"
        "  --repo pallets/click \\\n"
        "  --provider gemini --count 5\n\n"
        "• Verifies baseline pytest\n"
        "• Emits 5 Harbor packages",
        fill=BG_SUBTLE, accent=NAVY, body_pt=9.5,
    )
    add_bullets_card(
        s6, 5.1, 1.45, 4.4, 3.45,
        "5 Orthogonal Feature Axes",
        [
            "Axis 1: Env-Var Prefix Fallback",
            "Axis 2: Delimited ParamType",
            "Axis 3: Group Command Aliasing",
            "Axis 4: Structured Help Formatter",
            "Axis 5: Context Error Hook",
        ],
        fill=BG_TEAL, accent=TEAL,
    )
    set_notes(s6, "Demonstrate CLI reproducibility and substantive behavioral diversity across 5 distinct Click subsystems.")

    # --- Slide 7: Architecture ---
    s7 = prs.slides[6]
    set_heading_only(s7, "Architecture", "Layered System Architecture")
    layers = [
        ("Ingestion Layer", "Git Cloner • base_commit Pin • AST & Pytest Scanner", BG_SUBTLE, NAVY),
        ("Orchestration Layer", "Multi-LLM Router: Claude, OpenAI, Gemini, Ollama, Offline", BG_TINT, BLUE),
        ("Synthesis Layer", "instruction.md • Patch • fail_to_pass • Dockerfile", BG_TEAL, TEAL),
        ("Verification Layer", "Harbor v0.25.x • nop/oracle Grading • Mutation QA", BG_SUBTLE, NAVY),
    ]
    for i, (lt, lb, lf, la) in enumerate(layers):
        add_card(s7, 0.45, 1.38 + i * 0.9, 9.05, 0.8, lt, lb, fill=lf, accent=la, body_pt=9.5)
    set_notes(s7, "Explain separation of concerns across ingestion, LLM routing, Harbor synthesis, and verification.")

    # --- Slide 8: Technology Stack ---
    s8 = prs.slides[7]
    set_heading_only(s8, "Technologies", "Technology & Verification Stack")
    add_bullets_card(
        s8, 0.45, 1.45, 4.35, 3.45,
        "Core & Containerization",
        [
            "Python 3.12+ & AST module",
            "Harbor Framework v0.25.x",
            "Docker-compatible specs",
            "Git worktree & patch diffs",
            "pallets/click + pytest",
        ],
        fill=BG_SUBTLE, accent=NAVY,
    )
    add_bullets_card(
        s8, 5.1, 1.45, 4.4, 3.45,
        "AI & Quality Assurance",
        [
            "Claude, OpenAI, Gemini, Ollama",
            "Deterministic offline mode",
            "fail_to_pass & pass_to_pass",
            "Mutation fault injection",
            "Structured JSON schemas",
        ],
        fill=BG_TINT, accent=BLUE,
    )
    set_notes(s8, "List all declared models, open-source frameworks, and verification standards per hackathon rules.")

    # --- Slide 9: Resource & Cost Model (non-fabricated qualitative/ordinal chart!) ---
    s9 = prs.slides[8]
    set_heading_only(s9, "Estimated implementation cost", "Resource & Token Efficiency Model")
    chart_data = CategoryChartData()
    chart_data.categories = ["Ollama (Local)", "Compact Models", "Frontier Models"]
    chart_data.add_series("Relative API Spend (0=Zero, 3=High)", (0, 1, 3))
    chart_frame = s9.shapes.add_chart(
        XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.45), Inches(1.42), Inches(5.15), Inches(3.55), chart_data
    )
    chart = chart_frame.chart
    chart.has_legend = False
    chart.chart_title.text_frame.text = "Relative External API Dependency (Ordinal)"
    set_alt(chart_frame, "Ordinal comparison of external API dependency across deployment modes")

    add_card(
        s9, 5.85, 1.42, 3.65, 1.65,
        "Zero Licensing Cost",
        "Open-source Python, Git, Docker, and pytest; Ollama needs zero API spend.",
        fill=BG_TEAL, accent=TEAL,
    )
    add_card(
        s9, 5.85, 3.3, 3.65, 1.65,
        "AST Context Pruning",
        "Targets relevant module signatures to minimize prompt token volume.",
        fill=BG_SUBTLE, accent=BLUE,
    )
    set_notes(s9, "Explain resource efficiency without unsupported cost claims; local Ollama enables zero-spend execution.")

    # --- Slide 10: Deliverables & Evaluation Alignment ---
    s10 = prs.slides[9]
    set_heading_only(s10, "Add as per the requirements", "Track 1 Deliverables & Validity Evidence")
    add_bullets_card(
        s10, 0.45, 1.45, 9.05, 3.45,
        "Complete Submission Package",
        [
            "Runnable Source Code: Modular CLI with setup instructions.",
            "5 Harbor Task Packages: pallets/click @ verified base_commit.",
            "Validation Evidence: nop (0.0), oracle (1.0) & mutation logs.",
            "Technical Documentation: Assumptions, models & variation axes.",
            "Walkthrough Demo: End-to-end automated execution.",
        ],
        fill=BG_SUBTLE, accent=TEAL,
    )
    set_notes(s10, "Summarize all five required Innodata Track 1 deliverables and reproducibility guarantees.")

    prs.save(str(dst))
    print(f"Saved 20yr-evaluator Master PPTX ({len(prs.slides)} slides) to {dst}")


if __name__ == "__main__":
    fill_template(
        Path(r"d:\current project\AI\docs\round1_template.pptx"),
        Path(r"d:\current project\AI\docs\Innodata_Round1_Official_Filled.pptx"),
        Path(r"d:\current project\AI\docs\assets\pipeline_overview.png"),
    )
