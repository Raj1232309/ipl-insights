import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    Image as RLImage,
    ListFlowable,
    ListItem,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "output" / "pdf"
ASSET_DIR = OUTPUT_DIR / "assets"
DATA_PATH = BASE_DIR / "dashboard_data.json"
PDF_PATH = OUTPUT_DIR / "IPL_2015_2019_Project_Report_Shriyans_Raj.pdf"

NAVY = "#123047"
INK = "#1f2937"
MUTED = "#64748b"
GRID = "#dbe3ea"
BLUE = "#2563eb"
GREEN = "#059669"
AMBER = "#d97706"
RED = "#dc2626"
PURPLE = "#7c3aed"


def load_font(size, bold=False):
    candidates = [
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
        "C:/Windows/Fonts/calibrib.ttf" if bold else "C:/Windows/Fonts/calibri.ttf",
    ]
    for candidate in candidates:
        if Path(candidate).exists():
            return ImageFont.truetype(candidate, size)
    return ImageFont.load_default()


def text_width(draw, text, font):
    box = draw.textbbox((0, 0), str(text), font=font)
    return box[2] - box[0]


def centered_text(draw, center_x, y, text, font, fill=INK, min_x=0, max_x=None):
    text = str(text)
    width = text_width(draw, text, font)
    x = center_x - width / 2
    if max_x is not None:
        x = min(x, max_x - width)
    x = max(min_x, x)
    draw.text((x, y), text, fill=fill, font=font)


def right_text(draw, right_x, y, text, font, fill=INK):
    text = str(text)
    draw.text((right_x - text_width(draw, text, font), y), text, fill=fill, font=font)


def draw_title(draw, title, subtitle=None):
    title_font = load_font(30, bold=True)
    sub_font = load_font(16)
    draw.text((44, 28), title, fill=NAVY, font=title_font)
    if subtitle:
        draw.text((46, 68), subtitle, fill=MUTED, font=sub_font)


def save_bar_chart(path, title, labels, values, color=BLUE, horizontal=False, subtitle=None):
    width, height = 1200, 760
    img = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(img)
    draw_title(draw, title, subtitle)
    label_font = load_font(22)
    value_font = load_font(22, bold=True)
    axis_font = load_font(18)

    if horizontal:
        left, top, right, bottom = 300, 130, 1080, 650
        max_value = (max(values) if values else 1) * 1.12
        row_h = (bottom - top) / len(labels)
        for idx, (label, value) in enumerate(zip(labels, values)):
            y = top + idx * row_h + row_h * 0.18
            bar_w = (value / max_value) * (right - left)
            draw.text((44, y + 11), label, fill=INK, font=label_font)
            draw.rounded_rectangle(
                [left, y, left + bar_w, y + row_h * 0.58],
                radius=14,
                fill=color,
            )
            value_text = str(value)
            if left + bar_w + 16 + text_width(draw, value_text, value_font) <= right:
                draw.text((left + bar_w + 16, y + 9), value_text, fill=INK, font=value_font)
            else:
                right_text(draw, left + bar_w - 14, y + 9, value_text, value_font, fill="white")
    else:
        left, top, right, bottom = 90, 130, 1110, 610
        max_value = (max(values) if values else 1) * 1.18
        for tick in range(5):
            y = bottom - tick * (bottom - top) / 4
            draw.line((left, y, right, y), fill=GRID, width=2)
            tick_value = int(max_value * tick / 4)
            draw.text((30, y - 12), str(tick_value), fill=MUTED, font=axis_font)
        slot = (right - left) / len(labels)
        bar_w = slot * 0.58
        for idx, (label, value) in enumerate(zip(labels, values)):
            x = left + idx * slot + (slot - bar_w) / 2
            bar_h = (value / max_value) * (bottom - top)
            draw.rounded_rectangle(
                [x, bottom - bar_h, x + bar_w, bottom],
                radius=14,
                fill=color,
            )
            value_text = str(value)
            centered_text(
                draw,
                x + bar_w / 2,
                max(top + 4, bottom - bar_h - 32),
                value_text,
                value_font,
                min_x=left,
                max_x=right,
            )
            centered_text(draw, x + bar_w / 2, bottom + 18, str(label), label_font, min_x=left, max_x=right)
    img.save(path)


def save_grouped_bar_chart(path, title, labels, winners, losers, subtitle=None):
    width, height = 1200, 760
    img = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(img)
    draw_title(draw, title, subtitle)
    axis_font = load_font(18)
    label_font = load_font(22)
    value_font = load_font(20, bold=True)
    left, top, right, bottom = 90, 130, 1110, 610
    max_value = max(winners + losers) * 1.12
    for tick in range(5):
        y = bottom - tick * (bottom - top) / 4
        draw.line((left, y, right, y), fill=GRID, width=2)
        draw.text((30, y - 12), str(round(max_value * tick / 4)), fill=MUTED, font=axis_font)
    slot = (right - left) / len(labels)
    bar_w = slot * 0.22
    for idx, label in enumerate(labels):
        center = left + idx * slot + slot / 2
        for value, offset, color in [(winners[idx], -bar_w * 0.65, GREEN), (losers[idx], bar_w * 0.65, RED)]:
            h = (value / max_value) * (bottom - top)
            x = center + offset - bar_w / 2
            draw.rounded_rectangle([x, bottom - h, x + bar_w, bottom], radius=12, fill=color)
            centered_text(
                draw,
                x + bar_w / 2,
                max(top + 4, bottom - h - 28),
                f"{value:.1f}",
                value_font,
                min_x=left,
                max_x=right,
            )
        centered_text(draw, center, bottom + 18, label, label_font, min_x=left, max_x=right)
    draw.rounded_rectangle([770, 34, 800, 54], radius=5, fill=GREEN)
    draw.text((812, 28), "Winning teams", fill=INK, font=label_font)
    draw.rounded_rectangle([770, 66, 800, 86], radius=5, fill=RED)
    draw.text((812, 60), "Losing teams", fill=INK, font=label_font)
    img.save(path)


def save_line_chart(path, title, labels, values, color=PURPLE, subtitle=None):
    width, height = 1200, 760
    img = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(img)
    draw_title(draw, title, subtitle)
    axis_font = load_font(18)
    label_font = load_font(20)
    value_font = load_font(20, bold=True)
    left, top, right, bottom = 90, 130, 1110, 610
    min_v, max_v = min(values), max(values)
    pad = (max_v - min_v) * 0.12 or 1
    lo, hi = min_v - pad, max_v + pad
    for tick in range(5):
        y = bottom - tick * (bottom - top) / 4
        draw.line((left, y, right, y), fill=GRID, width=2)
        draw.text((24, y - 12), str(round(lo + (hi - lo) * tick / 4, 1)), fill=MUTED, font=axis_font)
    points = []
    for idx, value in enumerate(values):
        x = left + idx * (right - left) / (len(values) - 1)
        y = bottom - ((value - lo) / (hi - lo)) * (bottom - top)
        points.append((x, y))
    draw.line(points, fill=color, width=7, joint="curve")
    for (x, y), label, value in zip(points, labels, values):
        draw.ellipse([x - 10, y - 10, x + 10, y + 10], fill=color)
        centered_text(draw, x, bottom + 18, str(label), label_font, min_x=left, max_x=right)
        centered_text(draw, x, max(top + 4, y - 40), str(value), value_font, min_x=left, max_x=right)
    img.save(path)


def save_donut_chart(path, title, labels, values, subtitle=None):
    width, height = 1200, 760
    img = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(img)
    draw_title(draw, title, subtitle)
    colors_list = [BLUE, RED, AMBER, GREEN, PURPLE, "#0f766e", "#475569"]
    total = sum(values)
    bbox = [110, 150, 590, 630]
    start = -90
    for value, color in zip(values, colors_list):
        extent = value / total * 360
        draw.pieslice(bbox, start=start, end=start + extent, fill=color)
        start += extent
    draw.ellipse([240, 280, 460, 500], fill="white")
    draw.text((302, 348), "Wickets", fill=NAVY, font=load_font(28, bold=True))
    legend_font = load_font(24)
    y = 170
    for label, value, color in zip(labels, values, colors_list):
        draw.rounded_rectangle([690, y, 722, y + 24], radius=6, fill=color)
        draw.text((742, y - 4), f"{label}: {value}%", fill=INK, font=legend_font)
        y += 62
    img.save(path)


def build_chart_assets(data):
    ASSET_DIR.mkdir(parents=True, exist_ok=True)
    save_bar_chart(
        ASSET_DIR / "toss_chart.png",
        "Toss Outcome vs Match Result",
        ["Toss winner", "Toss loser"],
        [data["toss"]["win_rate_toss_winner"], data["toss"]["win_rate_toss_loser"]],
        color=BLUE,
        subtitle="Match win rate after toss outcome",
    )
    phases = ["Powerplay", "Middle", "Death"]
    save_grouped_bar_chart(
        ASSET_DIR / "phase_chart.png",
        "Phase-wise Run Comparison",
        phases,
        [data["phases"]["true"][p] for p in phases],
        [data["phases"]["false"][p] for p in phases],
        subtitle="Average runs by match-winning and losing batting teams",
    )
    save_bar_chart(
        ASSET_DIR / "batters_chart.png",
        "Top 5 Run Scorers",
        list(data["batters"].keys()),
        list(data["batters"].values()),
        color=GREEN,
        horizontal=True,
        subtitle="Across IPL seasons 2015-2019",
    )
    save_bar_chart(
        ASSET_DIR / "bowlers_chart.png",
        "Top 5 Wicket Takers",
        list(data["bowlers"].keys()),
        list(data["bowlers"].values()),
        color=RED,
        horizontal=True,
        subtitle="Bowler-credited dismissals only",
    )
    dismissal_items = list(data["dismissals"].items())[:6]
    save_donut_chart(
        ASSET_DIR / "dismissals_chart.png",
        "Dismissal Type Breakdown",
        [item[0] for item in dismissal_items],
        [item[1] for item in dismissal_items],
        subtitle="Percentage of all recorded wickets",
    )
    save_line_chart(
        ASSET_DIR / "season_chart.png",
        "Seasonal Run Trend",
        list(data["season_trend"].keys()),
        list(data["season_trend"].values()),
        color=PURPLE,
        subtitle="Total runs per season",
    )
    save_bar_chart(
        ASSET_DIR / "venues_chart.png",
        "Top Venues by Match Count",
        list(data["venues"].keys()),
        list(data["venues"].values()),
        color=AMBER,
        horizontal=True,
        subtitle="Most-used venues in the dataset",
    )
    save_line_chart(
        ASSET_DIR / "over_chart.png",
        "Scoring Acceleration by Over",
        list(data["over_scoring"].keys()),
        list(data["over_scoring"].values()),
        color=BLUE,
        subtitle="Average total runs per delivery by over",
    )


def make_styles():
    styles = getSampleStyleSheet()
    styles.add(
        ParagraphStyle(
            name="CoverTitle",
            parent=styles["Title"],
            fontSize=30,
            leading=36,
            textColor=colors.HexColor(NAVY),
            alignment=TA_CENTER,
            spaceAfter=18,
        )
    )
    styles.add(
        ParagraphStyle(
            name="SectionTitle",
            parent=styles["Heading1"],
            fontSize=18,
            leading=23,
            textColor=colors.HexColor(NAVY),
            spaceBefore=14,
            spaceAfter=8,
        )
    )
    styles.add(
        ParagraphStyle(
            name="SmallTitle",
            parent=styles["Heading2"],
            fontSize=13,
            leading=17,
            textColor=colors.HexColor(INK),
            spaceBefore=9,
            spaceAfter=4,
        )
    )
    styles.add(
        ParagraphStyle(
            name="Body",
            parent=styles["BodyText"],
            fontSize=10.2,
            leading=14.5,
            textColor=colors.HexColor(INK),
            spaceAfter=6,
        )
    )
    styles.add(
        ParagraphStyle(
            name="Muted",
            parent=styles["BodyText"],
            fontSize=9.2,
            leading=12.5,
            textColor=colors.HexColor(MUTED),
            alignment=TA_CENTER,
        )
    )
    return styles


def paragraph_list(items, styles):
    return ListFlowable(
        [ListItem(Paragraph(item, styles["Body"]), leftIndent=8) for item in items],
        bulletType="bullet",
        start="circle",
        leftIndent=16,
    )


def wrapped_table_rows(rows, styles):
    table_style = ParagraphStyle(
        name="TableCell",
        parent=styles["Body"],
        fontSize=9.2,
        leading=12,
        spaceAfter=0,
    )
    header_style = ParagraphStyle(
        name="TableHeaderCell",
        parent=table_style,
        fontName="Helvetica-Bold",
        textColor=colors.white,
    )
    wrapped = []
    for row_index, row in enumerate(rows):
        style = header_style if row_index == 0 else table_style
        wrapped.append([Paragraph(str(cell), style) for cell in row])
    return wrapped


def add_chart(story, image_name, caption, width=6.7):
    story.append(RLImage(str(ASSET_DIR / image_name), width=width * inch, height=width * inch * 0.633))
    story.append(Paragraph(caption, make_styles()["Muted"]))
    story.append(Spacer(1, 8))


def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.HexColor(MUTED))
    canvas.drawString(0.55 * inch, 0.35 * inch, "IPL 2015-2019 Analysis Project")
    canvas.drawRightString(7.7 * inch, 0.35 * inch, f"Page {doc.page}")
    canvas.restoreState()


def build_pdf(data):
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    styles = make_styles()
    doc = SimpleDocTemplate(
        str(PDF_PATH),
        pagesize=A4,
        rightMargin=0.55 * inch,
        leftMargin=0.55 * inch,
        topMargin=0.55 * inch,
        bottomMargin=0.6 * inch,
    )
    story = []

    story.append(Spacer(1, 48))
    story.append(Paragraph("IPL 2015-2019 Data Analysis Project Report", styles["CoverTitle"]))
    story.append(Paragraph("Made by <b>Shriyans Raj</b>", styles["Muted"]))
    story.append(Spacer(1, 22))
    story.append(
        Paragraph(
            "This report explains the project structure, data-cleaning pipeline, exploratory analysis, visualizations, and conclusions from IPL ball-by-ball data for seasons 2015 through 2019.",
            styles["Body"],
        )
    )
    story.append(
        Paragraph(
            "The goal of the project is to turn raw match delivery records into clear cricket insights. It checks whether the toss creates a meaningful advantage, compares batting output across match phases, ranks the most consistent batters and bowlers, and highlights hidden patterns that are difficult to see from scorecards alone.",
            styles["Body"],
        )
    )
    story.append(
        Paragraph(
            "The workflow follows a complete analytics path: load and validate the CSV, clean numeric fields, remove duplicate match-level records, aggregate phase and player metrics, test the expected outputs, and present the findings through charts and written conclusions. The same processed JSON powers both the web dashboard and this PDF, keeping the numbers consistent everywhere.",
            styles["Body"],
        )
    )
    story.append(Paragraph("Project Snapshot", styles["SmallTitle"]))
    metrics = [
        ["Dataset scope", "298 matches", "2015-2019 seasons"],
        ["Toss winner match win rate", "54.0%", "161 of 298 matches"],
        ["Most important phase", "Middle overs", "7.75-run winner-loser gap"],
        ["Top batter / bowler", "V Kohli / B Kumar", "2780 runs / 89 wickets"],
    ]
    table = Table(metrics, colWidths=[2.1 * inch, 1.9 * inch, 2.5 * inch])
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#f8fafc")),
                ("BOX", (0, 0), (-1, -1), 0.5, colors.HexColor(GRID)),
                ("INNERGRID", (0, 0), (-1, -1), 0.5, colors.HexColor(GRID)),
                ("FONTNAME", (0, 0), (-1, -1), "Helvetica"),
                ("FONTNAME", (1, 0), (1, -1), "Helvetica-Bold"),
                ("TEXTCOLOR", (1, 0), (1, -1), colors.HexColor(NAVY)),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("TOPPADDING", (0, 0), (-1, -1), 8),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
            ]
        )
    )
    story.append(table)
    story.append(Spacer(1, 12))
    story.append(
        Paragraph(
            "In short, the report shows that winning IPL matches is less about one lucky event and more about repeated execution: controlling the middle overs, converting bowling chances, and sustaining elite player performance across seasons.",
            styles["Body"],
        )
    )
    story.append(PageBreak())

    story.append(Paragraph("How The Project Is Structured", styles["SectionTitle"]))
    story.append(
        Paragraph(
            "The project is built as a simple data pipeline plus an interactive dashboard. The CSV is the raw source, Python/Pandas creates validated summary metrics, JSON stores the processed output, and the HTML dashboard renders the results with Chart.js.",
            styles["Body"],
        )
    )
    structure_rows = [
        ["File", "Purpose"],
        ["ipl_2015_to_2019 (1).csv", "Raw IPL ball-by-ball deliveries for seasons 2015-2019."],
        ["extract_data.py", "Loads, cleans, validates, aggregates, and writes dashboard_data.json."],
        ["dashboard_data.json", "Processed metrics consumed by the dashboard and this PDF."],
        ["index.html", "Interactive frontend that presents stats, charts, season filters, Q&A, and conclusions."],
        ["test_extract_data.py", "Regression test that verifies important computed numbers."],
        ["generate_pdf_report.py", "Creates graph screenshots and assembles this PDF report."],
    ]
    structure = Table(
        wrapped_table_rows(structure_rows, styles),
        colWidths=[2.25 * inch, 4.55 * inch],
        repeatRows=1,
    )
    structure.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(NAVY)),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor(GRID)),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("TOPPADDING", (0, 0), (-1, -1), 7),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
            ]
        )
    )
    story.append(structure)

    story.append(Paragraph("Data Workflow", styles["SectionTitle"]))
    story.append(
        paragraph_list(
            [
                "<b>Clean and process datasets:</b> required columns are checked, numeric fields are coerced, duplicate match rows are removed using match_id, and overs are binned into Powerplay, Middle, and Death phases.",
                "<b>Perform exploratory data analysis:</b> the script examines toss outcomes, phase scoring, batters, bowlers, dismissals, season trends, venues, team wins, and over-by-over scoring.",
                "<b>Build charts and visualizations:</b> the dashboard and PDF graph toss impact, phase comparison, top players, dismissal types, season trend, venue distribution, and scoring acceleration.",
                "<b>Draw conclusions backed by data:</b> every claim in the report is tied to computed values in dashboard_data.json and protected by the unit test.",
                "<b>Present findings clearly:</b> the HTML dashboard gives interactive exploration, while this PDF provides a shareable explanation and summary.",
            ],
            styles,
        )
    )
    story.append(PageBreak())

    story.append(Paragraph("Graph Screenshots", styles["SectionTitle"]))
    add_chart(story, "toss_chart.png", "Toss winners won 54.0% of matches, compared with 46.0% for teams that lost the toss.")
    add_chart(story, "phase_chart.png", "The Middle Overs show the largest difference between winning and losing teams.")
    story.append(PageBreak())
    add_chart(story, "batters_chart.png", "V Kohli leads all batters across the five seasons with 2780 runs.")
    add_chart(story, "bowlers_chart.png", "B Kumar leads all bowlers with 89 bowler-credited wickets.")
    story.append(PageBreak())
    add_chart(story, "dismissals_chart.png", "Caught dismissals dominate the wicket profile.")
    add_chart(story, "season_chart.png", "2018 is the highest-scoring season in the dataset with 19901 runs.")
    story.append(PageBreak())
    add_chart(story, "venues_chart.png", "Eden Gardens and Wankhede Stadium hosted the most matches in this slice of IPL data.")
    add_chart(story, "over_chart.png", "Scoring accelerates strongly toward the final overs, peaking in over 19.")

    story.append(PageBreak())
    story.append(Paragraph("Answers To The Key Questions", styles["SectionTitle"]))
    story.append(Paragraph("1. Do teams that win the toss actually win more matches?", styles["SmallTitle"]))
    story.append(
        Paragraph(
            "Yes, but the edge is modest. Toss winners won 161 of 298 matches, or 54.0%. Teams that lost the toss still won 137 matches, or 46.0%, so the toss helps but does not decide the match by itself.",
            styles["Body"],
        )
    )
    story.append(Paragraph("2. Which phase impacts victory the most?", styles["SmallTitle"]))
    story.append(
        Paragraph(
            "The Middle Overs have the biggest winner-loser gap. Winning teams averaged 73.70 middle-over runs while losing teams averaged 65.95, a gap of 7.75 runs. Powerplay has a 6.52-run gap and Death Overs have a 2.42-run gap.",
            styles["Body"],
        )
    )
    story.append(Paragraph("3. Who are the top batters and bowlers across seasons?", styles["SmallTitle"]))
    story.append(
        Paragraph(
            "The top batters are V Kohli (2780), DA Warner (2743), S Dhawan (2351), AB de Villiers (2338), and AM Rahane (2165). The top bowlers are B Kumar (89), YS Chahal (88), JJ Bumrah (75), MJ McClenaghan (71), and Imran Tahir (70).",
            styles["Body"],
        )
    )
    story.append(Paragraph("4. What hidden patterns or surprises appear?", styles["SmallTitle"]))
    story.append(
        paragraph_list(
            [
                "The toss advantage is real but narrow; losing the toss still leaves a 46.0% match win rate.",
                "Middle-over control matters more than only hitting at the death, because the winner-loser gap is largest from overs 6-14.",
                "The top races are extremely tight: Kohli leads Warner by only 37 runs, and B Kumar leads Chahal by one wicket.",
                "Caught dismissals account for 62.7% of wickets, showing how much IPL bowling success depends on fielding conversion.",
                "Run rate climbs over the innings and peaks in over 19, confirming the late-innings acceleration pattern.",
                "Mumbai Indians lead team wins with 44, matching their strong tournament record across this five-year window.",
            ],
            styles,
        )
    )

    story.append(Paragraph("Final Conclusion", styles["SectionTitle"]))
    story.append(
        Paragraph(
            "The analysis shows that IPL outcomes are shaped by sustained execution more than single moments. Toss wins provide a small tactical advantage, but middle-over batting separates winners most clearly. Across seasons, the best performers are defined by consistency: Kohli and Warner are almost inseparable with the bat, while B Kumar and Chahal are separated by only one wicket. The project structure supports these conclusions through a clear pipeline: clean raw data, compute validated metrics, visualize the patterns, and present the findings in both dashboard and PDF formats.",
            styles["Body"],
        )
    )

    doc.build(story, onFirstPage=footer, onLaterPages=footer)


def main():
    with DATA_PATH.open("r", encoding="utf-8") as file:
        data = json.load(file)
    build_chart_assets(data)
    build_pdf(data)
    print(PDF_PATH)


if __name__ == "__main__":
    main()
