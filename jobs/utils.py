def calculate_score(required_skills, candidate_skills):
    if not required_skills:
        return 0.0
    job_set = set(skill.lower().strip() for skill in required_skills)
    candidate_set = set(skill.lower().strip() for skill in candidate_skills)
    matched = job_set & candidate_set
    return round((len(matched) / len(job_set)) * 100, 2)