import os
import re

import requests
from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request

from recommendation import recommend_similar_movies


# ============================================
# CONFIGURATION
# ============================================

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
load_dotenv(os.path.join(BASE_DIR, ".env"))

app = Flask(
    __name__,
    static_folder=os.path.join(BASE_DIR, "static"),
    template_folder=os.path.join(BASE_DIR, "templates"),
)

TMDB_API_KEY = os.getenv("TMDB_API_KEY")
TMDB_BASE_URL = "https://api.themoviedb.org/3"
IMAGE_BASE_URL = "https://image.tmdb.org/t/p/w500"


# ============================================
# GENRE DATA
# ============================================

GENRES = {
    28: "Action",
    12: "Adventure",
    16: "Animation",
    35: "Comedy",
    80: "Crime",
    99: "Documentary",
    18: "Drama",
    10751: "Family",
    14: "Fantasy",
    36: "History",
    27: "Horror",
    10402: "Music",
    9648: "Mystery",
    10749: "Romance",
    878: "Science Fiction",
    53: "Thriller",
    10752: "War",
    37: "Western",
    10759: "Action & Adventure",
    10762: "Kids",
    10763: "News",
    10764: "Reality",
    10765: "Sci-Fi & Fantasy",
    10766: "Soap",
    10767: "Talk",
    10768: "War & Politics",
    10769: "Foreign",
    10770: "TV Movie",
}


# ============================================
# MOOD SEARCH CONFIGURATION
# ============================================

MOODS = {
    "emotional": {
        "genres": [18, 10749, 10751],
        "keywords": [
            "emotional", "heartfelt", "moving", "family",
            "love", "loss", "friendship", "life", "relationship",
        ],
    },
    "sad": {
        "genres": [18, 10749],
        "keywords": [
            "sad", "grief", "loss", "tragedy", "heartbreak",
            "lonely", "death", "farewell", "emotional",
        ],
    },
    "heartbreaking": {
        "genres": [18, 10749],
        "keywords": [
            "heartbreaking", "tragedy", "loss", "grief",
            "love", "separation", "emotional",
        ],
    },
    "feel-good": {
        "genres": [35, 10751],
        "keywords": [
            "feel good", "uplifting", "friendship", "hope",
            "inspiring", "happy", "family", "positive",
        ],
    },
    "feel good": {
        "genres": [35, 10751],
        "keywords": [
            "feel good", "uplifting", "friendship", "hope",
            "inspiring", "happy", "family", "positive",
        ],
    },
    "happy": {
        "genres": [35, 10751, 12],
        "keywords": [
            "happy", "fun", "friendship", "comedy",
            "adventure", "uplifting", "feel good",
        ],
    },
    "romantic": {
        "genres": [10749],
        "keywords": [
            "romance", "romantic", "love", "relationship",
            "couple", "dating", "heart", "wedding",
        ],
    },
    "romance": {
        "genres": [10749],
        "keywords": [
            "romance", "love", "relationship", "couple",
            "dating", "wedding",
        ],
    },
    "funny": {
        "genres": [35],
        "keywords": [
            "funny", "comedy", "humor", "hilarious",
            "laugh", "parody",
        ],
    },
    "comedy": {
        "genres": [35],
        "keywords": ["comedy", "funny", "humor", "laugh"],
    },
    "thriller": {
        "genres": [53, 9648, 80],
        "keywords": [
            "thriller", "suspense", "mystery", "crime",
            "investigation", "danger", "conspiracy",
        ],
    },
    "suspense": {
        "genres": [53, 9648],
        "keywords": [
            "suspense", "mystery", "danger", "investigation",
            "thriller", "secret",
        ],
    },
    "mystery": {
        "genres": [9648, 53],
        "keywords": [
            "mystery", "detective", "investigation",
            "secret", "crime", "suspense",
        ],
    },
    "scary": {
        "genres": [27, 53],
        "keywords": [
            "scary", "horror", "haunted", "ghost",
            "supernatural", "fear", "monster",
        ],
    },
    "horror": {
        "genres": [27],
        "keywords": [
            "horror", "haunted", "ghost", "supernatural",
            "fear", "monster",
        ],
    },
    "action": {
        "genres": [28, 12, 10759],
        "keywords": [
            "action", "adventure", "fight", "hero",
            "mission", "war", "chase",
        ],
    },
    "adventure": {
        "genres": [12, 28, 14],
        "keywords": [
            "adventure", "journey", "quest", "exploration",
            "fantasy", "discovery",
        ],
    },
    "sci-fi": {
        "genres": [878, 14, 10765],
        "keywords": [
            "science fiction", "space", "future", "technology",
            "alien", "robot", "time travel",
        ],
    },
    "science fiction": {
        "genres": [878, 14, 10765],
        "keywords": [
            "science fiction", "space", "future", "technology",
            "alien", "robot", "time travel",
        ],
    },
    "fantasy": {
        "genres": [14, 12, 10765],
        "keywords": [
            "fantasy", "magic", "mythical", "kingdom",
            "adventure", "supernatural",
        ],
    },
    "inspiring": {
        "genres": [18, 10751],
        "keywords": [
            "inspiring", "inspirational", "motivation",
            "overcoming", "dream", "hope", "success",
        ],
    },
    "motivational": {
        "genres": [18, 10751],
        "keywords": [
            "motivation", "inspiring", "dream", "success",
            "determination", "overcoming",
        ],
    },
    "dark": {
        "genres": [18, 53, 80, 9648],
        "keywords": [
            "dark", "psychological", "crime", "mystery",
            "suspense", "revenge",
        ],
    },
    "psychological": {
        "genres": [18, 53, 9648],
        "keywords": [
            "psychological", "mind", "mystery", "thriller",
            "obsession", "identity",
        ],
    },
    "documentary": {
        "genres": [99],
        "keywords": [
            "documentary", "real life", "history",
            "investigation", "true story",
        ],
    },
}


# ============================================
# LANGUAGE SEARCH CONFIGURATION
# ============================================

LANGUAGES = {
    "japanese": "ja",
    "japan": "ja",
    "japanese language": "ja",
    "korean": "ko",
    "korea": "ko",
    "korean language": "ko",
    "hindi": "hi",
    "india hindi": "hi",
    "tamil": "ta",
    "telugu": "te",
    "malayalam": "ml",
    "kannada": "kn",
    "bengali": "bn",
    "marathi": "mr",
    "urdu": "ur",
    "chinese": "zh",
    "mandarin": "zh",
    "thai": "th",
    "english": "en",
    "british": "en",
    "american": "en",
    "spanish": "es",
    "french": "fr",
    "german": "de",
    "italian": "it",
    "portuguese": "pt",
    "turkish": "tr",
    "arabic": "ar",
    "russian": "ru",
    "indonesian": "id",
    "filipino": "tl",
    "dutch": "nl",
    "swedish": "sv",
    "danish": "da",
    "norwegian": "no",
    "polish": "pl",
    "persian": "fa",
    "iranian": "fa",
    "hebrew": "he",
    "greek": "el",
    "vietnamese": "vi",
    "ukrainian": "uk",
}


# ============================================
# TMDB REQUEST HELPER
# ============================================

def tmdb_get(endpoint, params=None):
    """Request TMDB data without exposing the API key to the browser."""

    if not TMDB_API_KEY:
        raise RuntimeError(
            "TMDB_API_KEY is missing. Check your .env file."
        )

    query_params = {"api_key": TMDB_API_KEY}

    if params:
        query_params.update(params)

    response = requests.get(
        f"{TMDB_BASE_URL}{endpoint}",
        params=query_params,
        timeout=15,
    )

    response.raise_for_status()
    return response.json()


# ============================================
# FORMAT TMDB RESULTS
# ============================================

def format_item(item, media_type):
    """Convert a TMDB result into Cinemoto's card format."""

    title = (
        item.get("title")
        if media_type == "movie"
        else item.get("name")
    )

    release_date = (
        item.get("release_date")
        if media_type == "movie"
        else item.get("first_air_date")
    )

    genres_data = item.get("genres", [])

    if genres_data and isinstance(genres_data[0], dict):
        genre_names = [
            genre["name"]
            for genre in genres_data
            if genre.get("name")
        ]
    else:
        genre_names = [
            GENRES[genre_id]
            for genre_id in item.get("genre_ids", [])
            if genre_id in GENRES
        ]

    overview = item.get("overview") or ""
    poster_path = item.get("poster_path")

    poster = (
        f"{IMAGE_BASE_URL}{poster_path}"
        if poster_path
        else ""
    )

    return {
        "id": item.get("id"),
        "title": title or "Untitled",
        "year": release_date[:4] if release_date else "—",
        "type": media_type,
        "genre": genre_names[0] if genre_names else "Explore",
        "genres": genre_names,
        "rating": f"{item.get('vote_average', 0):.1f}",
        "overview": overview,
        "tags": " ".join([title or "", overview, *genre_names]),
        "poster": poster,
        "original_language": item.get("original_language", ""),
    }


# ============================================
# SEARCH CLASSIFICATION
# ============================================

def normalize_query(query):
    """Normalize a search phrase for classification."""

    return re.sub(r"\s+", " ", query.strip().lower())


def detect_language(query):
    """Recognize searches for a language or nationality."""

    normalized = normalize_query(query)

    if normalized in LANGUAGES:
        return LANGUAGES[normalized]

    # Also support phrases such as "Japanese dramas".
    words = normalized.split()

    if words:
        first_word = words[0]

        if first_word in LANGUAGES:
            return LANGUAGES[first_word]

    return None


def detect_mood(query):
    """Recognize moods from short phrases as well as exact labels."""

    normalized = normalize_query(query)

    # Natural-language aliases people commonly use when describing a mood.
    mood_aliases = {
        "sad": ("i want to cry", "make me cry", "something that will make me cry", "tearjerker", "heartbroken", "feel like crying"),
        "funny": ("make me laugh", "something funny", "i want to laugh", "comedy movie", "lighthearted", "feel happy"),
        "romantic": ("love story", "romantic movie", "date night", "enemies to lovers", "friends to lovers"),
        "thriller": ("keep me on the edge of my seat", "edge of my seat", "plot twist", "mind blowing twist", "suspenseful"),
        "scary": ("scare me", "something scary", "horror movie", "i want to be scared"),
        "feel-good": ("comfort movie", "comfort watch", "cozy movie", "uplifting movie", "make me feel better"),
        "inspiring": ("inspire me", "based on a true story", "overcome obstacles", "underdog story"),
        "sci-fi": ("outer space", "space adventure", "time travel", "futuristic"),
        "fantasy": ("magical", "magic powers", "magical powers", "wizard", "witches", "spells", "enchanted world", "mythical creatures"),
        "action": ("superhero", "super heroes", "super heroes", "super powers", "save the world", "fight evil", "masked hero"),
    }
    for mood_name, phrases in mood_aliases.items():
        if any(phrase in normalized for phrase in phrases):
            return MOODS.get(mood_name) or MOODS.get({"sad": "sad", "scary": "scary"}.get(mood_name, mood_name))

    if normalized in MOODS:
        return MOODS[normalized]

    # Allow phrases such as "emotional movies" or
    # "romantic tv shows".
    removable_words = {
        "movie", "movies", "film", "films",
        "show", "shows", "series", "drama", "dramas",
        "anime", "to", "watch", "something", "some",
        "please", "me", "find", "recommend",
    }

    words = [
        word for word in normalized.split()
        if word not in removable_words
    ]

    shortened = " ".join(words)

    if shortened in MOODS:
        return MOODS[shortened]

    for word in words:
        if word in MOODS:
            return MOODS[word]

    return None


# ============================================
# RANK MOOD RESULTS
# ============================================

def rank_mood_results(items, mood):
    """Prioritize genre matches and related story descriptions."""

    keywords = [
        word.lower()
        for word in mood["keywords"]
    ]

    genre_ids = set(mood["genres"])

    def score(item):
        item_genres = set(item.get("genre_ids", []))
        overview = (item.get("overview") or "").lower()
        title = (item.get("title") or item.get("name") or "").lower()

        genre_score = len(item_genres.intersection(genre_ids)) * 5

        keyword_score = sum(
            1 for keyword in keywords
            if keyword in overview
        )

        title_score = sum(
            1 for keyword in keywords
            if keyword in title
        )

        popularity = min(
            float(item.get("popularity", 0) or 0) / 100,
            2,
        )

        return (
            genre_score
            + keyword_score
            + title_score
            + popularity
        )

    return sorted(items, key=score, reverse=True)


# ============================================
# DISCOVER TITLES BY LANGUAGE
# ============================================

def discover_language_titles(language_code):
    """Fetch both movies and TV shows in the requested language."""

    movie_data = tmdb_get(
        "/discover/movie",
        {
            "with_original_language": language_code,
            "sort_by": "popularity.desc",
            "include_adult": "false",
            "page": 1,
        },
    )

    tv_data = tmdb_get(
        "/discover/tv",
        {
            "with_original_language": language_code,
            "sort_by": "popularity.desc",
            "include_adult": "false",
            "page": 1,
        },
    )

    movies = [
        format_item(item, "movie")
        for item in movie_data.get("results", [])
    ]

    shows = [
        format_item(item, "tv")
        for item in tv_data.get("results", [])
    ]

    # Interleave the two types so All contains both.
    results = []

    for index in range(max(len(movies), len(shows))):
        if index < len(movies):
            results.append(movies[index])

        if index < len(shows):
            results.append(shows[index])

    return results


# ============================================
# DISCOVER TITLES BY MOOD
# ============================================

def discover_mood_titles(mood):
    """Fetch movies and TV shows matching mood-related genres."""

    genre_expression = "|".join(
        str(genre_id) for genre_id in mood["genres"]
    )

    movie_data = tmdb_get(
        "/discover/movie",
        {
            "with_genres": genre_expression,
            "sort_by": "popularity.desc",
            "include_adult": "false",
            "page": 1,
        },
    )

    tv_data = tmdb_get(
        "/discover/tv",
        {
            "with_genres": genre_expression,
            "sort_by": "popularity.desc",
            "include_adult": "false",
            "page": 1,
        },
    )

    movie_items = movie_data.get("results", [])
    tv_items = tv_data.get("results", [])

    ranked_movies = rank_mood_results(movie_items, mood)
    ranked_shows = rank_mood_results(tv_items, mood)

    movies = [
        format_item(item, "movie")
        for item in ranked_movies
    ]

    shows = [
        format_item(item, "tv")
        for item in ranked_shows
    ]

    results = []

    for index in range(max(len(movies), len(shows))):
        if index < len(movies):
            results.append(movies[index])

        if index < len(shows):
            results.append(shows[index])

    return results


# ============================================
# HOMEPAGE
# ============================================

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/home")
def home_data():
    """Return popular movies, shows, and current movie releases."""

    try:
        popular_movies = tmdb_get(
            "/movie/popular"
        ).get("results", [])

        popular_tv = tmdb_get(
            "/tv/popular"
        ).get("results", [])

        recent_movies = tmdb_get(
            "/movie/now_playing"
        ).get("results", [])

        movies = [
            format_item(item, "movie")
            for item in popular_movies
        ]

        shows = [
            format_item(item, "tv")
            for item in popular_tv
        ]

        releases = [
            format_item(item, "movie")
            for item in recent_movies
        ]

        popular = []

        for index in range(max(len(movies), len(shows))):
            if index < len(movies):
                popular.append(movies[index])

            if index < len(shows):
                popular.append(shows[index])

        return jsonify({
            "popular": popular,
            "releases": releases,
        })

    except (requests.RequestException, RuntimeError):
        app.logger.exception("TMDB home data request failed")

        return jsonify({
            "error": "Could not load homepage data. Check your TMDB setup."
        }), 502


# ============================================
# NATURAL-LANGUAGE CONCEPT SEARCH
# ============================================

SEARCH_CONCEPTS = {
    "superhero": {
        "phrases": ("superhero", "super hero", "super heroes", "superheroes", "super powers", "superpower", "marvel", "dc comics", "save the world", "fight evil"),
        "genres": [28, 12, 878, 14],
        "keywords": ["superhero", "super power"],
    },
    "magic": {
        "phrases": ("magical", "magic", "wizard", "witch", "witches", "spell", "spells", "enchanted", "mythical", "fairy", "fairies", "dragon", "dragons", "supernatural", "elemental powers", "control fire", "control water"),
        "genres": [14, 12, 10751],
        "keywords": ["magic", "wizard", "witch"],
    },
    "space": {
        "phrases": ("space", "outer space", "galaxy", "alien", "astronaut", "spaceship", "intergalactic"),
        "genres": [878, 12],
        "keywords": ["space", "alien"],
    },
    "detective": {
        "phrases": ("detective", "solve a murder", "murder mystery", "whodunit", "investigation", "crime solving"),
        "genres": [9648, 80, 53],
        "keywords": ["detective", "murder mystery"],
    },
    "survival": {
        "phrases": ("survive", "survival", "stranded", "apocalypse", "end of the world", "post apocalyptic", "zombie", "zombies"),
        "genres": [12, 28, 53, 878, 27],
        "keywords": ["survival", "post-apocalyptic", "zombie"],
    },
    "romance": {
        "phrases": ("love story", "fall in love", "enemies to lovers", "friends to lovers", "romantic", "relationship drama"),
        "genres": [10749, 18, 35],
        "keywords": ["love", "romance", "relationship"],
    },
    "school": {
        "phrases": ("high school", "school student", "college student", "university student", "campus life", "school life"),
        "genres": [18, 35, 10749],
        "keywords": ["high school", "college", "school"],
    },
    "animation": {
        "phrases": ("animated", "animation", "cartoon", "anime", "anime movie"),
        "genres": [16, 14, 12],
        "keywords": ["anime", "animation"],
    },
    "heist": {
        "phrases": ("heist", "robbery", "steal a", "bank robbery", "master thief"),
        "genres": [80, 53, 28],
        "keywords": ["heist", "robbery"],
    },
    "music": {
        "phrases": ("musician", "music industry", "band", "singer", "concert", "dance competition", "dancer"),
        "genres": [10402, 18, 35],
        "keywords": ["music", "musician", "dance"],
    },
    "sports": {
        "phrases": ("football team", "basketball", "sports movie", "athlete", "sports team", "winning a championship"),
        "genres": [18, 35],
        "keywords": ["sports", "football", "basketball"],
    },
    "revenge": {
        "phrases": ("revenge", "seeking revenge", "revenge story", "betrayed and", "gets revenge"),
        "genres": [28, 53, 80, 18],
        "keywords": ["revenge", "betrayal"],
    },
}


def detect_search_concepts(query):
    """Identify story concepts inside a sentence, not just title words."""
    normalized = normalize_query(query)
    matched = []
    for name, concept in SEARCH_CONCEPTS.items():
        if any(phrase in normalized for phrase in concept["phrases"]):
            matched.append(concept)
    return matched


def discover_concept_titles(query, concepts):
    """Use TMDB discover and keyword metadata for descriptive searches."""
    genre_ids = []
    keyword_terms = []
    for concept in concepts:
        genre_ids.extend(concept["genres"])
        keyword_terms.extend(concept["keywords"])
    genre_ids = list(dict.fromkeys(genre_ids))
    keyword_terms = list(dict.fromkeys(keyword_terms))

    keyword_ids = []
    for term in keyword_terms[:5]:
        try:
            found = tmdb_get("/search/keyword", {"query": term}).get("results", [])
            # Prefer close name matches; use a small number to keep discover focused.
            exact = [item for item in found if term.lower() in item.get("name", "").lower()]
            candidates = exact or found
            keyword_ids.extend(item["id"] for item in candidates[:2] if item.get("id"))
        except requests.RequestException:
            app.logger.warning("TMDB keyword lookup failed for %s", term, exc_info=True)
    keyword_ids = list(dict.fromkeys(keyword_ids))[:8]

    combined = []
    for media_type in ("movie", "tv"):
        params = {
            "sort_by": "popularity.desc",
            "include_adult": "false",
            "page": 1,
            "with_genres": "|".join(str(value) for value in genre_ids),
        }
        if keyword_ids:
            params["with_keywords"] = "|".join(str(value) for value in keyword_ids)
        endpoint = "/discover/movie" if media_type == "movie" else "/discover/tv"
        data = tmdb_get(endpoint, params)
        items = data.get("results", [])
        # Rank against the user's full description so story summaries matter,
        # while popularity provides a sensible tie-breaker.
        query_terms = [word for word in re.findall(r"[a-z0-9]+", query.lower()) if len(word) > 3 and word not in {
            "want", "with", "that", "this", "have", "movie", "movies", "show", "shows", "something", "where", "about", "from", "into", "they", "them", "make", "find", "watch", "like", "looking", "please", "hero", "heroes"
        }]
        def score(item):
            text = " ".join([item.get("title", ""), item.get("name", ""), item.get("overview", "")]).lower()
            term_score = sum(2 for term in query_terms if term in text)
            genre_score = len(set(item.get("genre_ids", [])) & set(genre_ids)) * 3
            popularity = min(float(item.get("popularity", 0) or 0) / 100, 2)
            return term_score + genre_score + popularity
        for item in sorted(items, key=score, reverse=True):
            combined.append(format_item(item, media_type))

    # De-duplicate across results and return a useful mixed list.
    unique = []
    seen = set()
    for item in combined:
        key = (item.get("type"), item.get("id"))
        if key not in seen:
            seen.add(key)
            unique.append(item)
    return unique[:30]


# ============================================
# ACTOR FILMOGRAPHY SEARCH
# ============================================

def extract_actor_name(query):
    """Recognize common actor-search phrases without hijacking title searches."""
    cleaned = re.sub(r"\s+", " ", query.strip())
    patterns = [
        r"^(?:movies|films|shows|series)\s+(?:by|with|starring)\s+(.+?)\s*$",
        r"^(.+?)\s+(?:movies|films|filmography|acting career|tv shows|shows|series)\s*$",
        r"^(?:movies|films|shows|series)\s+(?:starring|featuring)\s+(.+?)\s*$",
        r"^what movies has\s+(.+?)\s+(?:starred in|acted in|been in)\??$",
        r"^movies\s+(?:of|with)\s+(.+?)\s*$",
    ]
    for pattern in patterns:
        match = re.match(pattern, cleaned, flags=re.IGNORECASE)
        if match:
            name = match.group(1).strip(" ?.!,")
            if name:
                return name
    return None


def discover_actor_titles(actor_query):
    """Find a person on TMDB and return their popular movie/TV credits."""
    people_data = tmdb_get("/search/person", {
        "query": actor_query,
        "include_adult": "false",
    })
    people = people_data.get("results", [])
    if not people:
        return {"results": [], "actor": None}

    normalized_query = re.sub(r"[^a-z0-9 ]", "", actor_query.lower()).strip()
    person = next((p for p in people if re.sub(
        r"[^a-z0-9 ]", "", (p.get("name") or "").lower()
    ).strip() == normalized_query), people[0])

    credits_data = tmdb_get(f"/person/{person['id']}/combined_credits")
    credits = credits_data.get("cast", [])
    unique = {}
    for credit in credits:
        media_type = credit.get("media_type")
        if media_type not in ("movie", "tv"):
            continue
        credit_id = credit.get("id")
        if not credit_id:
            continue
        key = (media_type, credit_id)
        if key not in unique:
            unique[key] = credit

    sorted_credits = sorted(
        unique.values(),
        key=lambda item: (
            float(item.get("popularity", 0) or 0),
            float(item.get("vote_count", 0) or 0),
        ),
        reverse=True,
    )
    return {
        "actor": {
            "id": person.get("id"),
            "name": person.get("name"),
            "profile": (
                f"https://image.tmdb.org/t/p/w500{person['profile_path']}"
                if person.get("profile_path") else ""
            ),
        },
        "results": [format_item(item, item["media_type"]) for item in sorted_credits[:30]],
    }


# ============================================
# SMART SEARCH
# ============================================

@app.route("/api/search")
def search():
    """
    Search by language, mood, or actual title.

    Language queries use original-language metadata.
    Mood queries use genre discovery.
    Other queries use TMDB multi-search.
    """

    query = request.args.get("q", "").strip()

    if not query:
        return jsonify({"results": []})

    try:
        # Actor filmography searches such as "Chris Evans movies" or
        # "movies with Anne Hathaway" are handled before ordinary title search.
        actor_query = extract_actor_name(query)
        if actor_query:
            actor_data = discover_actor_titles(actor_query)
            return jsonify({
                "results": actor_data["results"],
                "search_type": "actor",
                "actor": actor_data["actor"],
            })

        language_code = detect_language(query)

        if language_code:
            results = discover_language_titles(language_code)

            return jsonify({
                "results": results,
                "search_type": "language",
            })

        # Story concepts take priority over broad mood matches. For example,
        # "superhero with magical powers" should search superhero/fantasy
        # story metadata instead of literal titles containing those words.
        concepts = detect_search_concepts(query)
        if concepts:
            results = discover_concept_titles(query, concepts)
            return jsonify({
                "results": results,
                "search_type": "concept",
            })

        mood = detect_mood(query)

        if mood:
            results = discover_mood_titles(mood)

            return jsonify({
                "results": results,
                "search_type": "mood",
            })

        # Ordinary title search remains available.
        data = tmdb_get(
            "/search/multi",
            {
                "query": query,
                "include_adult": "false",
            },
        )

        results = []

        for item in data.get("results", []):
            media_type = item.get("media_type")

            if media_type not in ("movie", "tv"):
                continue

            results.append(format_item(item, media_type))

        return jsonify({
            "results": results,
            "search_type": "title",
        })

    except requests.RequestException:
        app.logger.exception("TMDB search request failed")

        return jsonify({
            "error": "Search failed. Please try again."
        }), 502

    except RuntimeError as error:
        app.logger.exception("TMDB search configuration error")

        return jsonify({"error": str(error)}), 500


# ============================================
# SIMILAR TITLE RECOMMENDATIONS
# ============================================

@app.route("/api/recommendations")
def recommendations():
    """Recommend titles similar to a selected movie or TV show."""

    item_id = request.args.get("id", type=int)

    media_type = request.args.get(
        "type", "movie"
    ).strip().lower()

    if not item_id or media_type not in ("movie", "tv"):
        return jsonify({
            "error": "Provide a valid id and type (movie or tv)."
        }), 400

    try:
        selected_data = tmdb_get(
            f"/{media_type}/{item_id}"
        )

        selected_movie = format_item(
            selected_data, media_type
        )

        similar_data = tmdb_get(
            f"/{media_type}/{item_id}/similar"
        )

        candidates = [
            format_item(item, media_type)
            for item in similar_data.get("results", [])
        ]

        results = recommend_similar_movies(
            selected_movie=selected_movie,
            movies=candidates,
            limit=5,
        )

        return jsonify({
            "selected": selected_movie,
            "results": results,
        })

    except requests.RequestException:
        app.logger.exception(
            "TMDB recommendation request failed"
        )

        return jsonify({
            "error": "Could not load recommendations from TMDB."
        }), 502

    except RuntimeError as error:
        app.logger.exception(
            "Recommendation configuration error"
        )

        return jsonify({"error": str(error)}), 500



# ============================================
# CINEMOTO NLP API
# ============================================

@app.route("/api/nlp/analyze", methods=["POST"])
def nlp_analyze():
    """Analyze review/synopsis text using the standalone NLP pipeline."""
    payload = request.get_json(silent=True) or {}
    content = str(payload.get("text", "")).strip()

    if not content:
        return jsonify({"error": "Please provide text to analyze."}), 400
    if len(content) > 10000:
        return jsonify({"error": "Please keep the text under 10,000 characters."}), 413

    try:
        # Import inside the route so the main site can still start if NLP setup
        # needs troubleshooting.
        from nlp_pipeline import analyze_text
        return jsonify(analyze_text(content))
    except Exception:
        app.logger.exception("NLP text analysis failed")
        return jsonify({
            "error": "NLP analysis failed. Check the terminal for the specific error."
        }), 500


@app.route("/api/nlp/topics", methods=["POST"])
def nlp_topics():
    """Run LDA or LSI topic modelling on a list of review/synopsis documents."""
    payload = request.get_json(silent=True) or {}
    documents = payload.get("texts", [])
    method = str(payload.get("method", "lda")).lower()

    if not isinstance(documents, list):
        return jsonify({"error": "'texts' must be a list of text documents."}), 400
    documents = [str(item).strip() for item in documents if str(item).strip()]
    if len(documents) < 2:
        return jsonify({"error": "Provide at least two non-empty text documents."}), 400
    if len(documents) > 200 or any(len(item) > 10000 for item in documents):
        return jsonify({"error": "Limit is 200 documents, each under 10,000 characters."}), 413
    if method not in ("lda", "lsi"):
        return jsonify({"error": "method must be 'lda' or 'lsi'."}), 400

    try:
        from nlp_pipeline import topic_modeling
        return jsonify(topic_modeling(documents, method=method))
    except Exception:
        app.logger.exception("NLP topic modelling failed")
        return jsonify({"error": "Topic modelling failed. Check the terminal."}), 500


@app.route("/api/nlp/scrape", methods=["POST"])
def nlp_scrape():
    """Extract text from a user-supplied public webpage that permits scraping."""
    payload = request.get_json(silent=True) or {}
    url = str(payload.get("url", "")).strip()

    # Restrict this educational scraper to public HTTP(S) URLs. Avoid localhost,
    # private-network and non-web targets.
    from urllib.parse import urlparse
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https") or not parsed.hostname:
        return jsonify({"error": "Provide a valid public http:// or https:// URL."}), 400
    host = parsed.hostname.lower()
    if host in ("localhost", "127.0.0.1", "::1") or host.endswith(".local"):
        return jsonify({"error": "Local URLs cannot be scraped."}), 400

    try:
        from nlp_pipeline import scrape_webpage
        result = scrape_webpage(url)
        return jsonify(result)
    except Exception:
        app.logger.exception("NLP webpage scraping failed")
        return jsonify({
            "error": "Could not scrape this page. It may block automated access or prohibit scraping."
        }), 502



# ============================================
# RUN APPLICATION
# ============================================


# ============================================
# MOVIE DETAILS & SENTIMENT-CLASSIFIED REVIEWS
# ============================================

def classify_review_sentiment(text):
    """Return a lightweight polarity-based label; it is an estimate, not ground truth."""
    try:
        from textblob import TextBlob
        polarity = float(TextBlob(text or "").sentiment.polarity)
    except Exception:
        positive_words = {"love", "loved", "great", "amazing", "excellent", "wonderful", "funny", "beautiful", "best", "enjoyed"}
        negative_words = {"hate", "hated", "bad", "boring", "awful", "terrible", "worst", "disappointing", "poor", "waste"}
        words = set(re.findall(r"[a-z']+", (text or "").lower()))
        polarity = (len(words & positive_words) - len(words & negative_words)) / max(len(words), 1)
    label = "positive" if polarity >= 0.12 else "negative" if polarity <= -0.12 else "neutral"
    return label, round(polarity, 3)


@app.route("/api/details")
def movie_details():
    """Return full details, credits, trailer, reviews, and similar titles for a selected item."""
    item_id = request.args.get("id", type=int)
    media_type = request.args.get("type", "movie").strip().lower()
    if not item_id or media_type not in ("movie", "tv"):
        return jsonify({"error": "Provide a valid id and type (movie or tv)."}), 400

    try:
        details = tmdb_get(f"/{media_type}/{item_id}", {"append_to_response": "credits,videos"})
        credits = details.get("credits", {})
        videos = details.get("videos", {}).get("results", [])
        trailer = next((v for v in videos if v.get("site") == "YouTube" and v.get("type") == "Trailer"), None)
        title = details.get("title") if media_type == "movie" else details.get("name")
        release_date = details.get("release_date") if media_type == "movie" else details.get("first_air_date")
        runtime = details.get("runtime") if media_type == "movie" else None
        details_out = {
            "id": details.get("id"),
            "title": title,
            "overview": details.get("overview") or "",
            "release_date": release_date or "",
            "runtime": runtime,
            "episode_run_time": details.get("episode_run_time") or [],
            "genres": [g.get("name") for g in details.get("genres", [])],
            "vote_average": details.get("vote_average", 0),
            "vote_count": details.get("vote_count", 0),
            "original_language": details.get("original_language", ""),
            "status": details.get("status", ""),
            "budget": details.get("budget", 0),
            "revenue": details.get("revenue", 0),
            "poster": f"{IMAGE_BASE_URL}{details['poster_path']}" if details.get("poster_path") else "",
            "cast": [
                {"name": person.get("name", ""), "character": person.get("character", "")}
                for person in credits.get("cast", [])[:10]
            ],
            "trailer_url": f"https://www.youtube.com/watch?v={trailer['key']}" if trailer else "",
        }

        review_data = tmdb_get(f"/{media_type}/{item_id}/reviews", {"page": 1})
        reviews = []
        for review in review_data.get("results", []):
            content = (review.get("content") or "").strip()
            sentiment, polarity = classify_review_sentiment(content)
            author_details = review.get("author_details") or {}
            reviews.append({
                "id": review.get("id"),
                "author": review.get("author") or "Viewer",
                "content": content,
                "url": review.get("url") or "",
                "rating": author_details.get("rating"),
                "sentiment": sentiment,
                "sentiment_score": polarity,
                "created_at": review.get("created_at") or "",
            })

        counts = {
            "positive": sum(1 for r in reviews if r["sentiment"] == "positive"),
            "negative": sum(1 for r in reviews if r["sentiment"] == "negative"),
            "neutral": sum(1 for r in reviews if r["sentiment"] == "neutral"),
        }
        similar_data = tmdb_get(f"/{media_type}/{item_id}/similar", {"page": 1})
        similar = [format_item(item, media_type) for item in similar_data.get("results", [])[:10]]

        return jsonify({
            "details": details_out,
            "reviews": reviews,
            "review_summary": {"total": len(reviews), "counts": counts},
            "similar": similar,
        })
    except requests.RequestException:
        app.logger.exception("TMDB movie detail/review request failed")
        return jsonify({"error": "Could not load details or reviews from TMDB. Please try again."}), 502
    except RuntimeError as error:
        app.logger.exception("TMDB detail configuration error")
        return jsonify({"error": str(error)}), 500


# ============================================
# RUN APPLICATION (keep this at the very end so every route is registered)
# ============================================
if __name__ == "__main__":
    app.run(debug=True)
