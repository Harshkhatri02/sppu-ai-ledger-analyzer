from fastapi import FastAPI, UploadFile, File, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from parser import process_pdf
from analyzer import compute_full_analysis
import json
import os

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

CACHE_DIR = "data_cache"
os.makedirs(CACHE_DIR, exist_ok=True)
LATEST_FILE = os.path.join(CACHE_DIR, "latest.json")

def load_cache():
    if os.path.exists(LATEST_FILE):
        with open(LATEST_FILE, "r") as f:
            return json.load(f)
    return None

def save_cache(data: dict):
    with open(LATEST_FILE, "w") as f:
        json.dump(data, f)

@app.get("/api/health")
async def health_check():
    return {"status": "ok", "hasData": os.path.exists(LATEST_FILE)}

@app.post("/api/upload")
async def upload_pdf(file: UploadFile = File(...)):
    try:
        content = await file.read()
        parsed_data = process_pdf(content)
        analysis_data = compute_full_analysis(parsed_data)
        
        final_data = {
            "meta": parsed_data["meta"],
            "students": parsed_data["students"],
            "semesters": parsed_data["semesters"],
            "subjectNames": parsed_data["subjectNames"],
            "analysis": analysis_data
        }
        
        save_cache(final_data)
        return {"status": "success", "message": "Parsed successfully"}
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.get("/api/data")
async def get_data():
    data = load_cache()
    if not data:
        return {"status": "error", "message": "No data available"}
    return data

@app.get("/api/export-excel")
async def export_excel():
    """Export all student data in flattened format for Excel"""
    data = load_cache()
    if not data:
        return {"status": "error", "message": "No data available"}
    
    students = data.get("students", [])
    subject_names = data.get("subjectNames", {})
    semesters = data.get("semesters", [])
    
    # Flatten data: one row per student per semester
    export_data = []
    
    for student in students:
        prn = student.get("prn", "")
        seat = student.get("seat", "")
        name = student.get("name", "")
        mother = student.get("mother", "")
        
        for semester in semesters:
            # Handle both string and integer keys
            sem_data = student.get("semesters", {}).get(semester) or student.get("semesters", {}).get(str(semester))
            if not sem_data:
                continue
            
            earned = sem_data.get("earned", 0)
            total = sem_data.get("total", 0)
            sgpa = sem_data.get("sgpa", 0)
            credit_pts = sem_data.get("creditPts", 0)
            subjects = sem_data.get("subjects", {})
            
            # Build row with subject data
            row = {
                "PRN": prn,
                "Seat No": seat,
                "Student Name": name,
                "Mother Name": mother,
                "Semester": semester,
                "SGPA": sgpa,
                "Credits Earned": earned,
                "Total Credits": total,
                "Status": "Pass" if earned == total and total > 0 else "Fail"
            }
            
            # Add subject columns
            for subj_code, subj_data in subjects.items():
                subj_name = subject_names.get(subj_code, subj_code)
                marks = subj_data.get("tot", "")
                grade = subj_data.get("grd", "")
                is_fail = subj_data.get("fail", False)
                is_absent = subj_data.get("absent", False)
                
                # Status for subject
                if is_absent:
                    status = "Absent"
                elif is_fail:
                    status = "Fail"
                else:
                    status = "Pass"
                
                # Create clean column names
                row[f"{subj_code}_Marks"] = marks
                row[f"{subj_code}_Grade"] = grade
                row[f"{subj_code}_Status"] = status
            
            export_data.append(row)
    
    return {
        "status": "success",
        "data": export_data,
        "columns": extract_columns(export_data),
        "totalRows": len(export_data)
    }

def extract_columns(data):
    """Extract column names from flattened data"""
    if not data:
        return []
    # Use first row to determine columns, preserving order
    return list(data[0].keys())
