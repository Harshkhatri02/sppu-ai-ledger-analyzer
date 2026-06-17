"""
Generate Project Synopsis and SRS DOCX files for Academic Ledger Dashboard.
Run: python docs/generate_project_documents.py

Place college logo at: docs/assets/college_logo.jpeg (optional)
"""
import os
import shutil
import zipfile
from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

ROOT = Path(__file__).resolve().parent.parent
DOCS_DIR = ROOT / "docs"
DIAGRAMS_DIR = DOCS_DIR / "diagrams"
ASSETS_DIR = DOCS_DIR / "assets"
COLLEGE_LOGO = ASSETS_DIR / "college_logo.jpeg"

# --- Config (edit before submission) ---
PROJECT_TITLE = "Academic Ledger Dashboard"
PROJECT_SUBTITLE = "(MCA College Result Analytics & Dashboard System)"
STUDENT_NAME = "Harsh Ishwar Khatri"
ROLL_NO = "MC25031"
COURSE = "MCA (Sem-2)"
GUIDE = "Prof. Priya Mathurkar"
COLLEGE = "PRATIBHA INSTITUTE OF BUSINESS MANAGEMENT"
ADDRESS = "Chinchwad, Pune – 411019"
ACADEMIC_YEAR = "2025–26"


def set_cell_shading(cell, color_hex):
    shading = OxmlElement("w:shd")
    shading.set(qn("w:fill"), color_hex)
    cell._tc.get_or_add_tcPr().append(shading)


def add_heading(doc, text, level=1):
    h = doc.add_heading(text, level=level)
    for run in h.runs:
        run.font.color.rgb = RGBColor(0x1E, 0x3A, 0x5F)
    return h


def add_para(doc, text, bold=False, bullet=False):
    p = doc.add_paragraph(style="List Bullet" if bullet else None)
    run = p.add_run(text)
    run.bold = bold
    run.font.size = Pt(11)
    return p


def add_centered(doc, text, size=14, bold=True, space_after=6):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(text)
    run.bold = bold
    run.font.size = Pt(size)
    p.paragraph_format.space_after = Pt(space_after)
    return p


def add_image(doc, path, width=5.5, caption=None):
    if os.path.exists(path):
        doc.add_picture(str(path), width=Inches(width))
        doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
        if caption:
            cap = doc.add_paragraph(caption)
            cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
            cap.runs[0].font.size = Pt(9)
            cap.runs[0].italic = True
            cap.runs[0].font.color.rgb = RGBColor(0x55, 0x55, 0x55)


def _save_fig(fig, path, title=None):
    if title:
        fig.suptitle(title, fontsize=14, fontweight="bold", color="#1E3A5F", y=0.98)
    fig.subplots_adjust(top=0.90, bottom=0.08, left=0.06, right=0.94)
    fig.savefig(path, dpi=200, bbox_inches="tight", facecolor="white", pad_inches=0.35)
    plt.close(fig)


def add_title_page(doc, report_title):
    doc.add_paragraph()
    if COLLEGE_LOGO.exists():
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(6)
        p.add_run().add_picture(str(COLLEGE_LOGO), width=Inches(1.35))
    add_centered(doc, COLLEGE, size=13, bold=True, space_after=2)
    add_centered(doc, ADDRESS, size=11, bold=False, space_after=12)
    add_centered(doc, report_title, size=16, bold=True, space_after=4)
    add_centered(doc, "ON", size=12, bold=False, space_after=4)
    add_centered(doc, PROJECT_TITLE, size=14, bold=True, space_after=2)
    add_centered(doc, PROJECT_SUBTITLE, size=12, bold=False, space_after=10)
    add_centered(doc, "BY", size=12, bold=False, space_after=4)
    add_centered(doc, STUDENT_NAME, size=12, bold=True, space_after=2)
    add_centered(doc, ROLL_NO, size=12, bold=True, space_after=2)
    add_centered(doc, f"Course: {COURSE}", size=11, bold=False, space_after=2)
    add_centered(doc, f"Guide: {GUIDE}", size=11, bold=False, space_after=8)
    add_centered(doc, ACADEMIC_YEAR, size=11, bold=False, space_after=6)


def _draw_actor(ax, x, y, label):
    ax.plot([x, x], [y + 0.55, y + 1.35], color="#1E293B", lw=2.5, solid_capstyle="round")
    ax.plot([x], [y + 1.55], "o", markersize=22, color="#1E293B", zorder=3)
    ax.plot([x - 0.45, x + 0.45], [y + 1.0, y + 1.0], color="#1E293B", lw=2.5)
    ax.plot([x, x - 0.4], [y + 1.0, y + 0.55], color="#1E293B", lw=2.5)
    ax.plot([x, x + 0.4], [y + 1.0, y + 0.55], color="#1E293B", lw=2.5)
    ax.text(x, y - 0.15, label, ha="center", va="top", fontsize=9, fontweight="bold", color="#1E293B")


def _draw_use_case(ax, cx, cy, label, w=2.0, h=0.55):
    ax.add_patch(mpatches.Ellipse((cx, cy), w, h, facecolor="#EEF2FF", edgecolor="#4338CA", linewidth=1.8))
    ax.text(cx, cy, label, ha="center", va="center", fontsize=8, fontweight="bold", color="#1E293B")


def _assoc_arrow(ax, x1, y1, x2, y2):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="-|>", lw=1.8, color="#334155", shrinkA=8, shrinkB=8))


def create_architecture_diagram():
    fig, ax = plt.subplots(figsize=(11, 5.5))
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 5.5)
    ax.axis("off")
    boxes = [
        (0.6, 2.2, 2.9, 1.5, "#E0E7FF", "Presentation Layer\n(React + Vite)\nDashboard UI"),
        (4.0, 2.2, 2.9, 1.5, "#DBEAFE", "Application Layer\n(FastAPI REST API)\nParser & Analyzer"),
        (7.4, 2.2, 2.9, 1.5, "#D1FAE5", "Data Layer\n(JSON Cache)\nParsed Ledger Data"),
    ]
    for x, y, w, h, color, label in boxes:
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.06", facecolor=color, edgecolor="#1E3A5F", linewidth=2))
        ax.text(x + w / 2, y + h / 2, label, ha="center", va="center", fontsize=10, fontweight="bold")
    for x1, x2 in [(3.5, 4.0), (6.9, 7.4)]:
        ax.annotate("", xy=(x2, 2.95), xytext=(x1, 2.95), arrowprops=dict(arrowstyle="->", lw=2.5, color="#1E3A5F"))
    path = DIAGRAMS_DIR / "architecture.png"
    _save_fig(fig, path, "Three-Tier System Architecture")
    return path


def create_use_case_diagram():
    fig, ax = plt.subplots(figsize=(12, 8))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 8)
    ax.axis("off")
    ax.add_patch(FancyBboxPatch((3.2, 1.0), 5.6, 5.8, boxstyle="square,pad=0.02",
                                facecolor="#FAFAFA", edgecolor="#1E3A5F", linewidth=2, linestyle="--"))
    ax.text(6.0, 6.55, "Academic Ledger Dashboard System", ha="center", fontsize=11, fontweight="bold", color="#1E3A5F")
    use_cases = [
        (4.2, 5.5, "Upload\nLedger PDF"), (7.8, 5.5, "View Semester\nAnalytics"),
        (4.2, 4.2, "Filter Students\n(Pass/Fail/Top)"), (7.8, 4.2, "View Subject\nAnalysis"),
        (4.2, 2.9, "View Grade\nDistribution"), (7.8, 2.9, "View Student\nResult Table"),
    ]
    for x, y, label in use_cases:
        _draw_use_case(ax, x, y, label, w=2.1, h=0.75)
    _draw_actor(ax, 1.2, 3.8, "College Admin\n/ Faculty")
    _draw_actor(ax, 10.8, 3.8, "Academic\nCoordinator")
    for ux, uy, _ in use_cases:
        _assoc_arrow(ax, 1.85, 4.5, ux - 1.05, uy)
    for ux, uy in [(7.8, 5.5), (7.8, 4.2), (7.8, 2.9)]:
        _assoc_arrow(ax, 10.15, 4.5, ux + 1.05, uy)
    path = DIAGRAMS_DIR / "use_case.png"
    _save_fig(fig, path, "Use Case Diagram")
    return path


def _draw_dfd_entity(ax, x, y, w, h, label):
    outer = FancyBboxPatch((x, y), w, h, boxstyle="square,pad=0.02", facecolor="#FEF9C3", edgecolor="#92400E", linewidth=2.5)
    inner = FancyBboxPatch((x + 0.08, y + 0.08), w - 0.16, h - 0.16, boxstyle="square,pad=0.02", facecolor="#FEF9C3", edgecolor="#92400E", linewidth=1)
    ax.add_patch(outer)
    ax.add_patch(inner)
    ax.text(x + w / 2, y + h / 2, label, ha="center", va="center", fontsize=10, fontweight="bold")


def _draw_dfd_process(ax, x, y, r, label):
    ax.add_patch(plt.Circle((x, y), r, facecolor="#DBEAFE", edgecolor="#1D4ED8", linewidth=2.5))
    ax.text(x, y, label, ha="center", va="center", fontsize=9, fontweight="bold")


def _draw_dfd_store(ax, x, y, w, h, label):
    ax.plot([x, x + w], [y, y], color="#1D4ED8", lw=2.5)
    ax.plot([x, x + w], [y + h, y + h], color="#1D4ED8", lw=2.5)
    ax.plot([x, x], [y, y + h], color="#1D4ED8", lw=2.5)
    ax.plot([x + 0.12, x + 0.12], [y, y + h], color="#1D4ED8", lw=2.5)
    ax.add_patch(FancyBboxPatch((x + 0.12, y), w - 0.12, h, boxstyle="square,pad=0", facecolor="#EFF6FF", edgecolor="none"))
    ax.text(x + w / 2 + 0.06, y + h / 2, label, ha="center", va="center", fontsize=9, fontweight="bold")


def create_dfd_diagram():
    fig, ax = plt.subplots(figsize=(12, 7.5))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 7.5)
    ax.axis("off")
    _draw_dfd_entity(ax, 0.4, 3.0, 1.8, 1.2, "College\nAdmin")
    _draw_dfd_entity(ax, 9.8, 3.0, 1.8, 1.2, "Dashboard\nUI")
    _draw_dfd_process(ax, 4.0, 5.0, 0.85, "1.0\nPDF\nParser")
    _draw_dfd_process(ax, 4.0, 2.5, 0.85, "2.0\nAnalytics\nEngine")
    _draw_dfd_process(ax, 7.2, 3.75, 0.75, "3.0\nFormat\nData")
    _draw_dfd_store(ax, 7.0, 1.2, 2.0, 1.0, "D1: Ledger\nCache (JSON)")
    flows = [
        ((2.2, 3.6), (3.15, 5.0), "Ledger PDF"),
        ((4.85, 5.0), (6.45, 4.0), "Parsed Records"),
        ((4.85, 2.5), (6.45, 3.5), "Student Data"),
        ((7.95, 3.75), (7.95, 2.2), "Read / Write"),
        ((8.0, 3.75), (9.8, 3.6), "JSON Response"),
        ((9.8, 3.0), (4.85, 2.5), "Analytics Request"),
    ]
    for (x1, y1), (x2, y2), label in flows:
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle="->", lw=2, color="#334155"))
        ax.text((x1 + x2) / 2, (y1 + y2) / 2 + 0.2, label, fontsize=8, ha="center", color="#475569", fontweight="bold",
                bbox=dict(boxstyle="round,pad=0.25", facecolor="white", edgecolor="none", alpha=0.9))
    path = DIAGRAMS_DIR / "dfd.png"
    _save_fig(fig, path, "Level 0 Data Flow Diagram")
    return path


def _draw_er_entity(ax, x, y, w, name, attrs):
    h = 0.45 + len(attrs) * 0.32
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="square,pad=0.02", facecolor="#EEF2FF", edgecolor="#1D4ED8", linewidth=2))
    ax.add_patch(FancyBboxPatch((x, y + h - 0.4), w, 0.4, boxstyle="square,pad=0", facecolor="#1D4ED8", edgecolor="#1D4ED8"))
    ax.text(x + w / 2, y + h - 0.2, name, ha="center", va="center", fontsize=10, fontweight="bold", color="white")
    for i, a in enumerate(attrs):
        ax.text(x + w / 2, y + h - 0.65 - i * 0.32, a, ha="center", va="center", fontsize=8)
    return x + w / 2, y + h / 2


def create_er_diagram():
    fig, ax = plt.subplots(figsize=(12, 7))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 7)
    ax.axis("off")
    centers = {}
    centers["STUDENT"] = _draw_er_entity(ax, 0.5, 4.2, 2.4, "STUDENT", ["prn (PK)", "seat", "name", "mother"])
    centers["SEMESTER"] = _draw_er_entity(ax, 4.0, 4.2, 2.5, "SEMESTER", ["sem_num (PK)", "sgpa", "earned", "total"])
    centers["SUBJECT"] = _draw_er_entity(ax, 7.8, 4.2, 2.5, "SUBJECT", ["code (PK)", "tot", "grade", "fail"])
    centers["ANALYSIS"] = _draw_er_entity(ax, 4.2, 1.0, 2.5, "ANALYSIS", ["passRate", "avgSgpa", "insights"])
    centers["META"] = _draw_er_entity(ax, 0.5, 1.0, 2.4, "META", ["university", "college", "program"])
    for e1, e2, label in [
        ("STUDENT", "SEMESTER", "has (1:N)"), ("SEMESTER", "SUBJECT", "contains (1:N)"),
        ("SEMESTER", "ANALYSIS", "generates (1:1)"), ("META", "ANALYSIS", "describes"),
    ]:
        x1, y1 = centers[e1]
        x2, y2 = centers[e2]
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle="-|>", lw=1.8, color="#64748B"))
        ax.text((x1 + x2) / 2, (y1 + y2) / 2 + 0.15, label, fontsize=8, ha="center", color="#475569", fontweight="bold")
    path = DIAGRAMS_DIR / "er_diagram.png"
    _save_fig(fig, path, "Entity Relationship Diagram")
    return path


def create_flow_diagram():
    fig, ax = plt.subplots(figsize=(8, 11))
    ax.set_xlim(0, 8)
    ax.set_ylim(0, 10)
    ax.axis("off")
    ax.invert_yaxis()
    steps = [
        ("Start", "ellipse"), ("Upload College\nLedger PDF", "box"),
        ("Extract Text\n(pdfplumber)", "box"), ("Parse Students,\nSubjects & Grades", "box"),
        ("Compute Analytics\n(SGPA, Pass Rate)", "box"), ("Display Dashboard\n(Charts & Tables)", "box"),
        ("End", "ellipse"),
    ]
    cx, y, step_gap, ell_h, box_h = 4.0, 0.9, 1.25, 0.7, 0.75
    nodes = []
    for label, shape in steps:
        nodes.append((cx, y, shape, label))
        if shape == "ellipse":
            ax.add_patch(mpatches.Ellipse((cx, y), 2.3, ell_h, facecolor="#10B981", edgecolor="#1E3A5F", linewidth=2))
            tc = "white"
        else:
            ax.add_patch(FancyBboxPatch((cx - 1.75, y - box_h / 2), 3.5, box_h, boxstyle="round,pad=0.06",
                                        facecolor="#E0E7FF", edgecolor="#4338CA", linewidth=2))
            tc = "#1E293B"
        ax.text(cx, y, label, ha="center", va="center", fontsize=9, fontweight="bold", color=tc)
        y += step_gap
    for i in range(len(nodes) - 1):
        _, y1, s1, _ = nodes[i]
        _, y2, s2, _ = nodes[i + 1]
        bottom1 = y1 + (ell_h / 2 if s1 == "ellipse" else box_h / 2) + 0.08
        top2 = y2 - (ell_h / 2 if s2 == "ellipse" else box_h / 2) - 0.08
        ax.annotate("", xy=(cx, top2), xytext=(cx, bottom1), arrowprops=dict(arrowstyle="->", lw=2.5, color="#334155"))
    path = DIAGRAMS_DIR / "flowchart.png"
    _save_fig(fig, path, "PDF Processing Flowchart")
    return path


def add_index_table(doc):
    doc.add_page_break()
    add_centered(doc, "INDEX", size=14, bold=True, space_after=12)
    items = [
        ("1.", "Introduction to Project", ""), ("1.1", "Existing System & Drawbacks", ""),
        ("1.2", "Purpose (Need) of System", ""), ("2.", "Proposed System", ""),
        ("2.1", "Problem Statement", ""), ("2.2", "Objectives of Proposed System", ""),
        ("2.3", "Project Overview (Functionality of Modules)", ""), ("2.4", "Functional Requirements", ""),
        ("2.5", "Non-Functional Requirements", ""), ("2.6", "Scope of the System", ""),
        ("3.", "System Analysis & Design", ""), ("3.1", "Use Case Diagram", ""),
        ("3.2", "System Architecture", ""), ("3.3", "Data Flow Diagram", ""),
        ("3.4", "Entity Relationship Diagram", ""), ("3.5", "Process Flowchart", ""),
        ("4.", "Hardware & Software Requirements", ""), ("5.", "Future Scope of Project", ""),
        ("6.", "Conclusion", ""), ("7.", "References", ""),
    ]
    table = doc.add_table(rows=1, cols=3)
    table.style = "Table Grid"
    hdr = table.rows[0].cells
    for i, t in enumerate(["Sr. No.", "Topic", "Page No."]):
        hdr[i].text = t
        set_cell_shading(hdr[i], "1E3A5F")
        hdr[i].paragraphs[0].runs[0].font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        hdr[i].paragraphs[0].runs[0].bold = True
    for sr, topic, pg in items:
        row = table.add_row().cells
        row[0].text, row[1].text, row[2].text = sr, topic, pg


def build_synopsis(diagrams):
    doc = Document()
    doc.styles["Normal"].font.name = "Times New Roman"
    doc.styles["Normal"].font.size = Pt(12)
    add_title_page(doc, "SYNOPSIS REPORT")
    add_index_table(doc)

    add_heading(doc, "1. Introduction to Project", 1)
    add_para(doc, f"{PROJECT_TITLE} is a web-based academic analytics platform for SPPU-affiliated colleges. "
             "It accepts official College Ledger PDF files and converts them into an interactive dashboard "
             "with semester-wise statistics, student result tables, subject-wise pass rates, grade distributions, and insights.")
    add_para(doc, "Faculty traditionally analyze hundreds of student records manually from lengthy PDFs. "
             "Our system uses a dynamic PDF parsing engine that adapts to different ledger formats across colleges.")

    add_heading(doc, "1.1 Existing System & Its Drawbacks", 2)
    add_para(doc, "Existing System:", bold=True)
    add_para(doc, "Colleges receive semester result ledgers from the university in PDF format. Faculty manually scan PRN, marks, grades, SGPA, and pass/fail status.")
    add_para(doc, "Drawbacks:", bold=True)
    for d in ["Manual PDF reading is time-consuming for 100+ students.", "Different colleges use varying ledger layouts.",
              "Human errors while counting failures and pass percentages.", "No real-time visual charts for grade distribution.",
              "Difficulty filtering students (pass/fail/top SGPA).", "Repeated work every semester with no centralized analytics."]:
        add_para(doc, d, bullet=True)

    add_heading(doc, "1.2 Purpose (Need) of System", 2)
    add_para(doc, "There is a need for an automated, format-flexible result analytics tool that empowers college faculty to upload any SPPU-style college ledger PDF and instantly receive accurate semester analytics.")

    add_heading(doc, "2. Proposed System", 1)
    add_para(doc, f"The proposed {PROJECT_TITLE} is a full-stack web application with React frontend and Python FastAPI backend.")

    add_heading(doc, "2.1 Problem Statement", 2)
    add_para(doc, "To design and develop a web application that automatically processes university college ledger PDFs, extracts student academic data, and presents comprehensive semester analytics through an intuitive visual dashboard.")

    add_heading(doc, "2.2 Objectives of Proposed System", 2)
    for i, obj in enumerate([
        "Develop a dynamic PDF parser for multiple college ledger formats.",
        "Extract student details, subject marks, grades, and SGPA automatically.",
        "Compute pass rate, failure count, average SGPA, and top performers.",
        "Provide subject-wise analysis with pass rates and average marks.",
        "Visualize grade distribution using interactive charts.",
        "Enable filtering of students by pass, fail, and top SGPA.",
        "Generate smart textual insights for faculty.",
        "Deliver a responsive modern dashboard for desktop browsers.",
    ], 1):
        add_para(doc, f"{i}. {obj}")

    add_heading(doc, "2.3 Project Overview (Functionality of Modules)", 2)
    modules = [
        ("PDF Upload Module", "Upload college ledger PDF via drag-and-drop interface."),
        ("Dynamic Ledger Parser Module", "Extract text with pdfplumber; parse students, subjects, grades flexibly."),
        ("Analytics Engine Module", "Compute pass/fail stats, SGPA, subject pass rates, grade distribution, insights."),
        ("Dashboard Overview Module", "Summary cards, subject bar charts, analysis tables."),
        ("Student Table Module", "Sortable grade matrix with pass/fail/top filters."),
        ("Grade Insights Module", "Pie chart, top performers, smart insight bullets."),
        ("Data Cache Module", "Persist parsed results in JSON for instant reload."),
    ]
    for i, (name, desc) in enumerate(modules, 1):
        add_para(doc, f"{i}. {name}: {desc}")

    add_heading(doc, "2.4 Functional Requirements", 2)
    for r in ["Accept PDF uploads.", "Extract text from PDF ledgers.", "Parse student records across format variations.",
              "Display semester-wise tabs.", "Show subject pass rates and average marks.", "Filter students by performance.", "Cache parsed data."]:
        add_para(doc, r, bullet=True)

    add_heading(doc, "2.5 Non-Functional Requirements", 2)
    for r in ["Performance: Dashboard loads cached data within 2 seconds.", "Usability: Modern responsive UI.",
              "Reliability: Handles SPPU NEP 2020 and legacy formats.", "Maintainability: Modular parser, analyzer, API, frontend.",
              "Portability: Windows with Python 3.11+ and Node.js 18+."]:
        add_para(doc, r, bullet=True)

    add_heading(doc, "2.6 Scope of the System", 2)
    add_para(doc, "Scope includes SPPU college ledger PDF processing and web dashboard visualization. Excludes student login, mark sheet printing, and ERP integration.")

    add_heading(doc, "3. System Analysis & Design", 1)
    add_heading(doc, "3.1 Use Case Diagram", 2)
    add_image(doc, diagrams["use_case"], caption="Figure 3.1: Use Case Diagram")
    add_heading(doc, "3.2 System Architecture Diagram", 2)
    add_image(doc, diagrams["architecture"], caption="Figure 3.2: Three-Tier System Architecture")
    add_heading(doc, "3.3 Data Flow Diagram", 2)
    add_image(doc, diagrams["dfd"], caption="Figure 3.3: Level 0 Data Flow Diagram")
    add_heading(doc, "3.4 Entity Relationship Diagram", 2)
    add_image(doc, diagrams["er"], caption="Figure 3.4: Entity Relationship Diagram")
    add_heading(doc, "3.5 Process Flowchart", 2)
    add_image(doc, diagrams["flow"], caption="Figure 3.5: PDF Processing Flowchart")

    add_heading(doc, "4. Hardware & Software Requirements", 1)
    add_heading(doc, "4.1 Server Side", 2)
    t = doc.add_table(rows=5, cols=2)
    t.style = "Table Grid"
    for i, (k, v) in enumerate([("Component", "Specification"), ("Processor", "Intel Core i3+"), ("RAM", "4 GB min (8 GB recommended)"),
                                 ("Storage", "500 MB free"), ("Network", "Localhost / LAN")]):
        t.rows[i].cells[0].text, t.rows[i].cells[1].text = k, v
    add_para(doc, "Software: Windows/Linux, Python 3.11+, FastAPI, Uvicorn, pdfplumber, JSON cache.", bold=True)

    add_heading(doc, "4.2 Client Side", 2)
    add_para(doc, "Software: Node.js 18+, React 18, Vite, Tailwind CSS, Recharts, modern browser.", bold=True)

    add_heading(doc, "5. Future Scope of Project", 1)
    for f in ["Export reports to PDF/Excel.", "Multi-college comparison.", "User authentication (Admin/HOD/Faculty).",
              "Historical semester trends.", "OCR for scanned PDFs.", "Cloud deployment with database.", "Email alerts for at-risk students."]:
        add_para(doc, f, bullet=True)

    add_heading(doc, "6. Conclusion", 1)
    add_para(doc, f"{PROJECT_TITLE} automates SPPU college ledger analysis, saving faculty time and providing actionable academic insights.")

    add_heading(doc, "7. References", 1)
    for r in ["SPPU MCA Programme (NEP 2020, 2025 Pattern)", "FastAPI Documentation", "React Documentation",
              "pdfplumber Documentation", "IEEE Std 830-1998", "Recharts Documentation"]:
        add_para(doc, r, bullet=True)

    out = DOCS_DIR / "Academic_Ledger_Dashboard_Synopsis.docx"
    doc.save(out)
    return out


def build_srs(diagrams):
    doc = Document()
    doc.styles["Normal"].font.name = "Times New Roman"
    doc.styles["Normal"].font.size = Pt(11)
    add_title_page(doc, "Software Requirements Specification (SRS)")
    doc.add_page_break()

    add_heading(doc, "1. Introduction", 1)
    add_heading(doc, "1.1 Purpose", 2)
    add_para(doc, f"This SRS describes functional and non-functional requirements for {PROJECT_TITLE} (React + FastAPI).")
    add_heading(doc, "1.2 Document Conventions", 2)
    add_para(doc, "Follows IEEE 830-1998 template structure.")
    add_heading(doc, "1.3 Intended Audience", 2)
    add_para(doc, "Developers, project guides, QA testers, college administrators.")
    add_heading(doc, "1.4 Project Scope", 2)
    add_para(doc, "PDF upload, dynamic parsing, analytics, visualization. Excludes student portals and ERP integration.")
    add_heading(doc, "1.5 Definitions and Acronyms", 2)
    for d in ["SPPU: Savitribai Phule Pune University", "PRN: Permanent Registration Number", "SGPA: Semester Grade Point Average",
              "API: Application Programming Interface", "REST: Representational State Transfer", "NEP: National Education Policy 2020"]:
        add_para(doc, d, bullet=True)

    add_heading(doc, "2. Overall Description", 1)
    add_heading(doc, "2.1 Product Perspective", 2)
    add_para(doc, "Three-Tier Architecture: React frontend, FastAPI backend, JSON data cache.")
    add_image(doc, diagrams["architecture"], width=5.0, caption="Figure 2.1: System Architecture")
    add_heading(doc, "2.2 Product Functions", 2)
    for f in ["Upload and validate PDF files.", "Parse student records dynamically.", "Compute semester statistics.",
              "Display charts, tables, insights.", "Filter and sort students.", "Persist data in local cache."]:
        add_para(doc, f, bullet=True)

    add_heading(doc, "2.3 User Classes and Characteristics", 2)
    t = doc.add_table(rows=4, cols=3)
    t.style = "Table Grid"
    for i, h in enumerate(["User Class", "Characteristics", "Features Used"]):
        t.rows[0].cells[i].text = h
        set_cell_shading(t.rows[0].cells[i], "1E3A5F")
    for i, row in enumerate([
        ("College Admin", "Quick class performance overview", "Upload PDF, View analytics"),
        ("Faculty / HOD", "Subject difficulty analysis", "Charts, Student table, Filters"),
        ("Academic Coordinator", "Pass rate and SGPA trends", "Summary stats, Top performers"),
    ], 1):
        for j, v in enumerate(row):
            t.rows[i].cells[j].text = v

    add_heading(doc, "2.4 Operating Environment", 2)
    add_para(doc, "Server: Windows, Python 3.11+, Uvicorn. Client: Modern browser, Node.js 18+.", bullet=True)
    add_heading(doc, "2.5 Design Constraints", 2)
    add_para(doc, "PDF must contain selectable text. Backend and frontend run concurrently.", bullet=True)

    add_heading(doc, "3. External Interface Requirements", 1)
    add_heading(doc, "3.1 User Interfaces", 2)
    add_para(doc, "Upload screen, summary bar, semester tabs, overview charts, student table, grade insights.")
    add_heading(doc, "3.2 Software Interfaces", 2)
    t = doc.add_table(rows=5, cols=2)
    t.style = "Table Grid"
    for k, v in [("POST /api/upload", "Upload PDF"), ("GET /api/data", "Return cached data"), ("GET /api/health", "Health check"), ("pdfplumber", "PDF extraction")]:
        row = t.add_row().cells
        row[0].text, row[1].text = k, v

    add_heading(doc, "4. System Features", 1)
    for title, reqs in [
        ("4.1 PDF Upload & Processing", ["FR-1.1: Accept .pdf files.", "FR-1.2: Extract text via pdfplumber.", "FR-1.3: Error if no text found."]),
        ("4.2 Dynamic Ledger Parser", ["FR-2.1: Parse PRN/SEAT/NAME.", "FR-2.2: Parse subject codes and grades.", "FR-2.3: Extract SGPA and credits."]),
        ("4.3 Analytics Engine", ["FR-3.1: Compute pass/fail counts.", "FR-3.2: Calculate pass rate and avg SGPA.", "FR-3.3: Generate insights."]),
        ("4.4 Dashboard", ["FR-4.1: Summary cards.", "FR-4.2: Charts and tables.", "FR-4.3: Student filters."]),
    ]:
        add_heading(doc, title, 2)
        for r in reqs:
            add_para(doc, r)

    add_image(doc, diagrams["use_case"], width=4.8, caption="Figure 4.1: Use Case Diagram")
    add_image(doc, diagrams["dfd"], width=4.8, caption="Figure 4.2: Data Flow Diagram")

    add_heading(doc, "5. Non-Functional Requirements", 1)
    for title, items in [
        ("5.1 Performance", ["Cached load ≤ 2s.", "Parse ≤ 60s for 150 students."]),
        ("5.2 Security", ["PDF validation.", "In-memory processing only."]),
        ("5.3 Usability", ["Clear upload workflow.", "Responsive desktop layout."]),
    ]:
        add_heading(doc, title, 2)
        for item in items:
            add_para(doc, item, bullet=True)

    add_heading(doc, "6. System Requirements", 1)
    add_image(doc, diagrams["er"], width=5.0, caption="Figure 6.1: ER Diagram")

    add_heading(doc, "7. Future Enhancements", 1)
    for f in ["PDF/Excel export.", "Database persistence.", "JWT authentication.", "Batch PDF processing.", "OCR support.", "Mobile PWA."]:
        add_para(doc, f, bullet=True)

    out = DOCS_DIR / "Academic_Ledger_Dashboard_SRS.docx"
    doc.save(out)
    return out


def _try_extract_logo():
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    if COLLEGE_LOGO.exists():
        return
    for candidate in [
        ROOT / "MC25047 Lokesh Synopsis.docx",
        ROOT / "Smart Krishi MItra Synopsis.pdf",
    ]:
        if candidate.suffix == ".docx" and candidate.exists():
            try:
                z = zipfile.ZipFile(candidate)
                if "word/media/image1.jpeg" in z.namelist():
                    COLLEGE_LOGO.write_bytes(z.read("word/media/image1.jpeg"))
                    return
            except Exception:
                pass


def main():
    DIAGRAMS_DIR.mkdir(parents=True, exist_ok=True)
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    _try_extract_logo()
    print("Generating diagrams...")
    diagrams = {
        "architecture": create_architecture_diagram(),
        "use_case": create_use_case_diagram(),
        "dfd": create_dfd_diagram(),
        "er": create_er_diagram(),
        "flow": create_flow_diagram(),
    }
    print("Building Synopsis...")
    synopsis = build_synopsis(diagrams)
    print("Building SRS...")
    srs = build_srs(diagrams)
    print(f"\nCreated:\n  {synopsis}\n  {srs}")
    if not COLLEGE_LOGO.exists():
        print("\nTip: Add college logo at docs/assets/college_logo.jpeg and re-run for logo on title page.")


if __name__ == "__main__":
    main()
