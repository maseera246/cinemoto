
from recommendation import recommend_similar_movies

movies = [
    {
        "id": 1,
        "title": "Interstellar",
        "overview": "Astronauts travel through a wormhole to find a new home for humanity.",
        "genres": ["Science Fiction", "Adventure", "Drama"],
    },
    {
        "id": 2,
        "title": "The Martian",
        "overview": "An astronaut struggles to survive alone on Mars using science.",
        "genres": ["Science Fiction", "Adventure", "Drama"],
    },
    {
        "id": 3,
        "title": "The Notebook",
        "overview": "Two people experience a romantic relationship across many years.",
        "genres": ["Romance", "Drama"],
    },
    {
        "id": 4,
        "title": "Gravity",
        "overview": "Astronauts struggle to survive after an accident in space.",
        "genres": ["Science Fiction", "Thriller"],
    },
]

selected = movies[0]

results = recommend_similar_movies(
    selected_movie=selected,
    movies=movies,
    limit=3,
)

print(f"\nMovies similar to: {selected['title']}\n")

for movie in results:
    print(
        f"{movie['title']} "
        f"| Similarity: {movie['similarity']}"
    )
