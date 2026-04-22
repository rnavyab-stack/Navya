def build_prompt(name, goal, user_skills, missing_skills, weekly_hours, duration):
    current_skills_text = ", ".join(user_skills) if user_skills else "No current skills provided"
    missing_skills_text = ", ".join(missing_skills) if missing_skills else "No missing skills"

    prompt = f"""
You are an AI career mentor.

Student name: {name if name else "Student"}
Target career goal: {goal}
Current skills: {current_skills_text}
Missing skills: {missing_skills_text}
Available study hours per week: {weekly_hours}
Preferred learning duration: {duration}

Generate:
1. A personalized learning roadmap
2. Step-by-step order of learning
3. A realistic timeline
4. Recommended focus for each phase
5. Final outcome after completion

Keep the explanation simple, practical, and student-friendly.
"""
    return prompt