import os
import requests
from urllib.parse import urlparse
from dotenv import load_dotenv


# Load .env from the backend folder
BASE_DIR = os.path.dirname(
    os.path.abspath(__file__)
)

ENV_PATH = os.path.join(
    BASE_DIR,
    ".env"
)

load_dotenv(
    ENV_PATH,
    override=True
)


NEWS_API_KEY = os.getenv(
    "NEWS_API_KEY"
)

NEWS_API_URL = (
    "https://newsapi.org/v2/everything"
)


def get_domain(url):

    parsed = urlparse(url)

    domain = parsed.netloc.lower()

    if domain.startswith("www."):
        domain = domain[4:]

    return domain


def search_related_articles(title, domain):

    if not NEWS_API_KEY:
        raise Exception(
            "NEWS_API_KEY is not configured."
        )

    if not title:
        return []

    headers = {
        "X-Api-Key": NEWS_API_KEY
    }

    params = {
        "q": title,
        "language": "en",
        "sortBy": "relevancy",
        "pageSize": 10
    }

    try:

        response = requests.get(
            NEWS_API_URL,
            headers=headers,
            params=params,
            timeout=15
        )

        response.raise_for_status()

        data = response.json()

    except requests.exceptions.RequestException as error:

        raise Exception(
            f"NewsAPI request failed: {error}"
        )

    if data.get("status") != "ok":

        raise Exception(
            data.get(
                "message",
                "NewsAPI returned an error."
            )
        )

    articles = data.get(
        "articles",
        []
    )

    results = []

    for article in articles:

        article_url = article.get(
            "url",
            ""
        )

        article_domain = get_domain(
            article_url
        )

        results.append({

            "source": article.get(
                "source",
                {}
            ).get(
                "name",
                "Unknown"
            ),

            "domain": article_domain,

            "title": article.get(
                "title",
                ""
            ),

            "description": article.get(
                "description",
                ""
            ),

            "url": article_url,

            "published_at": article.get(
                "publishedAt",
                ""
            ),

            "same_domain":
                article_domain == domain

        })

    return results


def calculate_source_alignment(
    original_domain,
    related_articles
):

    if not related_articles:

        return {
            "score": 0,
            "articles_found": 0,
            "other_sources": 0
        }

    other_sources = set()

    for article in related_articles:

        domain = article.get(
            "domain",
            ""
        )

        if domain and domain != original_domain:

            other_sources.add(domain)

    article_count = len(
        related_articles
    )

    source_count = len(
        other_sources
    )

    # --------------------------------
    # SCORE
    # --------------------------------

    if source_count >= 6:

        score = 100

    elif source_count >= 4:

        score = 90

    elif source_count >= 3:

        score = 80

    elif source_count >= 2:

        score = 70

    elif source_count >= 1:

        score = 55

    else:

        score = 30

    return {

        "score": score,

        "articles_found":
            article_count,

        "other_sources":
            source_count

    }