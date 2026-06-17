def compute_full_analysis(parsed_data: dict) -> dict:
    analysis = {}
    students = parsed_data.get("students", [])
    semesters = parsed_data.get("semesters", [])
    subject_names = parsed_data.get("subjectNames", {})
    
    for sem in semesters:
        sem_str = str(sem)
        # 1. Stats
        sem_students = [s for s in students if sem_str in s["semesters"] or sem in s["semesters"]]
        total_students = len(sem_students)
        
        passed_count = sum(1 for s in sem_students if s["semesters"].get(sem, {}).get("earned") == s["semesters"].get(sem, {}).get("total") and s["semesters"].get(sem, {}).get("total", 0) > 0)
        failed_count = sum(1 for s in sem_students if s["semesters"].get(sem, {}).get("earned") != s["semesters"].get(sem, {}).get("total") and s["semesters"].get(sem, {}).get("total", 0) > 0)
        pass_pct = round((passed_count / total_students * 100) if total_students else 0, 1)
        
        sgpas = [s["semesters"].get(sem, {}).get("sgpa") for s in sem_students if s["semesters"].get(sem, {}).get("sgpa") is not None]
        avg_sgpa = round(sum(sgpas) / len(sgpas), 2) if sgpas else 0.0
        
        # 2. Top Performers
        valid_students = [s for s in sem_students if s["semesters"].get(sem, {}).get("sgpa") is not None]
        valid_students.sort(key=lambda x: x["semesters"][sem]["sgpa"], reverse=True)
        top = [{"name": s["name"], "sgpa": s["semesters"][sem]["sgpa"]} for s in valid_students[:5]]
        
        # 3. Grade Distribution
        grades = {"O":0, "A":0, "B":0, "C":0, "D":0, "P":0, "F":0}
        for s in sem_students:
            for sub, sd in s["semesters"].get(sem, {}).get("subjects", {}).items():
                g = sd.get("grd")
                if g in grades: grades[g] += 1
        gradeDist = [{"name": k, "value": v} for k,v in grades.items() if v > 0]
        
        # 4. Subjects
        sub_stats = {}
        for s in sem_students:
            for sub, sd in s["semesters"].get(sem, {}).get("subjects", {}).items():
                if sub not in sub_stats:
                    sub_stats[sub] = {"code": sub, "name": subject_names.get(sub, sub), "passed": 0, "failed": 0, "absent": 0, "total": 0, "totalMarks": 0, "marksCount": 0}
                sub_stats[sub]["total"] += 1
                is_absent = sd.get("absent", False)
                if is_absent:
                    sub_stats[sub]["absent"] += 1
                elif sd.get("fail"):
                    sub_stats[sub]["failed"] += 1
                else:
                    sub_stats[sub]["passed"] += 1
                if sd.get("tot") is not None:
                    sub_stats[sub]["totalMarks"] += sd["tot"]
                    sub_stats[sub]["marksCount"] += 1
                    
        sub_list = []
        for v in sub_stats.values():
            if v["total"] == 0: continue
            v["passRate"] = round((v["passed"] / v["total"]) * 100, 1)
            v["averageMarks"] = round(v["totalMarks"] / v["marksCount"], 1) if v["marksCount"] else 0
            sub_list.append(v)
            
        sub_list.sort(key=lambda x: x["passRate"])
        
        # 5. Insights
        insights = []
        if pass_pct > 90: insights.append(f"Exceptional semester pass rate of {pass_pct}%.")
        elif pass_pct < 50: insights.append(f"Critical warning: Only {pass_pct}% of students passed this semester.")
        
        if top: insights.append(f"Top performer is {top[0]['name']} with SGPA {top[0]['sgpa']}.")
        if sub_list:
            hardest = sub_list[0]
            if hardest["passRate"] < 100:
                absent_text = f" ({hardest['absent']} absent)" if hardest.get("absent", 0) > 0 else ""
                insights.append(f"{hardest['name']} is the hardest subject with {hardest['failed']} failures{absent_text}.")
            perfect = [s for s in sub_list if s["passRate"] == 100]
            if perfect:
                insights.append(f"{len(perfect)} subjects achieved a 100% pass rate.")
                
        analysis[sem] = {
            "stats": {"total": total_students, "passed": passed_count, "failed": failed_count, "passRate": pass_pct, "avgSgpa": avg_sgpa},
            "subjects": sub_list,
            "gradeDistribution": gradeDist,
            "topPerformers": top,
            "insights": insights
        }
    return analysis
