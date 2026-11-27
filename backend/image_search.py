import os
import re
import requests

from PIL import Image
import pytesseract
from rapidfuzz import fuzz


# ============================================================
# TESSERACT
# ============================================================

TESSERACT_PATH = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

if os.path.exists(TESSERACT_PATH):
    pytesseract.pytesseract.tesseract_cmd = TESSERACT_PATH


# ============================================================
# CONFIG
# ============================================================

NEWS_API_URL = "https://newsapi.org/v2/everything"


# ============================================================
# TEXT CLEANING
# ============================================================

def clean_text(text):
    if not text:
        return ""

    text = re.sub(r"\s+", " ", text)

    return text.strip()


# ============================================================
# OCR
# ============================================================

def extract_text_from_image(image_path):
    """
    Extract text from uploaded news screenshot.
    """

    try:

        image = Image.open(image_path)

        image = image.convert("RGB")

        # Resize small images for better OCR
        width, height = image.size

        if width < 1200:

            scale = 1200 / width

            image = image.resize(
                (
                    int(width * scale),
                    int(height * scale)
                )
            )

        text = pytesseract.image_to_string(
            image,
            config="--psm 6"
        )

        return text.strip()

    except Exception as error:

        print("OCR ERROR:", error)

        return ""


# ============================================================
# EXTRACT USEFUL SEARCH TEXT
# ============================================================

def extract_headline(text):
    """
    Try to identify the most useful headline
    from OCR output.
    """

    if not text:
        return ""

    lines = [
        line.strip()
        for line in text.splitlines()
        if line.strip()
    ]

    candidates = []

    for line in lines:

        words = line.split()

        # Ignore extremely short/long lines
        if 5 <= len(words) <= 25:

            # Ignore obvious UI/navigation text
            lower = line.lower()

            ignored = [
                "subscribe",
                "login",
                "sign in",
                "follow us",
                "advertisement",
                "read more",
                "share",
                "menu",
            ]

            if any(
                item in lower
                for item in ignored
            ):
                continue

            candidates.append(line)


    if candidates:

        # Longest reasonable line is
        # often the headline.
        return max(
            candidates,
            key=len
        )


    words = text.split()

    return " ".join(
        words[:30]
    )


# ============================================================
# SEARCH QUERY
# ============================================================

def create_search_query(text):
    """
    Create a reasonable NewsAPI query.
    """

    headline = extract_headline(text)

    if headline:

        return clean_text(headline)[:250]

    return clean_text(text)[:250]


# ============================================================
# NEWSAPI
# ============================================================

def search_news(query):
    """
    Search NewsAPI for matching news.
    """

    api_key = os.getenv("NEWS_API_KEY")

    if not api_key:

        raise RuntimeError(
            "NEWS_API_KEY is missing in backend/.env"
        )


    params = {
        "q": query,
        "apiKey": api_key,
        "language": "en",
        "sortBy": "relevancy",
        "pageSize": 10,
    }


    try:

        response = requests.get(
            NEWS_API_URL,
            params=params,
            timeout=20
        )

        response.raise_for_status()

        data = response.json()

        if data.get("status") != "ok":

            print(
                "NewsAPI response:",
                data
            )

            return []


        return data.get(
            "articles",
            []
        )


    except requests.RequestException as error:

        print(
            "NEWS API ERROR:",
            error
        )

        return []


# ============================================================
# TEXT SIMILARITY
# ============================================================

def calculate_similarity(
    detected_headline,
    article_title
):
    """
    Compare OCR headline with NewsAPI headline.
    """

    if not detected_headline:
        return 0

    if not article_title:
        return 0

    score = fuzz.token_set_ratio(
        detected_headline.lower(),
        article_title.lower()
    )

    return round(score)


# ============================================================
# SOURCE REPUTATION
# ============================================================

def source_reputation(source_name):
    """
    Simple source reputation score.

    This is only a project heuristic,
    not an objective ranking of news organizations.
    """

    if not source_name:
        return 50

    source = source_name.lower()

    trusted_sources = [
        "reuters",
        "bbc",
        "associated press",
        "the hindu",
        "indian express",
        "hindustan times",
        "times of india",
        "the indian express",
        "ndtv",
        "the guardian",
        "cnn",
        "abc news",
        "cbs news",
        "nbc news",
        "npr",
    ]

    for trusted in trusted_sources:

        if trusted in source:

            return 90

    return 60


# ============================================================
# FORMAT ARTICLE
# ============================================================

def format_article(
    article,
    detected_headline
):

    title = (
        article.get("title")
        or "Title unavailable"
    )

    description = (
        article.get("description")
        or ""
    )

    source_data = article.get(
        "source"
    ) or {}

    source = (
        source_data.get("name")
        or "Unknown source"
    )

    url = (
        article.get("url")
        or ""
    )

    image_url = (
        article.get("urlToImage")
        or ""
    )

    published_at = (
        article.get("publishedAt")
        or ""
    )

    author = (
        article.get("author")
        or "Author unavailable"
    )


    similarity = calculate_similarity(
        detected_headline,
        title
    )


    reputation = source_reputation(
        source
    )


    return {

        "title": title,

        "description": description,

        "source": source,

        "url": url,

        "image_url": image_url,

        "published_at": published_at,

        "author": author,

        "similarity": similarity,

        "source_reputation": reputation,
    }


# ============================================================
# TRUST SCORE
# ============================================================

def calculate_image_trust_score(
    detected_headline,
    articles
):
    """
    Calculate a simple image verification score.

    Factors:
      - Matching source coverage
      - Headline similarity
      - Source reputation
    """

    if not articles:

        return {
            "trust_score": 20,
            "label": "Unable to verify",
            "source_score": 0,
            "matching_sources": 0,
            "headline_match": 0,
            "explanation": [
                "No matching news sources were found.",
                "The uploaded image could not be independently verified.",
            ],
        }


    # --------------------------------------------------------
    # Similarity
    # --------------------------------------------------------

    similarities = [
        article["similarity"]
        for article in articles
        if article["similarity"] > 0
    ]


    if similarities:

        best_similarity = max(
            similarities
        )

        average_similarity = sum(
            similarities
        ) / len(similarities)

    else:

        best_similarity = 0

        average_similarity = 0


    # --------------------------------------------------------
    # Matching sources
    # --------------------------------------------------------

    strong_matches = [
        article
        for article in articles
        if article["similarity"] >= 65
    ]


    unique_sources = set()

    for article in strong_matches:

        unique_sources.add(
            article["source"]
        )


    source_count = len(
        unique_sources
    )


    # --------------------------------------------------------
    # Source coverage score: 0-40
    # --------------------------------------------------------

    if source_count >= 5:

        source_score = 40

    elif source_count == 4:

        source_score = 35

    elif source_count == 3:

        source_score = 30

    elif source_count == 2:

        source_score = 22

    elif source_count == 1:

        source_score = 14

    else:

        source_score = 5


    # --------------------------------------------------------
    # Headline score: 0-35
    # --------------------------------------------------------

    headline_score = round(
        (best_similarity / 100) * 35
    )


    # --------------------------------------------------------
    # Reputation score: 0-25
    # --------------------------------------------------------

    if strong_matches:

        reputation_average = sum(
            article["source_reputation"]
            for article in strong_matches
        ) / len(strong_matches)

    else:

        reputation_average = 40


    reputation_score = round(
        (reputation_average / 100) * 25
    )


    # --------------------------------------------------------
    # Final score
    # --------------------------------------------------------

    trust_score = (
        source_score
        + headline_score
        + reputation_score
    )


    trust_score = max(
        0,
        min(
            100,
            trust_score
        )
    )


    # --------------------------------------------------------
    # Label
    # --------------------------------------------------------

    if trust_score >= 80:

        label = "Highly Trustworthy"

    elif trust_score >= 65:

        label = "Mostly Trustworthy"

    elif trust_score >= 45:

        label = "Needs Verification"

    else:

        label = "Low Confidence"


    # --------------------------------------------------------
    # Explanation
    # --------------------------------------------------------

    explanation = []


    if source_count >= 3:

        explanation.append(
            f"The story was found across "
            f"{source_count} independent sources."
        )

    elif source_count == 2:

        explanation.append(
            "The story was found in two "
            "matching sources."
        )

    elif source_count == 1:

        explanation.append(
            "Only one matching source was found."
        )

    else:

        explanation.append(
            "No strong independent source "
            "coverage was found."
        )


    if best_similarity >= 80:

        explanation.append(
            "The detected headline closely "
            "matches published news coverage."
        )

    elif best_similarity >= 60:

        explanation.append(
            "The detected headline has a "
            "moderate match with published coverage."
        )

    else:

        explanation.append(
            "The detected headline has limited "
            "similarity to the search results."
        )


    if reputation_average >= 80:

        explanation.append(
            "Several matching results come from "
            "established news sources."
        )

    else:

        explanation.append(
            "Source reputation should be considered "
            "along with the other verification signals."
        )


    return {

        "trust_score": trust_score,

        "label": label,

        "source_score": source_score,

        "headline_score": headline_score,

        "reputation_score": reputation_score,

        "matching_sources": source_count,

        "headline_match": round(
            best_similarity
        ),

        "explanation": explanation,
    }


# ============================================================
# MAIN FUNCTION
# ============================================================

def search_news_from_image(
    image_path
):
    """
    Complete image verification pipeline.

    Image
      ↓
    OCR
      ↓
    Headline
      ↓
    NewsAPI
      ↓
    Similarity
      ↓
    Trust Score
    """

    # --------------------------------------------------------
    # OCR
    # --------------------------------------------------------

    extracted_text = (
        extract_text_from_image(
            image_path
        )
    )


    if not extracted_text:

        return {

            "success": False,

            "message": (
                "No readable text was detected "
                "in the uploaded image."
            ),

            "extracted_text": "",

            "headline": "",

            "articles": [],

        }


    # --------------------------------------------------------
    # Headline
    # --------------------------------------------------------

    headline = extract_headline(
        extracted_text
    )


    if not headline:

        return {

            "success": False,

            "message": (
                "Could not identify a useful "
                "headline from the image."
            ),

            "extracted_text": extracted_text,

            "headline": "",

            "articles": [],
        }


    # --------------------------------------------------------
    # Search
    # --------------------------------------------------------

    query = create_search_query(
        extracted_text
    )


    articles_raw = search_news(
        query
    )


    # --------------------------------------------------------
    # Format
    # --------------------------------------------------------

    articles = []

    for article in articles_raw:

        formatted = format_article(
            article,
            headline
        )

        articles.append(
            formatted
        )


    # --------------------------------------------------------
    # Sort by similarity
    # --------------------------------------------------------

    articles.sort(
        key=lambda article:
        article["similarity"],
        reverse=True
    )


    # --------------------------------------------------------
    # Trust Score
    # --------------------------------------------------------

    score = calculate_image_trust_score(
        headline,
        articles
    )


    # --------------------------------------------------------
    # Final response
    # --------------------------------------------------------

    return {

        "success": True,

        "extracted_text":
            extracted_text,

        "headline":
            headline,

        "search_query":
            query,

        "articles":
            articles,

        "result_count":
            len(articles),

        "trust_score":
            score["trust_score"],

        "label":
            score["label"],

        "source_score":
            score["source_score"],

        "headline_score":
            score["headline_score"],

        "reputation_score":
            score["reputation_score"],

        "matching_sources":
            score["matching_sources"],

        "headline_match":
            score["headline_match"],

        "explanation":
            score["explanation"],
    }