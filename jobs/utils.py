def calculate_score(required_skills, candidate_skills):
    """
    Calculate skill match percentage between job and candidate.
    Both inputs are lists of strings e.g. ["python", "django"]
    """
    if not required_skills:
        return 0.0

    job_set = set(skill.lower().strip() for skill in required_skills)
    candidate_set = set(skill.lower().strip() for skill in candidate_skills)

    matched = job_set & candidate_set  # common skills

    score = (len(matched) / len(job_set)) * 100
    return round(score, 2)