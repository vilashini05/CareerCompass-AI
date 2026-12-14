from data.career_profiles import CAREER_PROFILES


def analyze_skill_gap(user_skills, selected_career):

    required_skills = CAREER_PROFILES[selected_career]["skills"]

    matched = [
        skill for skill in required_skills
        if skill in user_skills
    ]

    missing = [
        skill for skill in required_skills
        if skill not in user_skills
    ]

    if required_skills:
        coverage = round(
            len(matched) / len(required_skills) * 100,
            2
        )
    else:
        coverage = 0

    return {
        "matched": matched,
        "missing": missing,
        "coverage": coverage
    }


LEARNING_RESOURCES = {
    "python": "Practice Python fundamentals and build small projects.",
    "java": "Learn Java OOP, collections and exception handling.",
    "sql": "Practice SQL queries, joins and database operations.",
    "machine learning": "Study supervised and unsupervised learning.",
    "deep learning": "Learn neural networks and deep learning basics.",
    "numpy": "Practice arrays and numerical operations.",
    "pandas": "Learn DataFrames and data manipulation.",
    "scikit-learn": "Practice model training and evaluation.",
    "tensorflow": "Learn neural network implementation.",
    "pytorch": "Practice building and training neural networks.",
    "statistics": "Study probability, mean, median and standard deviation.",
    "html": "Learn HTML elements and page structure.",
    "css": "Practice layouts, styling and responsive design.",
    "javascript": "Learn JavaScript fundamentals and DOM manipulation.",
    "react": "Learn components, props and state.",
    "git": "Practice version control using Git.",
    "github": "Learn repositories, commits and pull requests.",
    "docker": "Learn containers and Docker basics.",
    "flask": "Build a small Python web application using Flask.",
    "django": "Learn Django models, views and templates.",
    "fastapi": "Build a simple REST API using FastAPI.",
    "power bi": "Create interactive reports and dashboards.",
    "excel": "Practice formulas, charts and data analysis.",
    "data analysis": "Practice analyzing and visualizing datasets.",
    "data science": "Learn data preparation, statistics and modeling.",
    "artificial intelligence": "Study AI fundamentals and intelligent systems.",
    "nlp": "Learn text preprocessing and language processing.",
    "c++": "Practice C++ programming and object-oriented concepts.",
    "c": "Practice C programming and data structures.",
    "computer vision": "Learn image processing and computer vision basics.",
    "aws": "Explore cloud fundamentals and AWS services."
}


def generate_learning_roadmap(missing_skills):

    roadmap = []

    for skill in missing_skills:
        suggestion = LEARNING_RESOURCES.get(
            skill,
            f"Study {skill} fundamentals and build a small practical project."
        )

        roadmap.append({
            "skill": skill,
            "suggestion": suggestion
        })

    return roadmap