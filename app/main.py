from fastapi import FastAPI, Query
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
import os
import random
import requests
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="Movie Recommendation API")
app.mount("/static", StaticFiles(directory="app/static"), name="static")

OMDB_API_KEY = os.getenv("OMDB_API_KEY")
OMDB_URL = "http://www.omdbapi.com/"
MAX_DETAILS = 6

@app.get("/", response_class=HTMLResponse)
def home():
    with open("app/templates/index.html", "r", encoding="utf-8") as f:
        return f.read()


def fetch_search(query: str, year: str | None):
    params = {"apikey": OMDB_API_KEY, "s": query, "type": "movie"}
    if year:
        params["y"] = year
    resp = requests.get(OMDB_URL, params=params, timeout=10)
    return resp.json()


def fetch_details(imdb_id: str):
    params = {"apikey": OMDB_API_KEY, "i": imdb_id, "plot": "short"}
    resp = requests.get(OMDB_URL, params=params, timeout=10)
    return resp.json()


@app.get("/api/recommend")
def recommend(query: str = Query(..., min_length=1, max_length=100)):
    if not OMDB_API_KEY:
        return {"error": "Missing OMDB_API_KEY. Set it in your environment or .env file."}

    data = fetch_search(query, None)

    if data.get("Response") == "False":
        return {"error": data.get("Error", "No results")}

    results = []
    for item in data.get("Search", [])[:5]:
        results.append(
            {
                "title": item.get("Title"),
                "year": item.get("Year"),
                "imdb_id": item.get("imdbID"),
                "poster": item.get("Poster"),
            }
        )

    return {"query": query, "results": results}


@app.get("/api/recommendations")
def recommendations(
    query: str = Query(..., min_length=1, max_length=100),
    year: str | None = Query(None, min_length=4, max_length=4),
    min_rating: float | None = Query(None, ge=0.0, le=10.0),
    genre: str | None = Query(None, min_length=1, max_length=50),
    random_pick: bool = False,
):
    if not OMDB_API_KEY:
        return {"error": "Missing OMDB_API_KEY. Set it in your environment or .env file."}

    data = fetch_search(query, year)
    if data.get("Response") == "False":
        return {"error": data.get("Error", "No results")}

    details = []
    for item in data.get("Search", [])[:MAX_DETAILS]:
        detail = fetch_details(item.get("imdbID", ""))
        if detail.get("Response") == "False":
            continue

        rating = detail.get("imdbRating")
        try:
            rating_value = float(rating) if rating and rating != "N/A" else None
        except ValueError:
            rating_value = None

        movie = {
            "title": detail.get("Title"),
            "year": detail.get("Year"),
            "imdb_id": detail.get("imdbID"),
            "poster": detail.get("Poster"),
            "genre": detail.get("Genre"),
            "rating": rating_value,
            "plot": detail.get("Plot"),
            "runtime": detail.get("Runtime"),
        }
        details.append(movie)

    if min_rating is not None:
        details = [m for m in details if m.get("rating") is not None and m["rating"] >= min_rating]

    if genre:
        g = genre.lower()
        details = [m for m in details if m.get("genre") and g in m["genre"].lower()]

    if random_pick and details:
        return {"query": query, "result": random.choice(details)}

    return {"query": query, "results": details}
