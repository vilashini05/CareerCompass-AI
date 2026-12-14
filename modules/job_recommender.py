
import streamlit as st


JOB_PROFILES = {

    "Junior Python Developer": {
        "skills": [
            "python",
            "sql",
            "git",
            "github",
            "api"
        ],
        "description": "Develop Python applications and backend systems.",
        "level": "Entry Level"
    },

    "Junior Machine Learning Engineer": {
        "skills": [
            "python",
            "machine learning",
            "numpy",
            "pandas",
            "scikit-learn",
            "statistics"
        ],
        "description": "Build, train and evaluate machine learning models.",
        "level": "Entry Level"
    },

    "AI/ML Intern": {
        "skills": [
            "python",
            "artificial intelligence",
            "machine learning",
            "pandas",
            "numpy"
        ],
        "description": "Assist in developing AI and machine learning solutions.",
        "level": "Internship"
    },

    "Junior Data Scientist": {
        "skills": [
            "python",
            "sql",
            "machine learning",
            "pandas",
            "numpy",
            "statistics"
        ],
        "description": "Analyze datasets and build predictive models.",
        "level": "Entry Level"
    },

    "Python Backend Developer": {
        "skills": [
            "python",
            "sql",
            "api",
            "git",
            "github"
        ],
        "description": "Develop backend applications and APIs using Python.",
        "level": "Entry Level"
    },

    "Data Analyst Intern": {
        "skills": [
            "python",
            "sql",
            "pandas",
            "excel",
            "data analysis",
            "statistics"
        ],
        "description": "Analyze data and prepare meaningful reports.",
        "level": "Internship"
    }
}


def recommend_jobs(user_skills):

    results = []

    user_skills = set(
        skill.lower() for skill in user_skills
    )

    for job, details in JOB_PROFILES.items():

        required_skills = set(details["skills"])

        matched = user_skills.intersection(
            required_skills
        )

        missing = required_skills.difference(
            user_skills
        )

        score = (
            len(matched) / len(required_skills)
        ) * 100

        results.append({
            "title": job,
            "description": details["description"],
            "level": details["level"],
            "score": round(score, 2),
            "matched": sorted(matched),
            "missing": sorted(missing)
        })

    results.sort(
        key=lambda x: x["score"],
        reverse=True
    )

    return results


def display_job_recommendations(user_skills):

    st.header("💼 6. Job Role Recommendations")

    st.write(
        "Explore job roles that match your identified skills."
    )

    jobs = recommend_jobs(user_skills)

    for index, job in enumerate(jobs, start=1):

        with st.expander(
            f"{index}. {job['title']} — {job['score']}%"
        ):

            st.write(job["description"])

            st.write("Experience Level:", job["level"])

            st.progress(job["score"] / 100)

            st.markdown("**Matched Skills**")

            st.success(
                ", ".join(job["matched"])
                if job["matched"]
                else "No matched skills"
            )

            st.markdown("**Skills to Improve**")

            st.warning(
                ", ".join(job["missing"])
                if job["missing"]
                else "All profile skills matched!"
            )

    st.caption(
        "These are sample role recommendations based on "
        "skill similarity, not live job listings or "
        "employment guarantees."
    )
