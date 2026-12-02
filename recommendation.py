
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def recommend_similar_movies(selected_movie, movies, limit=5):
    """Rank candidate movies using TF-IDF and cosine similarity."""

    if not movies:
        return []

    selected_id = selected_movie.get("id")

    def build_text(item):
        title = item.get("title") or ""
        overview = item.get("overview") or ""
        genres = item.get("genres") or []

        # Repeat genres to give them more influence in the text representation.
        genre_text = " ".join(genres * 3)

        return f"{title} {overview} {genre_text}"

    candidates = [
        item for item in movies
        if item.get("id") != selected_id
    ]

    if not candidates:
        return []

    documents = [
        build_text(item) for item in candidates
    ]
    documents.append(build_text(selected_movie))

    vectorizer = TfidfVectorizer(
        stop_words="english",
        ngram_range=(1, 2),
        sublinear_tf=True,
    )

    try:
        tfidf_matrix = vectorizer.fit_transform(documents)
    except ValueError:
        # Handle descriptions with no usable text.
        return []

    scores = cosine_similarity(
        tfidf_matrix[-1],
        tfidf_matrix[:-1],
    ).flatten()

    ranked_indices = scores.argsort()[::-1]
    recommendations = []

    for index in ranked_indices:
        if scores[index] <= 0:
            continue

        result = candidates[index].copy()
        result["similarity"] = round(float(scores[index]), 3)
        recommendations.append(result)

        if len(recommendations) >= limit:
            break

    return recommendations
