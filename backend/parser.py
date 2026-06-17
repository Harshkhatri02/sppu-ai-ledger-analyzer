import re
import pdfplumber
from io import BytesIO

SUBJECT_NAMES = {
    "191": "Human Rights I", "192": "Intro Cyber Security I", "193": "Information Security I",
    "IT11": "Java Programming", "IT11L": "Practical (Sem 1)", "IT12": "Data Structures & Algorithms",
    "IT13": "OO Software Engineering", "IT14": "Operating System Concepts", "IT15": "Network Technologies",
    "ITC11": "Mini Project (Sem 1)", "OC11": "Open Course 1", "OC12": "Open Course 2", "SS11": "Soft Skills I",
    "291": "Human Rights II", "292": "Intro Cyber Security II", "293": "Information Security II",
    "IT21": "Python Programming", "IT21L": "Practical (Sem 2)", "IT22": "Software Project Mgmt",
    "IT23": "Advanced Internet Tech", "IT24": "Advanced DBMS", "ITC21": "Mini Project (Sem 2)",
    "MT21": "Optimization Techniques", "OC21": "Open Course 3", "OC22": "Open Course 4", "SS21": "Soft Skills II",
    "391": "Human Rights III", "392": "Intro Cyber Security III", "393": "Information Security III",
    "394": "Skill Development I", "395": "Intro to Constitution", "IT31": "Mobile App Development",
    "IT31L": "Practical (Sem 3)", "IT32": "Data Warehousing & Mining", "IT33": "Software Testing & QA",
    "IT34": "AI/ML/DL", "IT35": "Cloud Computing", "ITC31": "Mini Project (Sem 3)",
    "OC31": "Open Course 5", "OC32": "Open Course 6", "SS31": "Soft Skills III",
}

GRADE_POINTS = {"O":10, "A":9, "B":8, "C":7, "D":6, "E":5, "P":4, "F":0}

def extract_text_from_pdf(file_bytes: bytes) -> str:
    text = ""
    with pdfplumber.open(BytesIO(file_bytes)) as pdf:
        for page in pdf.pages:
            t = page.extract_text()
            if t: text += t + "\n"
    return text

def parse_meta_info(text: str) -> dict:
    meta = {
        "university": "Savitribai Phule Pune University",
        "program": "", "college": "", "collegeCode": "",
        "examPeriod": "", "reportDate": "",
    }
    if m := re.search(r"(Master of Computer Applications.*?\))", text):
        meta["program"] = m.group(1).strip()
    if m := re.search(r"College\s*:\s*\[(\d+)\]\s*(.+?)(?:\n|$)", text):
        meta["collegeCode"], meta["college"] = m.group(1).strip(), m.group(2).strip()
    if m := re.search(r"College Ledger\(([^)]+)\)", text):
        meta["examPeriod"] = m.group(1).strip()
    if m := re.search(r"Pune-411\s*007\s+(\d{2}-\w{3}-\d{4})", text):
        meta["reportDate"] = m.group(1).strip()
    return meta

def parse_semesters(block: str) -> dict:
    semesters = {}
    sem_matches = list(re.finditer(r"SEMESTER:\s*(\d+)", block, re.IGNORECASE))
    for idx, sm in enumerate(sem_matches):
        sem_num = int(sm.group(1))
        start = sm.end()
        end = sem_matches[idx + 1].start() if idx + 1 < len(sem_matches) else len(block)
        
        sem_block = block[start:end]
        subjects = {}
        for line in sem_block.split("\n"):
            line = line.strip()
            if not line: continue
            code_match = re.match(r"^([A-Z]{2,4}\d{2,3}[A-Z]{0,2}|\d{2,3})\s+", line)
            if not code_match: continue
            
            code = code_match.group(1)
            if code not in SUBJECT_NAMES:
                SUBJECT_NAMES[code] = f"Course {code}"
            
            rest = line[code_match.end():]
            is_fail = "FFF" in line
            is_nc = "!" in line
            is_absent = "AAA" in line
            tot, grd = None, None
            
            tot_match = re.search(r'(\d{2,3})\s+(?:FFF\s+)?(\d+)\s+(\d+)\s+([OABCDEPF])\s+(\d+)\s+(\d+)', rest)
            if not tot_match:
                tot_match_nc = re.search(r'(\d{2,3})\s+([OABCDEPF])\s+\!', rest)
                if tot_match_nc:
                    tot, grd, is_nc = int(tot_match_nc.group(1)), tot_match_nc.group(2), True
                elif simple := re.search(r'(\d{2,3})\s+FFF', rest):
                    tot, grd, is_fail = int(simple.group(1)), "F", True
            else:
                tot, grd = int(tot_match.group(1)), tot_match.group(4)
                
            if tot is not None and grd is not None:
                subjects[code] = {"tot": tot, "grd": grd, "fail": grd=="F" or is_fail, "nonCountable": is_nc, "absent": is_absent}
                
        sgpa_m = re.search(r"(?:Semester\s+SGPA|SGPA)\s*:\s*([\d.]+|-----)", sem_block, re.IGNORECASE)
        sgpa_val = sgpa_m.group(1) if sgpa_m else None
        
        earned_m = re.search(r"Credits\s+Earned/Total\s*:\s*(\d+)/(\d+)", sem_block, re.IGNORECASE)
        pts_m = re.search(r"Total\s+Credit\s+Points:\s*(\d+)", sem_block, re.IGNORECASE)
        
        semesters[sem_num] = {
            "sgpa": float(sgpa_val) if sgpa_val and sgpa_val != "-----" else None,
            "earned": int(earned_m.group(1)) if earned_m else 0,
            "total": int(earned_m.group(2)) if earned_m else 0,
            "creditPts": int(pts_m.group(1)) if pts_m else 0,
            "subjects": subjects
        }
    return semesters

def parse_students(text: str) -> list:
    students = []
    # Support multiple PRN header formats: handles different PDF layouts
    headers = list(re.finditer(r"PRN:\s*(\d+)\s+SEAT\s*NO\.?:\s*(\d+)\s+NAME:\s*(.+?)(?:\s+Mother'?s?\s+Name\s*:-?\s*(.+?))?(?:\n|$)", text, re.IGNORECASE))
    for idx, match in enumerate(headers):
        start, end = match.end(), headers[idx + 1].start() if idx + 1 < len(headers) else len(text)
        students.append({
            "prn": match.group(1).strip(),
            "seat": match.group(2).strip(),
            "name": match.group(3).strip(),
            "mother": match.group(4).strip() if match.group(4) else "",
            "semesters": parse_semesters(text[start:end]),
        })
    return students

def process_pdf(file_bytes: bytes) -> dict:
    text = extract_text_from_pdf(file_bytes)
    if not text.strip(): raise ValueError("Could not extract text. File might be image-based.")
    students = parse_students(text)
    if not students: raise ValueError("No student records found.")
    all_sems = {s for st in students for s in st["semesters"]}
    return {
        "meta": parse_meta_info(text),
        "students": students,
        "semesters": sorted(all_sems),
        "totalStudents": len(students),
        "subjectNames": SUBJECT_NAMES,
        "gradePoints": GRADE_POINTS,
    }
