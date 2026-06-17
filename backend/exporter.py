"""Export parsed ledger data to Excel."""
from io import BytesIO
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter


HEADER_FILL = PatternFill(start_color="1E3A5F", end_color="1E3A5F", fill_type="solid")
HEADER_FONT = Font(bold=True, color="FFFFFF", size=10)
ABSENT_FILL = PatternFill(start_color="FEF3C7", end_color="FEF3C7", fill_type="solid")
FAIL_FILL = PatternFill(start_color="FEE2E2", end_color="FEE2E2", fill_type="solid")
THIN_BORDER = Border(
    left=Side(style="thin"),
    right=Side(style="thin"),
    top=Side(style="thin"),
    bottom=Side(style="thin"),
)


def _style_header_row(ws, row: int, col_count: int):
    for c in range(1, col_count + 1):
        cell = ws.cell(row=row, column=c)
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = THIN_BORDER


def build_excel_workbook(data: dict) -> BytesIO:
    wb = Workbook()
    meta = data.get("meta", {})
    students = data.get("students", [])
    semesters = data.get("semesters", [])
    subject_names = data.get("subjectNames", {})
    analysis = data.get("analysis", {})
    metric_label = data.get("placementMetricLabel", "CGPA")

    # --- Summary sheet ---
    ws_sum = wb.active
    ws_sum.title = "Summary"
    ws_sum["A1"] = "Academic Ledger Export"
    ws_sum["A1"].font = Font(bold=True, size=14)
    rows = [
        ("University", meta.get("university", "")),
        ("Program", meta.get("program", "")),
        ("College", meta.get("college", "")),
        ("Exam Period", meta.get("examPeriod", "")),
        ("Report Date", meta.get("reportDate", "")),
        ("Total Students", data.get("totalStudents", len(students))),
        ("Placement Metric", metric_label),
    ]
    legend = meta.get("legend", {})
    if legend.get("gradeScale"):
        rows.append(("Grade Scale", legend["gradeScale"][:200]))
    if legend.get("symbols"):
        sym = ", ".join(f"{k}=yes" for k in legend["symbols"])
        rows.append(("Legend Symbols", sym))

    for i, (k, v) in enumerate(rows, 3):
        ws_sum.cell(row=i, column=1, value=k).font = Font(bold=True)
        ws_sum.cell(row=i, column=2, value=str(v))

    r = len(rows) + 5
    ws_sum.cell(row=r, column=1, value="Semester Statistics").font = Font(bold=True, size=12)
    r += 1
    headers = ["Semester", "Total", "Passed", "Failed", "Absent", "Pass %", "Avg SGPA", "Placement Eligible"]
    for c, h in enumerate(headers, 1):
        ws_sum.cell(row=r, column=c, value=h)
    _style_header_row(ws_sum, r, len(headers))
    r += 1
    for sem in semesters:
        st = analysis.get(sem, analysis.get(str(sem), {})).get("stats", {})
        ws_sum.cell(row=r, column=1, value=f"Sem {sem}")
        ws_sum.cell(row=r, column=2, value=st.get("total", 0))
        ws_sum.cell(row=r, column=3, value=st.get("passed", 0))
        ws_sum.cell(row=r, column=4, value=st.get("failed", 0))
        ws_sum.cell(row=r, column=5, value=st.get("absent", 0))
        ws_sum.cell(row=r, column=6, value=st.get("passRate", 0))
        ws_sum.cell(row=r, column=7, value=st.get("avgSgpa", 0))
        ws_sum.cell(row=r, column=8, value=st.get("placementEligible", 0))
        r += 1

    ws_sum.column_dimensions["A"].width = 22
    ws_sum.column_dimensions["B"].width = 50

    # --- One sheet per semester ---
    all_codes = set()
    for sem in semesters:
        for s in students:
            sem_data = s.get("semesters", {}).get(sem) or s.get("semesters", {}).get(str(sem))
            if sem_data:
                all_codes.update(sem_data.get("subjects", {}).keys())

    for sem in semesters:
        sem_codes = []
        for s in students:
            sem_data = s.get("semesters", {}).get(sem) or s.get("semesters", {}).get(str(sem))
            if sem_data:
                sem_codes.extend(sem_data.get("subjects", {}).keys())
        codes = sorted(set(sem_codes), key=lambda c: (len(c), c))

        ws = wb.create_sheet(title=f"Semester {sem}"[:31])
        base_headers = [
            "Seat", "PRN", "Name", "Mother", "SGPA", "Credits Earned", "Credits Total",
            "Credit Points", "ATKT Status", "Year Result", f"{metric_label}", "Absent Subjects", "Sem Status",
        ]
        sub_headers = []
        for code in codes:
            sub_headers.extend([
                f"{code} INT1", f"{code} EXT", f"{code} PR", f"{code} PJ", f"{code} INT2",
                f"{code} Total", f"{code} Grade", f"{code} GP", f"{code} CP"
            ])
        headers = base_headers + sub_headers

        for c, h in enumerate(headers, 1):
            ws.cell(row=1, column=c, value=h)
        _style_header_row(ws, 1, len(headers))

        row = 2
        sem_students = [
            s for s in students
            if sem in s.get("semesters", {}) or str(sem) in s.get("semesters", {})
        ]
        sem_students.sort(key=lambda x: x.get("placementMetric") or 0, reverse=True)

        for s in sem_students:
            sem_data = s["semesters"].get(sem) or s["semesters"].get(str(sem))
            if not sem_data:
                continue
            passed = (
                sem_data.get("earned") == sem_data.get("total")
                and sem_data.get("total", 0) > 0
                and not sem_data.get("hasAbsent")
            )
            status = "Pass" if passed else ("Absent" if sem_data.get("hasAbsent") else "Fail")
            absent_list = ", ".join(sem_data.get("absentSubjects", []))

            atkt_status = "Yes" if sem_data.get("atkt") else "No"
            year_res_dict = sem_data.get("yearResults", {})
            year_res = "-"
            if year_res_dict:
                year_res = ", ".join(f"{k}: {v}" for k, v in year_res_dict.items())

            values = [
                s.get("seat"),
                s.get("prn"),
                s.get("name"),
                s.get("mother"),
                sem_data.get("sgpa"),
                sem_data.get("earned"),
                sem_data.get("total"),
                sem_data.get("creditPts"),
                atkt_status,
                year_res,
                s.get("placementMetric"),
                absent_list or "-",
                status,
            ]
            for code in codes:
                sub = sem_data.get("subjects", {}).get(code, {})
                values.extend([
                    sub.get("int1", ""),
                    sub.get("ext", ""),
                    sub.get("pr", ""),
                    sub.get("pj", ""),
                    sub.get("int2", ""),
                    sub.get("tot", ""),
                    sub.get("grd", ""),
                    sub.get("gp", ""),
                    sub.get("cp", "")
                ])

            for c, val in enumerate(values, 1):
                cell = ws.cell(row=row, column=c, value=val)
                cell.border = THIN_BORDER
                if c > len(base_headers):
                    sub_col_idx = c - len(base_headers) - 1
                    sub_idx = sub_col_idx // 9
                    if sub_idx < len(codes):
                        code = codes[sub_idx]
                        sub = sem_data.get("subjects", {}).get(code, {})
                        if sub.get("absent"):
                            cell.fill = ABSENT_FILL
                        elif sub.get("fail"):
                            cell.fill = FAIL_FILL
                elif c == len(base_headers) and status == "Absent":
                    cell.fill = ABSENT_FILL
                elif c == len(base_headers) and status == "Fail":
                    cell.fill = FAIL_FILL

            row += 1

        for c in range(1, len(headers) + 1):
            ws.column_dimensions[get_column_letter(c)].width = 12
        ws.column_dimensions["C"].width = 28
        ws.column_dimensions["J"].width = 30

    # --- All students overview ---
    ws_all = wb.create_sheet(title="All Students")
    headers = ["Seat", "PRN", "Name", "Semesters", metric_label, "Type", "Any Absent"]
    for c, h in enumerate(headers, 1):
        ws_all.cell(row=1, column=c, value=h)
    _style_header_row(ws_all, 1, len(headers))
    for i, s in enumerate(sorted(students, key=lambda x: x.get("placementMetric") or 0, reverse=True), 2):
        sems = sorted(s.get("semesters", {}).keys())
        any_absent = any(s["semesters"][k].get("hasAbsent") for k in sems)
        ws_all.cell(row=i, column=1, value=s.get("seat"))
        ws_all.cell(row=i, column=2, value=s.get("prn"))
        ws_all.cell(row=i, column=3, value=s.get("name"))
        ws_all.cell(row=i, column=4, value=", ".join(str(x) for x in sems))
        ws_all.cell(row=i, column=5, value=s.get("placementMetric"))
        ws_all.cell(row=i, column=6, value=s.get("placementMetricType"))
        ws_all.cell(row=i, column=7, value="Yes" if any_absent else "No")
        if any_absent:
            ws_all.cell(row=i, column=7).fill = ABSENT_FILL

    buf = BytesIO()
    wb.save(buf)
    buf.seek(0)
    return buf
