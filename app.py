
import io
import re

import pdfplumber
import streamlit as st
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

from data.career_profiles import CAREER_PROFILES
from modules.job_recommender import display_job_recommendations

import json
import os
import streamlit as st


# STEP 1: Get project folder path
BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

# STEP 2: Get JSON resource file path
RESOURCE_FILE = os.path.join(
    BASE_DIR,
    "data",
    "learning_resources.json"
)


# STEP 3: Load learning resources
def load_learning_resources():

    if not os.path.exists(RESOURCE_FILE):
        st.error("Learning resources file not found.")
        return {}

    try:
        with open(RESOURCE_FILE, "r", encoding="utf-8") as file:
            resources = json.load(file)

        return resources

    except Exception as error:
        st.error(f"Error loading resources: {error}")
        return {}


# STEP 4: Recommend resources
def recommend_resources(missing_skills):

    resources = load_learning_resources()
    recommendations = {}

    for skill in missing_skills:

        skill_key = skill.lower().strip()

        if skill_key in resources:
            recommendations[skill] = resources[skill_key]

    return recommendations


# STEP 5: Display learning resources
def display_learning_resources(missing_skills):

    st.subheader("📚 Personalized Learning Resources")

    if not missing_skills:
        st.success("You have no missing skills to learn!")
        return

    recommendations = recommend_resources(missing_skills)

    if not recommendations:
        st.info("No learning resources available for these skills.")
        return

    for skill, items in recommendations.items():

        with st.expander(f"📖 Learn {skill.title()}"):

            for index, item in enumerate(items, start=1):

                st.markdown(
                    f"### {index}. {item.get('name', 'Learning Resource')}"
                )

                st.write(
                    f"**Platform:** {item.get('platform', 'Not specified')}"
                )

                st.write(
                    f"**Type:** {item.get('type', 'Not specified')}"
                )

                url = item.get("url")

                if url:
                    st.markdown(f"[📚 Start Learning]({url})")

                st.divider()



# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="CareerCompass AI",
    page_icon="🚀",
    layout="wide"
)


# --------------------------------------------------
# SKILL ALIASES
# --------------------------------------------------

SKILL_ALIASES = {
    "python": ["python"],
    "java": ["java"],
    "sql": ["sql", "mysql", "postgresql"],
    "machine learning": ["machine learning", "ml"],
    "artificial intelligence": ["artificial intelligence", "ai"],
    "deep learning": ["deep learning", "dl"],
    "data analysis": ["data analysis", "data analytics"],
    "data science": ["data science"],
    "pandas": ["pandas"],
    "numpy": ["numpy"],
    "scikit-learn": ["scikit-learn", "scikit learn", "sklearn"],
    "tensorflow": ["tensorflow"],
    "pytorch": ["pytorch", "torch"],
    "statistics": ["statistics", "statistical analysis"],
    "git": ["git"],
    "github": ["github"],
    "streamlit": ["streamlit"],
    "power bi": ["power bi"],
    "excel": ["excel", "microsoft excel"],
    "html": ["html"],
    "css": ["css"],
    "javascript": ["javascript", "js"],
    "react": ["react", "reactjs", "react.js"],
    "api": ["api", "rest api", "restful api"],
    "nlp": ["nlp", "natural language processing"],
    "transformers": [
        "transformers",
        "hugging face",
        "huggingface",
        "transformer model"
    ],
    "docker": ["docker"],
    "flask": ["flask"],
    "django": ["django"],
    "computer vision": ["computer vision"],
    "vision transformer": ["vision transformer", "vit"],
    "plotly": ["plotly"]
}


# --------------------------------------------------
# RESUME TEXT EXTRACTION
# --------------------------------------------------

def extract_resume_text(uploaded_file):
    """Extract readable text from all pages of an uploaded PDF."""
    try:
        uploaded_file.seek(0)
        extracted_text = []

        with pdfplumber.open(uploaded_file) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()

                if page_text:
                    extracted_text.append(page_text)

        return "\n".join(extracted_text)

    except Exception as error:
        st.error(f"Resume extraction error: {error}")
        return ""


# --------------------------------------------------
# SKILL EXTRACTION
# --------------------------------------------------

def extract_skills(text):
    """Identify known skills using whole-word matching."""
    if not text:
        return []

    normalized_text = text.lower()
    identified_skills = []

    for skill, aliases in SKILL_ALIASES.items():
        for alias in aliases:
            pattern = (
                r"(?<!\w)"
                + re.escape(alias.lower())
                + r"(?!\w)"
            )

            if re.search(pattern, normalized_text):
                identified_skills.append(skill)
                break

    return sorted(set(identified_skills))


# --------------------------------------------------
# CAREER RECOMMENDATION ENGINE
# --------------------------------------------------

SKILL_WEIGHTS = {
    "python": 3,
    "machine learning": 3,
    "artificial intelligence": 3,
    "numpy": 2,
    "pandas": 2,
    "scikit-learn": 2,
    "deep learning": 2,
    "pytorch": 2,
    "tensorflow": 2,
    "statistics": 1.5,
    "sql": 1.5,
    "data analysis": 1.5,
    "data science": 1.5,
    "api": 1.5,
    "streamlit": 1,
    "git": 0.5,
    "github": 0.5,
    "transformers": 2,
    "nlp": 2,
    "computer vision": 2,
    "vision transformer": 2,
    "plotly": 0.5
}


def recommend_careers(user_skills):
    """Rank careers using weighted skill overlap."""
    recommendations = []

    user_skill_set = {
        skill.lower().strip()
        for skill in user_skills
    }

    for career, details in CAREER_PROFILES.items():

        career_skills = list(dict.fromkeys(
            skill.lower().strip()
            for skill in details.get("skills", [])
        ))

        matched = [
            skill for skill in career_skills
            if skill in user_skill_set
        ]

        missing = [
            skill for skill in career_skills
            if skill not in user_skill_set
        ]

        total_weight = sum(
            SKILL_WEIGHTS.get(skill, 1)
            for skill in career_skills
        )

        matched_weight = sum(
            SKILL_WEIGHTS.get(skill, 1)
            for skill in matched
        )

        score = (
            matched_weight / total_weight
        ) * 100 if total_weight else 0

        recommendations.append({
            "career": career,
            "description": details.get(
                "description",
                "Career profile description is not available."
            ),
            "score": round(score, 2),
            "matched": matched,
            "missing": missing
        })

    recommendations.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    selected = recommendations[:3]

    # Keep AI/ML Engineer visible as the target career.
    ai_ml_profile = next(
        (
            item for item in recommendations
            if item["career"].strip().lower() == "ai/ml engineer"
        ),
        None
    )

    if ai_ml_profile and all(
        item["career"] != ai_ml_profile["career"]
        for item in selected
    ):
        selected.append(ai_ml_profile)

    return selected


# --------------------------------------------------
# SKILL GAP ANALYSIS
# --------------------------------------------------

def analyze_skill_gap(user_skills, target_career):
    """Compare user skills with the selected career profile."""
    career_details = CAREER_PROFILES.get(target_career)

    if not career_details:
        return [], [], 0.0

    career_skills = list(dict.fromkeys(
        skill.lower().strip()
        for skill in career_details.get("skills", [])
    ))

    user_skill_set = {
        skill.lower().strip()
        for skill in user_skills
    }

    matched_skills = [
        skill for skill in career_skills
        if skill in user_skill_set
    ]

    missing_skills = [
        skill for skill in career_skills
        if skill not in user_skill_set
    ]

    total_skills = len(career_skills)

    coverage = (
        len(matched_skills) / total_skills
    ) * 100 if total_skills else 0

    return matched_skills, missing_skills, round(coverage, 2)


# --------------------------------------------------
# PERSONALIZED LEARNING ROADMAP
# --------------------------------------------------

LEARNING_DESCRIPTIONS = {
    "statistics": "Study probability, mean, median, variance and standard deviation.",
    "numpy": "Practice arrays, indexing, slicing and numerical operations.",
    "scikit-learn": "Learn model training, prediction, preprocessing and evaluation.",
    "deep learning": "Learn neural networks, activation functions and backpropagation.",
    "tensorflow": "Learn how to build and train neural networks with TensorFlow.",
    "pytorch": "Practice tensors, datasets, model building and neural network training.",
    "sql": "Practice queries, filtering, joins and database operations.",
    "pandas": "Learn data cleaning, transformation and data manipulation.",
    "machine learning": "Understand supervised and unsupervised learning algorithms.",
    "python": "Improve Python programming, functions, data structures and problem-solving.",
    "docker": "Learn containerization and how to package applications.",
    "transformers": "Learn transformer architectures and how to use pretrained models.",
    "nlp": "Learn text preprocessing, tokenization and natural language processing.",
    "computer vision": "Learn image preprocessing, classification and computer vision basics.",
    "vision transformer": "Understand patch embeddings, attention and Vision Transformer models.",
    "plotly": "Learn to create interactive charts and data visualizations."
}


def display_learning_roadmap(missing_skills):
    st.subheader("📚 Personalized Learning Roadmap")

    if not missing_skills:
        st.success(
            "Excellent! You have all the skills listed "
            "in this career profile."
        )
        return

    for index, skill in enumerate(missing_skills, start=1):
        description = LEARNING_DESCRIPTIONS.get(
            skill,
            f"Learn the fundamentals and practice {skill}."
        )

        st.markdown(
            f"**Step {index}: Learn {skill.title()}**"
        )
        st.write(description)


# --------------------------------------------------
# PDF REPORT GENERATION
# --------------------------------------------------

def generate_pdf_report(
    user_skills,
    recommendations,
    target_career,
    matched_skills,
    missing_skills,
    coverage
):
    """Create a downloadable PDF career report."""
    buffer = io.BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=A4)

    _, page_height = A4
    y = page_height - 50

    def write_line(text, size=10, gap=20):
        nonlocal y

        text = str(text)

        max_chars = 95
        lines = [
            text[i:i + max_chars]
            for i in range(0, len(text), max_chars)
        ] or [""]

        for line in lines:
            if y < 55:
                pdf.showPage()
                y = page_height - 50

            pdf.setFont("Helvetica", size)

            safe_text = line.encode(
                "latin-1",
                errors="replace"
            ).decode("latin-1")

            pdf.drawString(45, y, safe_text)
            y -= gap

    write_line("CAREERCOMPASS AI", 20, 35)
    write_line("AI-Powered Career Intelligence Report", 12, 30)

    write_line("1. IDENTIFIED SKILLS", 14, 25)

    for skill in user_skills:
        write_line("- " + skill)

    write_line("", 10, 10)
    write_line("2. CAREER RECOMMENDATIONS", 14, 25)

    for item in recommendations:
        write_line(
            f"{item['career']} - {item['score']}% weighted skill match"
        )
        write_line(item["description"], 9, 18)

        if item.get("matched"):
            write_line(
                "Matched: " + ", ".join(item["matched"]),
                9,
                18
            )

        if item.get("missing"):
            write_line(
                "To improve: " + ", ".join(item["missing"]),
                9,
                18
            )

    write_line("", 10, 10)
    write_line("3. TARGET CAREER", 14, 25)
    write_line(target_career)
    write_line(f"Skill Coverage: {coverage}%", 11, 25)

    write_line("Matched Skills", 12, 20)

    for skill in matched_skills:
        write_line("- " + skill)

    write_line("Missing Skills", 12, 20)

    for skill in missing_skills:
        write_line("- " + skill)

    write_line("", 10, 10)
    write_line("4. PERSONALIZED LEARNING ROADMAP", 14, 25)

    for index, skill in enumerate(missing_skills, start=1):
        write_line(f"Step {index}: Learn {skill.title()}")

    write_line("", 10, 10)
    write_line("Generated by CareerCompass AI", 10, 20)
    write_line(
        "Note: Scores are profile skill-match indicators, "
        "not hiring probabilities.",
        8,
        16
    )

    pdf.save()
    buffer.seek(0)

    return buffer.getvalue()


# --------------------------------------------------
# MAIN APPLICATION
# --------------------------------------------------

st.title("🚀 CareerCompass AI")
st.subheader("AI-Powered Career Intelligence Platform")

st.write(
    "Upload your resume, discover your skills, explore suitable "
    "career paths and identify the skills you can learn next."
)

st.divider()


# --------------------------------------------------
# 1. RESUME SKILL ANALYZER
# --------------------------------------------------

st.header("📄 1. Resume Skill Analyzer")

uploaded_file = st.file_uploader(
    "Upload your resume (PDF)",
    type=["pdf"]
)

manual_skills = st.text_input(
    "Or enter your skills manually (comma-separated)",
    placeholder="Python, SQL, Machine Learning, Pandas"
)

# Initialize these variables before using them anywhere.
user_skills = []
resume_text = ""

if uploaded_file is not None:
    resume_text = extract_resume_text(uploaded_file)

    if resume_text.strip():
        user_skills = extract_skills(resume_text)

        if user_skills:
            st.success("Resume skills identified successfully!")
        else:
            st.warning(
                "Resume text was extracted, but no known skills "
                "were identified."
            )
    else:
        st.warning(
            "No readable text was extracted from this PDF. "
            "If it is scanned, OCR may be required."
        )

# Manual skill entry is used if resume extraction finds no skills.
if not user_skills and manual_skills.strip():
    user_skills = extract_skills(manual_skills)

    if user_skills:
        st.success("Manual skills identified successfully!")
    else:
        st.warning(
            "No recognized skills found. Check the spelling "
            "or add skills supported by the skill list."
        )

if user_skills:
    st.subheader("Your Skills")
    st.write(", ".join(user_skills))
    st.metric("Total Skills Identified", len(user_skills))
else:
    st.info(
        "Upload a text-based PDF resume or enter your skills "
        "manually to begin career analysis."
    )

st.divider()


# --------------------------------------------------
# 2. CAREER RECOMMENDATION ENGINE
# --------------------------------------------------

st.header("🚀 2. Career Recommendation Engine")

recommendations = []

if user_skills:
    recommendations = recommend_careers(user_skills)

    st.subheader("Recommended Careers")

    for index, item in enumerate(recommendations, start=1):

        is_additional_target = (
            item["career"].strip().lower() == "ai/ml engineer"
            and index > 3
        )

        if is_additional_target:
            st.markdown("### 🎯 Additional Target Career Match")

        st.markdown(f"**{index}. {item['career']}**")
        st.write(item["description"])

        st.write(
            f"Weighted Skill Match: {item['score']}%"
        )

        st.progress(
            min(item["score"] / 100, 1.0)
        )

        st.markdown("**Why this career matches:**")

        if item["matched"]:
            st.success(", ".join(item["matched"]))
        else:
            st.info("No matching skills identified.")

        st.markdown("**Skills to improve:**")

        if item["missing"]:
            st.warning(", ".join(item["missing"]))
        else:
            st.success("All profile skills matched!")

        st.divider()

    st.caption(
        "Weighted scores reflect skill coverage using the sample "
        "weights configured in this project. They are not job "
        "selection probabilities."
    )

else:
    st.info(
        "Upload a resume or enter skills to view career recommendations."
    )

st.divider()


# --------------------------------------------------
# 3. SKILL GAP ANALYSIS
# --------------------------------------------------

st.header("📊 3. Skill Gap Analysis")

target_career = None
matched_skills = []
missing_skills = []
coverage = 0.0

if user_skills:
    available_careers = list(CAREER_PROFILES.keys())

    default_index = next(
        (
            index for index, career in enumerate(available_careers)
            if career.strip().lower() == "ai/ml engineer"
        ),
        0
    )

    target_career = st.selectbox(
        "Select your target career",
        available_careers,
        index=default_index
    )

    matched_skills, missing_skills, coverage = analyze_skill_gap(
        user_skills,
        target_career
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("Matched Skills", len(matched_skills))
    col2.metric("Missing Skills", len(missing_skills))
    col3.metric("Skill Coverage", f"{coverage}%")

    st.progress(
        min(coverage / 100, 1.0)
    )

    st.markdown("**Matched Skills**")

    if matched_skills:
        st.success(", ".join(matched_skills))
    else:
        st.info("No matched skills.")

    st.markdown("**Skills to Improve**")

    if missing_skills:
        st.warning(", ".join(missing_skills))
    else:
        st.success("No missing skills in this profile!")

else:
    st.info(
        "Upload a resume or enter skills to view skill gaps."
    )

st.divider()


# --------------------------------------------------
# 4. PERSONALIZED LEARNING ROADMAP
# --------------------------------------------------

st.header("📚 4. Personalized Learning Roadmap")

if user_skills and target_career:
    display_learning_roadmap(missing_skills)

    st.divider()

    display_learning_resources(missing_skills)

else:
    st.info(
        "Your learning roadmap and resources will appear "
        "after resume analysis."
    )

st.divider()


# --------------------------------------------------
# 5. DOWNLOAD CAREER REPORT
# --------------------------------------------------

st.header("📥 5. Download Your Career Report")

if user_skills and target_career:
    pdf_data = generate_pdf_report(
        user_skills,
        recommendations,
        target_career,
        matched_skills,
        missing_skills,
        coverage
    )

    st.write(
        "Download a personalized PDF containing your identified "
        "skills, career recommendations, skill gap analysis and "
        "learning roadmap."
    )

    st.download_button(
        label="📥 Download Career Report",
        data=pdf_data,
        file_name="CareerCompass_Report.pdf",
        mime="application/pdf"
    )

else:
    st.info(
        "Upload a resume or enter skills to generate your career report."
    )

st.divider()


# --------------------------------------------------
# 6. JOB ROLE RECOMMENDATIONS
# --------------------------------------------------

st.header("💼 6. Job Role Recommendations")

if user_skills:
    display_job_recommendations(user_skills)

else:
    st.info(
        "Job role recommendations will appear after resume analysis."
    )


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "CareerCompass AI Lite | "
    "AI-Powered Education & Career Intelligence"
)
