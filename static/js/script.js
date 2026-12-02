
// ============================================
// CINEMOTO — Movie Recommendation System
// ============================================

// DOM elements
const popularGrid = document.getElementById("popular-grid");
const releaseGrid = document.getElementById("release-grid");
const emptyState = document.getElementById("popular-empty");
const searchInput = document.getElementById("movie-search");
const searchForm = document.getElementById("search-form");
const popularHeading = document.querySelector("#popular h2");
const mediaFilters = document.getElementById("media-filters");

// Application state
let movies = [];
let newReleases = [];
let searchResults = null;
let activeType = "all";
let activeQuery = "";
let loading = true;
let recommendationMode = false;


// ============================================
// CREATE MOVIE CARD
// ============================================

function createMovieCard(movie, compact = false) {
    const card = document.createElement("article");

    card.className = compact
        ? "movie-card release-card"
        : "movie-card";

    card.tabIndex = 0;
    card.setAttribute("role", "button");
    card.setAttribute(
        "aria-label",
        "Find movies similar to " + (movie.title || "this title")
    );
    card.title = "Click to find similar titles";

    // Poster
    const posterWrap = document.createElement("div");
    posterWrap.className = "poster-wrap";

    const poster = document.createElement("img");
    poster.className = "poster";
    poster.alt = (movie.title || "Movie") + " poster";
    poster.loading = "lazy";

    poster.src = movie.poster || "";

    poster.onerror = function () {
        poster.onerror = null;
        poster.src =
            "https://placehold.co/500x750/402631/FFF5E8?text=Poster+Unavailable";
    };

    // Movie or TV badge
    const badge = document.createElement("span");
    badge.className = "media-badge";
    badge.textContent = movie.type === "tv" ? "SERIES" : "MOVIE";

    // Rating
    const rating = document.createElement("span");
    rating.className = "rating";
    rating.textContent = "★ " + (
        movie.rating !== undefined && movie.rating !== null
            ? movie.rating
            : "N/A"
    );

    posterWrap.append(poster, badge, rating);

    // Movie information
    const info = document.createElement("div");
    info.className = "movie-info";

    const title = document.createElement("h3");
    title.className = "movie-title";
    title.textContent = movie.title || "Untitled";

    const meta = document.createElement("p");
    meta.className = "movie-meta";
    meta.textContent =
        (movie.year || "Year unknown") +
        " · " +
        (movie.genre || "Genre unknown");

    info.append(title, meta);

    // Recommendation similarity score
    if (
        recommendationMode &&
        typeof movie.similarity === "number"
    ) {
        const score = document.createElement("p");
        score.className = "movie-meta";
        score.textContent =
            "Content similarity: " +
            (movie.similarity * 100).toFixed(1) +
            "%";

        info.appendChild(score);
    }

    card.append(posterWrap, info);

    // Click to find similar titles
    card.addEventListener("click", function () {
        openMovieDetails(movie);
    });

    // Keyboard accessibility
    card.addEventListener("keydown", function (event) {
        if (event.key === "Enter" || event.key === " ") {
            event.preventDefault();
            openMovieDetails(movie);
        }
    });

    return card;
}


// ============================================
// DISPLAY STATUS MESSAGES
// ============================================

function showMessage(message) {
    popularGrid.replaceChildren();

    const note = document.createElement("p");
    note.className = "empty-message";
    note.textContent = message;

    popularGrid.appendChild(note);

    if (emptyState) {
        emptyState.hidden = true;
    }
}


// ============================================
// RENDER POPULAR TITLES
// ============================================

function renderPopular() {
    if (loading) {
        showMessage("Loading movies and shows...");
        return;
    }

    const source = searchResults !== null
        ? searchResults
        : movies;

    const query = activeQuery.trim().toLowerCase();

    const filtered = source.filter(function (movie) {
        const matchesType =
            activeType === "all" ||
            movie.type === activeType;

        const searchableText = [
            movie.title || "",
            movie.genre || "",
            ...(movie.genres || []),
            movie.tags || "",
            movie.overview || "",
            movie.year || ""
        ].join(" ").toLowerCase();

        const matchesQuery =
            searchResults !== null ||
            !query ||
            searchableText.includes(query);

        return matchesType && matchesQuery;
    });

    popularGrid.replaceChildren();

    filtered.forEach(function (movie, index) {
        const card = createMovieCard(movie);

        card.style.animationDelay =
            Math.min(index * 60, 300) + "ms";

        popularGrid.appendChild(card);
    });

    if (emptyState) {
        emptyState.hidden = filtered.length > 0;
    }

    if (filtered.length === 0) {
        showMessage(
            activeQuery
                ? 'No results found for "' + activeQuery +
                  '". Try another title or search term.'
                : "No titles found for this filter."
        );
    }
}


// ============================================
// RENDER NEW RELEASES
// ============================================

function renderReleases() {
    if (!releaseGrid) {
        return;
    }

    releaseGrid.replaceChildren();

    newReleases.forEach(function (movie, index) {
        const card = createMovieCard(movie, true);

        card.style.animationDelay =
            Math.min(index * 100, 500) + "ms";

        releaseGrid.appendChild(card);
    });
}




// ============================================
// FOR YOU — LIVE STARTER PICKS + QUICK DISCOVERY
// ============================================
function addForYouStyles() {
    if (document.getElementById("for-you-dynamic-styles")) return;
    const style = document.createElement("style");
    style.id = "for-you-dynamic-styles";
    style.textContent = `
      .for-you-live { margin-top: 26px; }
      .for-you-live .for-you-subtitle { color: var(--muted, #c8b7c0); margin: 0 0 16px; font-size: 13px; line-height: 1.6; }
      .for-you-live .for-you-label { color: var(--coral, #ff9aa5); font-size: 10px; font-weight: 800; letter-spacing: .14em; text-transform: uppercase; margin: 22px 0 12px; }
      .for-you-live .for-you-chips { display:flex; flex-wrap:wrap; gap:9px; }
      .for-you-live .for-you-chip { border:1px solid var(--border, rgba(255,255,255,.13)); background:var(--surface, rgba(255,255,255,.05)); color:var(--cream, #fff5e8); border-radius:999px; padding:10px 14px; cursor:pointer; font:600 12px Inter, sans-serif; transition:transform .18s ease, background .18s ease; }
      .for-you-live .for-you-chip:hover { transform:translateY(-2px); background:rgba(255,92,102,.15); }
      .for-you-live .for-you-movie-grid { display:grid; grid-template-columns:repeat(6,minmax(0,1fr)); gap:16px; }
      .for-you-live .for-you-movie-grid .movie-card { min-width:0; }
      .for-you-live .for-you-movie-grid .poster { width:100%; }
      .for-you-live .for-you-status { color:var(--muted, #c8b7c0); font-size:13px; }
      @media(max-width:1000px){ .for-you-live .for-you-movie-grid { grid-template-columns:repeat(3,minmax(0,1fr)); gap:14px; } }
      @media(max-width:560px){ .for-you-live .for-you-movie-grid { grid-template-columns:repeat(2,minmax(0,1fr)); gap:12px; } }
    `;
    document.head.appendChild(style);
}

function renderForYou(items) {
    const section = document.querySelector("#recommendations");
    if (!section) return;
    addForYouStyles();

    // Reuse the existing For You section, replacing the static explainer steps
    // with working discovery controls and TMDB-backed movie cards.
    let live = section.querySelector(".for-you-live");
    if (!live) {
        live = document.createElement("div");
        live.className = "for-you-live";
        const oldSteps = section.querySelector(".recommend-steps");
        if (oldSteps) oldSteps.replaceWith(live);
        else section.appendChild(live);
    }

    live.replaceChildren();
    const intro = document.createElement("p");
    intro.className = "for-you-subtitle";
    intro.textContent = "A few crowd-loved picks to get you started — then explore by mood or favourite star.";
    live.appendChild(intro);

    const moodLabel = document.createElement("p");
    moodLabel.className = "for-you-label";
    moodLabel.textContent = "What are you in the mood for?";
    live.appendChild(moodLabel);
    const moods = document.createElement("div");
    moods.className = "for-you-chips";
    [
      ["🥹 Make me cry", "I want to cry"],
      ["😂 Make me laugh", "funny movies"],
      ["✨ Something magical", "magical fantasy"],
      ["💗 Cozy romance", "romantic feel-good"],
      ["🦸 Superheroes", "superhero movies"],
      ["🧠 Mind-bending", "mind-bending thriller"]
    ].forEach(([label, query]) => {
      const button = document.createElement("button");
      button.type = "button";
      button.className = "for-you-chip";
      button.textContent = label;
      button.addEventListener("click", () => {
        if (searchInput) searchInput.value = query;
        runSearch(query);
        document.getElementById("popular")?.scrollIntoView({ behavior: "smooth", block: "start" });
      });
      moods.appendChild(button);
    });
    live.appendChild(moods);

    const actorLabel = document.createElement("p");
    actorLabel.className = "for-you-label";
    actorLabel.textContent = "Explore by favourite actor";
    live.appendChild(actorLabel);
    const actors = document.createElement("div");
    actors.className = "for-you-chips";
    ["Chris Evans", "Anne Hathaway", "Zendaya", "Robert Downey Jr."].forEach((actor) => {
      const button = document.createElement("button");
      button.type = "button";
      button.className = "for-you-chip";
      button.textContent = actor + " movies";
      button.addEventListener("click", () => {
        const query = actor + " movies";
        if (searchInput) searchInput.value = query;
        runSearch(query);
        document.getElementById("popular")?.scrollIntoView({ behavior: "smooth", block: "start" });
      });
      actors.appendChild(button);
    });
    live.appendChild(actors);

    const picksLabel = document.createElement("p");
    picksLabel.className = "for-you-label";
    picksLabel.textContent = "Picks to get you started";
    live.appendChild(picksLabel);

    const grid = document.createElement("div");
    grid.className = "for-you-movie-grid";
    const picks = (Array.isArray(items) ? items : []).slice(0, 6);
    if (!picks.length) {
      const status = document.createElement("p");
      status.className = "for-you-status";
      status.textContent = "Movie picks will appear here when TMDB data loads.";
      grid.appendChild(status);
    } else {
      picks.forEach((movie, index) => {
        const card = createMovieCard(movie);
        card.style.animationDelay = Math.min(index * 70, 350) + "ms";
        grid.appendChild(card);
      });
    }
    live.appendChild(grid);
}


// ============================================
// LOAD HOMEPAGE DATA
// ============================================

async function loadHomeData() {
    loading = true;
    renderPopular();

    try {
        const response = await fetch("/api/home");
        const data = await response.json();

        if (!response.ok) {
            throw new Error(
                data.error || "Could not load TMDB data."
            );
        }

        movies = data.popular || [];
        newReleases = data.releases || [];

        loading = false;

        renderPopular();
        renderReleases();
        renderForYou(movies);

    } catch (error) {
        loading = false;

        showMessage(
            "We couldn't load movies right now. Check your connection and TMDB API setup, then refresh."
        );

        console.error("Cinemoto home loading error:", error);
    }
}


// ============================================
// SEARCH MOVIES AND TV SHOWS
// ============================================

async function runSearch(query) {
    activeQuery = query.trim();
    searchResults = null;
    recommendationMode = false;

    if (popularHeading) {
        popularHeading.textContent = "Popular";
    }

    if (!activeQuery) {
        renderPopular();
        return;
    }

    showMessage("Searching TMDB...");

    try {
        const response = await fetch(
            "/api/search?q=" + encodeURIComponent(activeQuery)
        );

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Search failed.");
        }

        searchResults = data.results || [];
        renderPopular();

    } catch (error) {
        showMessage("Search couldn't load. Please try again.");

        console.error("Cinemoto search error:", error);
    }
}


// ============================================
// RECOMMEND SIMILAR TITLES
// ============================================

async function loadRecommendations(movie) {
    if (
        !movie.id ||
        (movie.type !== "movie" && movie.type !== "tv")
    ) {
        console.error("Movie ID or media type is missing.", movie);
        return;
    }

    recommendationMode = true;

    if (popularHeading) {
        popularHeading.textContent =
            "Because you chose " + movie.title;
    }

    showMessage(
        "Finding titles similar to " + movie.title + "..."
    );

    document.getElementById("popular").scrollIntoView({
        behavior: "smooth",
        block: "start"
    });

    try {
        const params = new URLSearchParams({
            id: String(movie.id),
            type: movie.type
        });

        const response = await fetch(
            "/api/recommendations?" + params.toString()
        );

        const data = await response.json();

        if (!response.ok) {
            throw new Error(
                data.error || "Recommendations failed."
            );
        }

        const results = data.results || [];

        popularGrid.replaceChildren();

        if (results.length === 0) {
            showMessage(
                "We couldn't find similar titles for " +
                movie.title +
                ". Try another movie."
            );
            return;
        }

        results.forEach(function (item, index) {
            const card = createMovieCard(item);

            card.style.animationDelay =
                Math.min(index * 60, 300) + "ms";

            popularGrid.appendChild(card);
        });

        if (emptyState) {
            emptyState.hidden = true;
        }

        if (popularHeading) {
            popularHeading.textContent =
                "Because you chose " + movie.title;
        }

    } catch (error) {
        showMessage(
            "Recommendations couldn't load. Please try again."
        );

        console.error("Cinemoto recommendation error:", error);
    }
}


// ============================================
// FILTER TABS
// ============================================

if (mediaFilters) {
    mediaFilters.addEventListener("click", function (event) {
        const button = event.target.closest("[data-type]");

        if (!button) {
            return;
        }

        activeType = button.dataset.type;
        recommendationMode = false;

        if (popularHeading) {
            popularHeading.textContent = "Popular";
        }

        document.querySelectorAll(".filter-tab").forEach(function (tab) {
            const selected = tab === button;

            tab.classList.toggle("selected", selected);
            tab.setAttribute("aria-pressed", String(selected));
        });

        renderPopular();
    });
}


// ============================================
// SEARCH FORM
// ============================================

if (searchForm && searchInput) {
    searchForm.addEventListener("submit", async function (event) {
        event.preventDefault();

        await runSearch(searchInput.value);

        document.getElementById("popular").scrollIntoView({
            behavior: "smooth",
            block: "start"
        });
    });
}


// ============================================
// MOOD AND CATEGORY BUTTONS
// ============================================

document.querySelectorAll("[data-query]").forEach(function (button) {
    button.addEventListener("click", async function () {
        const query = button.dataset.query;

        if (searchInput) {
            searchInput.value = query;
        }

        activeType = "all";

        document.querySelectorAll(".filter-tab").forEach(function (tab) {
            const selected = tab.dataset.type === "all";

            tab.classList.toggle("selected", selected);
            tab.setAttribute("aria-pressed", String(selected));
        });

        await runSearch(query);

        document.getElementById("popular").scrollIntoView({
            behavior: "smooth",
            block: "start"
        });
    });
});


// ============================================
// START CINEMOTO
// ============================================

loadHomeData();

// ============================================

// ============================================
// MOVIE DETAILS, VIEWER REVIEWS & SENTIMENT FILTERS
// ============================================

let currentDetailItem = null;
let currentReviewSentiment = "all";
let currentMovieReviews = [];

const movieModal = document.getElementById("movie-modal");
const modalLoading = document.getElementById("modal-loading");
const modalContent = document.getElementById("modal-content");

function modalText(id, value) {
    const node = document.getElementById(id);
    if (node) node.textContent = value == null || value === "" ? "Not available" : String(value);
}

function closeMovieModal() {
    if (!movieModal) return;
    movieModal.hidden = true;
    movieModal.setAttribute("aria-hidden", "true");
    document.body.style.overflow = "";
}

document.querySelectorAll("[data-close-modal]").forEach(function (node) {
    node.addEventListener("click", closeMovieModal);
});
document.addEventListener("keydown", function (event) {
    if (event.key === "Escape") closeMovieModal();
});

async function openMovieDetails(movie) {
    if (!movie || !movie.id || !["movie", "tv"].includes(movie.type)) return;
    currentDetailItem = movie;
    currentReviewSentiment = "all";
    currentMovieReviews = [];
    movieModal.hidden = false;
    movieModal.setAttribute("aria-hidden", "false");
    document.body.style.overflow = "hidden";
    modalLoading.hidden = false;
    modalContent.hidden = true;
    modalLoading.textContent = "Loading movie details and reviews…";
    document.getElementById("review-list").replaceChildren();
    document.getElementById("sentiment-summary").replaceChildren();
    document.getElementById("modal-similar-grid").replaceChildren();

    try {
        const response = await fetch("/api/details?" + new URLSearchParams({
            id: String(movie.id), type: movie.type
        }));
        const data = await response.json();
        if (!response.ok) throw new Error(data.error || "Could not load details.");

        modalLoading.hidden = true;
        modalContent.hidden = false;
        const details = data.details || {};
        const title = details.title || movie.title || "Untitled";
        modalText("modal-title", title);
        modalText("modal-type", movie.type === "tv" ? "TV SERIES" : "MOVIE");
        modalText("modal-meta", [
            details.release_date || details.first_air_date || movie.year || "",
            (details.genres || movie.genres || []).map(g => typeof g === "string" ? g : g.name).join(" · "),
            details.runtime ? details.runtime + " min" : (details.episode_run_time || []).length ? details.episode_run_time[0] + " min/episode" : ""
        ].filter(Boolean).join(" · "));
        modalText("modal-rating", "★ " + Number(details.vote_average || movie.rating || 0).toFixed(1) +
            " / 10 · " + Number(details.vote_count || 0).toLocaleString() + " votes");
        modalText("modal-overview", details.overview || movie.overview || "No synopsis is available.");
        modalText("modal-facts", [
            details.original_language ? "Language: " + details.original_language.toUpperCase() : "",
            details.status ? "Status: " + details.status : "",
            details.budget ? "Budget: $" + Number(details.budget).toLocaleString() : "",
            details.revenue ? "Revenue: $" + Number(details.revenue).toLocaleString() : ""
        ].filter(Boolean).join(" · ") || "Additional facts are unavailable.");

        const poster = document.getElementById("modal-poster");
        poster.src = details.poster || movie.poster || "";
        poster.alt = title + " poster";
        poster.onerror = function () { poster.onerror = null; poster.style.visibility = "hidden"; };
        poster.style.visibility = "visible";

        const trailer = document.getElementById("modal-trailer");
        if (details.trailer_url) {
            trailer.href = details.trailer_url;
            trailer.hidden = false;
        } else {
            trailer.hidden = true;
        }
        const cast = (details.cast || []).map(person => person.name + (person.character ? " as " + person.character : ""));
        modalText("modal-cast", cast.length ? cast.slice(0, 10).join(" · ") : "Cast information is unavailable.");

        currentMovieReviews = data.reviews || [];
        window.currentReviewSummary = data.review_summary || {};
        renderReviews(currentMovieReviews, currentReviewSentiment, window.currentReviewSummary);
        renderSimilarInModal(data.similar || []);
    } catch (error) {
        modalLoading.hidden = false;
        modalContent.hidden = true;
        modalLoading.textContent = error.message || "Could not load movie details. Please try again.";
        console.error("Cinemoto movie details error:", error);
    }
}

function renderReviews(reviews, sentiment, summary) {
    const list = document.getElementById("review-list");
    const summaryNode = document.getElementById("sentiment-summary");
    list.replaceChildren();
    summaryNode.replaceChildren();

    const counts = summary.counts || {positive: 0, negative: 0, neutral: 0};
    const total = summary.total ?? reviews.length;
    [
        ["All reviews", total],
        ["Positive", counts.positive || 0],
        ["Negative", counts.negative || 0]
    ].forEach(function (entry) {
        const box = document.createElement("div");
        box.className = "sentiment-stat";
        const number = document.createElement("strong");
        number.textContent = String(entry[1]);
        const label = document.createElement("span");
        label.textContent = entry[0];
        box.append(number, label);
        summaryNode.appendChild(box);
    });

    const filtered = sentiment === "all" ? reviews : reviews.filter(review => review.sentiment === sentiment);
    if (!filtered.length) {
        const empty = document.createElement("p");
        empty.className = "modal-empty";
        empty.textContent = reviews.length
            ? "No " + sentiment + " reviews were found among the reviews currently available."
            : "TMDB has no user reviews available for this title right now.";
        list.appendChild(empty);
        return;
    }

    filtered.forEach(function (review) {
        const card = document.createElement("article");
        card.className = "review-card";
        const head = document.createElement("div");
        head.className = "review-card-head";
        const title = document.createElement("h4");
        title.textContent = review.author || "Viewer review";
        const badge = document.createElement("span");
        badge.className = "review-badge " + (review.sentiment || "neutral");
        badge.textContent = (review.sentiment || "neutral").toUpperCase() +
            (review.sentiment_score !== undefined ? " · " + Number(review.sentiment_score).toFixed(2) : "");
        head.append(title, badge);
        const body = document.createElement("p");
        body.textContent = review.content || "";
        card.append(head, body);
        if (review.url) {
            const link = document.createElement("a");
            link.href = review.url;
            link.target = "_blank";
            link.rel = "noopener noreferrer";
            link.textContent = "Read original review ↗";
            card.appendChild(link);
        }
        list.appendChild(card);
    });
}

const reviewFilters = document.getElementById("review-filters");
if (reviewFilters) {
    reviewFilters.addEventListener("click", function (event) {
        const button = event.target.closest("[data-sentiment]");
        if (!button) return;
        currentReviewSentiment = button.dataset.sentiment;
        reviewFilters.querySelectorAll(".review-filter").forEach(function (item) {
            const selected = item === button;
            item.classList.toggle("selected", selected);
            item.setAttribute("aria-pressed", String(selected));
        });
        renderReviews(currentMovieReviews, currentReviewSentiment, window.currentReviewSummary || {});
    });
}

function renderSimilarInModal(items) {
    const grid = document.getElementById("modal-similar-grid");
    grid.replaceChildren();
    if (!items.length) {
        const note = document.createElement("p");
        note.className = "modal-empty";
        note.textContent = "No similar titles are available right now.";
        grid.appendChild(note);
        return;
    }
    items.slice(0, 5).forEach(function (movie) {
        const card = createMovieCard(movie, true);
        grid.appendChild(card);
    });
}
