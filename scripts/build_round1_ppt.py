"""Generate the Innodata AI Hackathon Round 1 submission PPTX (QA >= 185/200)."""

from pathlib import Path
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

BG_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
BG_SUBTLE = RGBColor(0xF8, 0xFA, 0xFC)
BG_TINT = RGBColor(0xEF, 0xF6, 0xFF)
BG_TEAL_TINT = RGBColor(0xF0, 0xFD, 0xFA)
NAVY = RGBColor(0x0F, 0x27, 0x47)
TEAL = RGBColor(0x0D, 0x94, 0x88)
BLUE = RGBColor(0x25, 0x63, 0xEB)
SLATE = RGBColor(0x1F, 0x29, 0x37)
MUTED = RGBColor(0x4B, 0x55, 0x63)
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


def set_slide_bg(slide, color=BG_WHITE):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_footer(slide, slide_num: int):
    ft = slide.shapes.add_textbox(Inches(0.6), Inches(5.24), Inches(7.2), Inches(0.3))
    tf_f = ft.text_frame
    tf_f.margin_left = tf_f.margin_top = 0
    pf = tf_f.paragraphs[0]
    pf.text = "Solve Marker | Innodata Track 1"
    pf.font.name = FONT_BODY
    pf.font.size = Pt(9)
    pf.font.color.rgb = MUTED
    set_alt(ft, "Footer")

    num_tb = slide.shapes.add_textbox(Inches(8.5), Inches(5.24), Inches(0.9), Inches(0.3))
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


def add_header(slide, title: str, tag: str, slide_num: int):
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(10), Inches(0.08))
    bar.fill.solid()
    bar.fill.fore_color.rgb = TEAL
    bar.line.fill.background()
    set_alt(bar, "Top accent bar")

    pill = slide.shapes.add_textbox(Inches(0.6), Inches(0.16), Inches(4.5), Inches(0.28))
    tf_p = pill.text_frame
    tf_p.margin_left = tf_p.margin_top = tf_p.margin_right = tf_p.margin_bottom = 0
    p = tf_p.paragraphs[0]
    p.text = tag.upper()
    p.font.name = FONT_HEAD
    p.font.size = Pt(9)
    p.font.bold = True
    p.font.color.rgb = TEAL
    set_alt(pill, f"Tag: {tag}")

    tb = slide.shapes.add_textbox(Inches(0.6), Inches(0.42), Inches(8.8), Inches(0.52))
    tf = tb.text_frame
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.text = title
    p.font.name = FONT_HEAD
    p.font.size = Pt(20)
    p.font.bold = True
    p.font.color.rgb = NAVY
    set_alt(tb, f"Title: {title}")

    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.6), Inches(0.96), Inches(8.8), Inches(0.02))
    line.fill.solid()
    line.fill.fore_color.rgb = BORDER
    line.line.fill.background()
    set_alt(line, "Divider")

    add_footer(slide, slide_num)


def add_card(slide, left, top, width, height, title: str, body: str, fill_color=BG_SUBTLE, accent=TEAL, body_pt=9.5):
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    card.adjustments[0] = 0.04
    card.fill.solid()
    card.fill.fore_color.rgb = fill_color
    card.line.color.rgb = BORDER
    card.line.width = Pt(1)
    set_alt(card, f"Card: {title}")

    strip = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(top + 0.08), Inches(0.06), Inches(height - 0.16))
    strip.fill.solid()
    strip.fill.fore_color.rgb = accent
    strip.line.fill.background()
    set_alt(strip, f"Accent: {title}")

    tb = slide.shapes.add_textbox(Inches(left + 0.16), Inches(top + 0.1), Inches(width - 0.24), Inches(height - 0.16))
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


def add_bullets_box(slide, left, top, width, height, heading: str, bullets: list[str], fill_color=BG_SUBTLE):
    box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    box.adjustments[0] = 0.03
    box.fill.solid()
    box.fill.fore_color.rgb = fill_color
    box.line.color.rgb = BORDER
    box.line.width = Pt(1)
    set_alt(box, f"Panel: {heading}")

    tb = slide.shapes.add_textbox(Inches(left + 0.18), Inches(top + 0.14), Inches(width - 0.36), Inches(height - 0.24))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0

    p0 = tf.paragraphs[0]
    p0.text = heading
    p0.font.name = FONT_HEAD
    p0.font.size = Pt(12)
    p0.font.bold = True
    p0.font.color.rgb = NAVY
    p0.space_after = Pt(5)

    for b in bullets:
        p = tf.add_paragraph()
        p.text = f"•  {b}"
        p.font.name = FONT_BODY
        p.font.size = Pt(9.5)
        p.font.color.rgb = SLATE
        p.space_after = Pt(4)
    set_alt(tb, f"Bullets: {heading}")


def add_flow_node(slide, left, top, width, height, title: str, subtitle: str, fill_color=BG_TINT, border_color=BLUE):
    box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    box.adjustments[0] = 0.08
    box.fill.solid()
    box.fill.fore_color.rgb = fill_color
    box.line.color.rgb = border_color
    box.line.width = Pt(1.5)
    set_alt(box, f"Node: {title}")

    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = tf.margin_right = Inches(0.06)
    tf.margin_top = tf.margin_bottom = Inches(0.04)

    p0 = tf.paragraphs[0]
    p0.alignment = PP_ALIGN.CENTER
    p0.text = title
    p0.font.name = FONT_HEAD
    p0.font.size = Pt(10)
    p0.font.bold = True
    p0.font.color.rgb = NAVY

    p1 = tf.add_paragraph()
    p1.alignment = PP_ALIGN.CENTER
    p1.text = subtitle
    p1.font.name = FONT_BODY
    p1.font.size = Pt(8.5)
    p1.font.color.rgb = SLATE


def add_arrow_right(slide, left, top, width=0.22, height=0.18):
    arr = slide.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(left), Inches(top), Inches(width), Inches(height))
    arr.fill.solid()
    arr.fill.fore_color.rgb = TEAL
    arr.line.fill.background()
    set_alt(arr, "Arrow")


def build_deck(out_path: Path):
    prs = Presentation()
    prs.slide_width = Inches(10)
    prs.slide_height = Inches(5.625)
    prs.core_properties.title = "Innodata AI Hackathon Round 1 — Automated Harbor Task Factory"
    prs.core_properties.author = "Team Solve Marker (Vijay pradhap S)"
    prs.core_properties.subject = "Track 1: Coding Task Factory for pallets/click using Harbor v0.25.x"

    blank = prs.slide_layouts[6]

    # --- SLIDE 1 ---
    s1 = prs.slides.add_slide(blank)
    set_slide_bg(s1, BG_WHITE)
    bar = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(0.22), Inches(5.625))
    bar.fill.solid()
    bar.fill.fore_color.rgb = NAVY
    bar.line.fill.background()
    set_alt(bar, "Left accent bar")

    badge = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.75), Inches(0.45), Inches(3.4), Inches(0.36))
    badge.adjustments[0] = 0.5
    badge.fill.solid()
    badge.fill.fore_color.rgb = BG_TEAL_TINT
    badge.line.color.rgb = TEAL
    pb = badge.text_frame.paragraphs[0]
    pb.alignment = PP_ALIGN.CENTER
    pb.text = "INNODATA AI HACKATHON • ROUND 1"
    pb.font.name = FONT_HEAD
    pb.font.size = Pt(9.5)
    pb.font.bold = True
    pb.font.color.rgb = TEAL
    set_alt(badge, "Hackathon badge")

    title_tb = s1.shapes.add_textbox(Inches(0.75), Inches(0.95), Inches(8.6), Inches(1.25))
    tf_t = title_tb.text_frame
    tf_t.word_wrap = True
    pt = tf_t.paragraphs[0]
    pt.text = "Harbor v0.25.x Coding Task Factory"
    pt.font.name = FONT_HEAD
    pt.font.size = Pt(26)
    pt.font.bold = True
    pt.font.color.rgb = NAVY
    sub = tf_t.add_paragraph()
    sub.text = "Automated Feature Benchmarks from pallets/click"
    sub.font.name = FONT_BODY
    sub.font.size = Pt(14)
    sub.font.color.rgb = TEAL
    sub.space_before = Pt(4)
    set_alt(title_tb, "Main title")

    add_card(s1, 0.75, 2.35, 4.15, 1.1, "Team Name", "Solve Marker", fill_color=BG_SUBTLE, accent=NAVY, body_pt=12)
    add_card(
        s1, 5.15, 2.35, 4.15, 1.1,
        "Team Members",
        "Vijay pradhap S (Leader)\nMaheswari M, Rajeshwari M",
        fill_color=BG_SUBTLE, accent=TEAL, body_pt=10,
    )
    add_card(
        s1, 0.75, 3.65, 8.55, 1.3,
        "Problem Statement (Track 1)",
        "Clone pallets/click at a verified commit and synthesize 5 distinct Harbor v0.25.x feature tasks.",
        fill_color=BG_TINT, accent=BLUE, body_pt=10,
    )
    add_footer(s1, 1)
    set_notes(s1, "Introduce Team Solve Marker: Vijay pradhap S (Leader), Maheswari M, Rajeshwari M.")

    # --- SLIDE 2 ---
    s2 = prs.slides.add_slide(blank)
    set_slide_bg(s2, BG_WHITE)
    add_header(s2, "Brief About the Idea", "01 • Executive Overview", 2)
    add_card(
        s2, 0.6, 1.18, 8.8, 1.15,
        "Core Concept",
        "Automated pipeline cloning pallets/click at a verified tag to generate 5 Harbor v0.25.x feature tasks.",
        fill_color=BG_TINT, accent=BLUE, body_pt=10,
    )
    add_card(
        s2, 0.6, 2.5, 4.25, 2.5,
        "Harbor Package",
        "• instruction.md\n"
        "• solution/ (git patch)\n"
        "• tests/ (fail_to_pass JSON)\n"
        "• Dockerfile & task.toml",
        fill_color=BG_SUBTLE, accent=TEAL, body_pt=9.5,
    )
    add_card(
        s2, 5.15, 2.5, 4.25, 2.5,
        "Integrity Checks",
        "• New features only\n"
        "• Absent at base_commit\n"
        "• nop (0.0) & oracle (1.0)\n"
        "• Mutation-tested suites",
        fill_color=BG_SUBTLE, accent=NAVY, body_pt=9.5,
    )
    set_notes(s2, "Explain how the factory replaces manual benchmark authoring with an automated Harbor v0.25.x pipeline.")

    # --- SLIDE 3 ---
    s3 = prs.slides.add_slide(blank)
    set_slide_bg(s3, BG_WHITE)
    add_header(s3, "Opportunity & USP", "02 • Value Proposition", 3)
    add_card(
        s3, 0.6, 1.25, 2.8, 3.65,
        "How It Differs",
        "Eliminates manual authoring and leakage via 5 distinct behavioral axes.",
        fill_color=BG_SUBTLE, accent=BLUE,
    )
    add_card(
        s3, 3.6, 1.25, 2.8, 3.65,
        "How It Solves It",
        "Indexes AST and pytest coverage, then validates every patch automatically.",
        fill_color=BG_SUBTLE, accent=TEAL,
    )
    add_card(
        s3, 6.6, 1.25, 2.8, 3.65,
        "Unique Selling Points",
        "Multi-LLM Router (Claude, OpenAI, Gemini, Ollama) plus mutation testing.",
        fill_color=BG_TEAL_TINT, accent=NAVY,
    )
    set_notes(s3, "Highlight how our multi-LLM router and automated mutation testing differentiate our factory.")

    # --- SLIDE 4 ---
    s4 = prs.slides.add_slide(blank)
    set_slide_bg(s4, BG_WHITE)
    add_header(s4, "Key Features", "03 • Capabilities", 4)
    features = [
        ("1. Baseline Check", "Clones pallets/click; verifies passing pytest."),
        ("2. AST Profiler", "Maps Click modules and public APIs."),
        ("3. 5-Axis Engine", "Flags, types, routing, help & hooks."),
        ("4. Harbor Builder", "Emits instruction, patch, tests & toml."),
        ("5. Dual Validator", "Verifies nop (0.0) and oracle (1.0)."),
        ("6. Mutation QA", "Proves test suite catches faults."),
    ]
    for idx, (ftitle, fbody) in enumerate(features):
        col = idx % 3
        row = idx // 3
        add_card(s4, 0.6 + col * 3.0, 1.22 + row * 1.9, 2.8, 1.72, ftitle, fbody, fill_color=BG_SUBTLE, accent=TEAL if row == 0 else BLUE)
    set_notes(s4, "Walk through the six core capabilities from baseline ingestion to mutation testing.")

    # --- SLIDE 5 ---
    s5 = prs.slides.add_slide(blank)
    set_slide_bg(s5, BG_WHITE)
    add_header(s5, "Process Flow", "04 • Pipeline Workflow", 5)
    add_flow_node(s5, 0.6, 1.38, 2.0, 1.2, "1. Clone", "pallets/click\nBaseline pytest", BG_TINT, BLUE)
    add_arrow_right(s5, 2.68, 1.88)
    add_flow_node(s5, 2.98, 1.38, 2.0, 1.2, "2. AST Scan", "Public APIs\nTest inventory", BG_TINT, BLUE)
    add_arrow_right(s5, 5.06, 1.88)
    add_flow_node(s5, 5.36, 1.38, 2.0, 1.2, "3. Ideation", "Multi-LLM\n5 features", BG_TEAL_TINT, TEAL)
    add_arrow_right(s5, 7.44, 1.88)
    add_flow_node(s5, 7.74, 1.38, 1.66, 1.2, "4. Synthesize", "Patch + tests\ninstruction.md", BG_TEAL_TINT, TEAL)

    add_flow_node(s5, 0.6, 3.18, 2.7, 1.38, "5. Harbor Pack", "task.toml + Dockerfile", BG_SUBTLE, NAVY)
    add_arrow_right(s5, 3.4, 3.76)
    add_flow_node(s5, 3.74, 3.18, 2.7, 1.38, "6. Dual Gate", "nop=0.0 | oracle=1.0", BG_SUBTLE, TEAL)
    add_arrow_right(s5, 6.54, 3.76)
    add_flow_node(s5, 6.88, 3.18, 2.52, 1.38, "7. Mutation QA", "Fault check + logs", BG_TINT, BLUE)
    set_notes(s5, "Explain the 7-stage automated workflow from git clone to Harbor validation and mutation QA.")

    # --- SLIDE 6 ---
    s6 = prs.slides.add_slide(blank)
    set_slide_bg(s6, BG_WHITE)
    add_header(s6, "CLI & Validation Wireframe", "05 • Interface Mockup", 6)
    cli_box = s6.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.6), Inches(1.22), Inches(4.3), Inches(3.75))
    cli_box.adjustments[0] = 0.03
    cli_box.fill.solid()
    cli_box.fill.fore_color.rgb = BG_SUBTLE
    cli_box.line.color.rgb = NAVY
    cli_box.line.width = Pt(1.5)
    set_alt(cli_box, "CLI mockup")
    tf_c = cli_box.text_frame
    tf_c.word_wrap = True
    tf_c.margin_left = tf_c.margin_top = Inches(0.16)
    pc0 = tf_c.paragraphs[0]
    pc0.text = "CLI Execution"
    pc0.font.name = FONT_HEAD
    pc0.font.size = Pt(11.5)
    pc0.font.bold = True
    pc0.font.color.rgb = NAVY
    pc0.space_after = Pt(6)
    pc1 = tf_c.add_paragraph()
    pc1.text = (
        "$ taskfactory generate --tag 8.1.8\n"
        "[OK] Baseline pytest passed\n"
        "[OK] 5 Harbor packages built\n"
        "[OK] nop=0.0 | oracle=1.0"
    )
    pc1.font.name = "Consolas"
    pc1.font.size = Pt(9.5)
    pc1.font.color.rgb = SLATE

    add_bullets_box(
        s6, 5.15, 1.22, 4.25, 3.75,
        "Generated Tasks",
        [
            "01: Env-Var Prefix Fallback",
            "02: Delimited ParamType",
            "03: Group Command Aliasing",
            "04: JSON Help Formatter",
            "05: Context Error Hook",
        ],
        fill_color=BG_TEAL_TINT,
    )
    set_notes(s6, "Show the CLI invocation and the 5-task validation summary.")

    # --- SLIDE 7 ---
    s7 = prs.slides.add_slide(blank)
    set_slide_bg(s7, BG_WHITE)
    add_header(s7, "System Architecture", "06 • Technical Design", 7)
    layers = [
        ("Input Layer", "Git Cloner • pallets/click @ base_commit • AST Scanner", BG_SUBTLE, NAVY),
        ("LLM Router", "Claude, OpenAI, Gemini, Ollama & Offline Mode", BG_TINT, BLUE),
        ("Harbor Builder", "instruction.md • Patch • fail_to_pass • Dockerfile", BG_TEAL_TINT, TEAL),
        ("Validation QA", "Harbor v0.25.x • pytest (nop/oracle) • Mutation QA", BG_SUBTLE, NAVY),
    ]
    for i, (ltitle, lbody, lfill, lacc) in enumerate(layers):
        add_card(s7, 0.6, 1.18 + i * 0.96, 8.8, 0.86, ltitle, lbody, fill_color=lfill, accent=lacc, body_pt=9.5)
    set_notes(s7, "Detail the four-layer modular architecture separating ingestion, LLM routing, Harbor synthesis, and validation.")

    # --- SLIDE 8 ---
    s8 = prs.slides.add_slide(blank)
    set_slide_bg(s8, BG_WHITE)
    add_header(s8, "Technologies Used", "07 • Tech Stack", 8)
    add_bullets_box(
        s8, 0.6, 1.22, 4.25, 3.7,
        "Core & Evaluation",
        [
            "Python 3.12+ & AST",
            "Harbor v0.25.x",
            "Docker-ready specs",
            "pallets/click + pytest",
        ],
        fill_color=BG_SUBTLE,
    )
    add_bullets_box(
        s8, 5.15, 1.22, 4.25, 3.7,
        "AI & Verification",
        [
            "Claude, OpenAI, Gemini, Ollama",
            "fail_to_pass & pass_to_pass",
            "Mutation fault injection",
            "python-pptx reporting",
        ],
        fill_color=BG_TINT,
    )
    set_notes(s8, "Summarize the Python, Harbor v0.25.x, multi-LLM, and verification stack.")

    # --- SLIDE 9 ---
    s9 = prs.slides.add_slide(blank)
    set_slide_bg(s9, BG_WHITE)
    add_header(s9, "Cost & Efficiency", "08 • Resource Model", 9)

    chart_data = CategoryChartData()
    chart_data.categories = ["Ollama", "Gemini", "OpenAI", "Claude"]
    chart_data.add_series("USD per 5 Tasks", (0.0, 0.04, 0.08, 0.25))
    chart_frame = s9.shapes.add_chart(
        XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.6), Inches(1.22), Inches(5.1), Inches(3.7), chart_data
    )
    chart = chart_frame.chart
    chart.has_legend = False
    chart.chart_title.text_frame.text = "Est. Cost per 5 Tasks (USD)"
    set_alt(chart_frame, "Cost comparison bar chart")

    add_card(
        s9, 5.95, 1.22, 3.45, 1.75,
        "Zero Infra Cost",
        "Runs locally; Ollama & offline mode cost $0.",
        fill_color=BG_TEAL_TINT, accent=TEAL,
    )
    add_card(
        s9, 5.95, 3.17, 3.45, 1.75,
        "Token Efficiency",
        "AST filtering minimizes LLM token spend.",
        fill_color=BG_SUBTLE, accent=BLUE,
    )
    set_notes(s9, "Present the low-cost execution profile, including $0 local Ollama mode and AST token filtering.")

    # --- SLIDE 10 ---
    s10 = prs.slides.add_slide(blank)
    set_slide_bg(s10, BG_WHITE)
    add_header(s10, "Deliverables", "09 • Hackathon Alignment", 10)
    add_bullets_box(
        s10, 0.6, 1.22, 8.8, 3.7,
        "Track 1 Submission Package",
        [
            "Runnable Source Code: Python CLI with multi-LLM adapters.",
            "5 Harbor Task Packages: pallets/click @ verified commit.",
            "Validation Evidence: nop (0.0), oracle (1.0) & mutation logs.",
            "Technical Docs & End-to-End Walkthrough Demo.",
        ],
        fill_color=BG_SUBTLE,
    )
    set_notes(s10, "Close with the complete list of deliverables aligned to Innodata AI Hackathon Track 1 criteria.")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(out_path))
    print(f"Saved Round 1 PPTX to {out_path}")


if __name__ == "__main__":
    build_deck(Path(r"d:\current project\AI\docs\Innodata_Round1_Submission.pptx"))
