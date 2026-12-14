from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from data.career_profiles import CAREER_PROFILES


def recommend_careers(user_skills, top_n=3):

    if not user_skills:
        return []

    career_names = list(CAREER_PROFILES.keys())

    career_documents = [
        " ".join(CAREER_PROFILES[name]["skills"])
        for name in career_names
    ]

    user_document = " ".join(user_skills)

    documents = career_documents + [user_document]

    vectorizer = TfidfVectorizer()
    vectors = vectorizer.fit_transform(documents)

    similarities = cosine_similarity(
        vectors[-1],
        vectors[:-1]
    )[0]

    results = []

    for index, score in enumerate(similarities):
        career = career_names[index]

        results.append({
            "career": career,
            "score": round(float(score) * 100, 2),
            "description": CAREER_PROFILES[career]["description"]
        })

    results.sort(key=lambda item: item["score"], reverse=True)

    return results[:top_n]