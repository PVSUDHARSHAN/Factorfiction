import re
from urllib.parse import urljoin, urlparse

import requests
import trafilatura
from bs4 import BeautifulSoup


# ============================================================
# CONFIGURATION
# ============================================================

REQUEST_TIMEOUT = 20

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/154.0.0.0 Safari/537.36"
    ),
    "Accept": (
        "text/html,application/xhtml+xml,"
        "application/xml;q=0.9,image/avif,image/webp,"
        "*/*;q=0.8"
    ),
    "Accept-Language": "en-US,en;q=0.9",
}


# ============================================================
# URL HELPERS
# ============================================================

def normalize_url(url):
    """
    Make sure the URL contains http:// or https://
    """

    if not url:
        return None

    url = url.strip()

    if not url:
        return None

    if not url.startswith(("http://", "https://")):
        url = "https://" + url

    return url


def get_website(url):
    """
    Extract clean domain name from URL.

    Example:
    https://www.indianexpress.com/article/...
    -> indianexpress.com
    """

    try:
        parsed = urlparse(url)

        domain = parsed.netloc.lower()

        if domain.startswith("www."):
            domain = domain[4:]

        return domain

    except Exception:
        return ""


# ============================================================
# TEXT HELPERS
# ============================================================

def clean_text(text):
    """
    Clean unnecessary whitespace from extracted text.
    """

    if not text:
        return ""

    text = re.sub(r"\s+", " ", text)

    return text.strip()


def count_words(text):
    """
    Count words in article text.
    """

    if not text:
        return 0

    return len(text.split())


# ============================================================
# TITLE EXTRACTION
# ============================================================

def extract_title(soup):
    """
    Extract article title.

    Priority:
    1. og:title
    2. twitter:title
    3. h1
    4. title tag
    """

    # Open Graph title
    og_title = soup.find(
        "meta",
        property="og:title"
    )

    if og_title and og_title.get("content"):
        return clean_text(og_title["content"])


    # Twitter title
    twitter_title = soup.find(
        "meta",
        attrs={"name": "twitter:title"}
    )

    if twitter_title and twitter_title.get("content"):
        return clean_text(twitter_title["content"])


    # Main heading
    h1 = soup.find("h1")

    if h1:
        title = clean_text(h1.get_text(" ", strip=True))

        if title:
            return title


    # HTML title
    if soup.title:
        title = clean_text(
            soup.title.get_text(" ", strip=True)
        )

        if title:
            return title


    return "Title not available"


# ============================================================
# DESCRIPTION EXTRACTION
# ============================================================

def extract_description(soup):
    """
    Extract article description.

    Priority:
    1. og:description
    2. meta description
    3. twitter description
    """

    og_description = soup.find(
        "meta",
        property="og:description"
    )

    if (
        og_description
        and og_description.get("content")
    ):
        return clean_text(
            og_description["content"]
        )


    meta_description = soup.find(
        "meta",
        attrs={"name": "description"}
    )

    if (
        meta_description
        and meta_description.get("content")
    ):
        return clean_text(
            meta_description["content"]
        )


    twitter_description = soup.find(
        "meta",
        attrs={"name": "twitter:description"}
    )

    if (
        twitter_description
        and twitter_description.get("content")
    ):
        return clean_text(
            twitter_description["content"]
        )


    return ""


# ============================================================
# AUTHOR EXTRACTION
# ============================================================

def extract_author(soup):
    """
    Extract article author.
    """

    # Standard meta author
    author_meta = soup.find(
        "meta",
        attrs={"name": "author"}
    )

    if author_meta and author_meta.get("content"):
        return clean_text(
            author_meta["content"]
        )


    # Open Graph article author
    article_author = soup.find(
        "meta",
        property="article:author"
    )

    if (
        article_author
        and article_author.get("content")
    ):
        return clean_text(
            article_author["content"]
        )


    # Common HTML author classes
    selectors = [
        '[rel="author"]',
        ".author",
        ".author-name",
        ".byline",
        ".by-line",
        ".article-author",
        ".story-author",
    ]

    for selector in selectors:

        element = soup.select_one(selector)

        if element:

            author = clean_text(
                element.get_text(" ", strip=True)
            )

            if author:
                return author


    return "Author not available"


# ============================================================
# DATE EXTRACTION
# ============================================================

def extract_published_date(soup):
    """
    Extract article publication date.
    """

    # Open Graph
    published = soup.find(
        "meta",
        property="article:published_time"
    )

    if published and published.get("content"):
        return clean_text(
            published["content"]
        )


    # Standard meta
    selectors = [
        "meta[name='date']",
        "meta[name='pubdate']",
        "meta[name='publish-date']",
        "meta[itemprop='datePublished']",
        "meta[property='datePublished']",
    ]

    for selector in selectors:

        element = soup.select_one(selector)

        if element:

            value = (
                element.get("content")
                or element.get("datetime")
            )

            if value:
                return clean_text(value)


    # HTML time element
    time_element = soup.find("time")

    if time_element:

        value = (
            time_element.get("datetime")
            or time_element.get_text(
                " ",
                strip=True
            )
        )

        if value:
            return clean_text(value)


    return "Publication date not available"


# ============================================================
# IMAGE EXTRACTION
# ============================================================

def extract_image(soup, base_url):
    """
    Extract the main article image.

    Priority:
    1. og:image
    2. twitter:image
    3. article image
    4. first large image
    """

    # --------------------------------------------------------
    # 1. Open Graph image
    # --------------------------------------------------------

    og_image = soup.find(
        "meta",
        property="og:image"
    )

    if og_image and og_image.get("content"):

        image_url = og_image["content"].strip()

        return urljoin(
            base_url,
            image_url
        )


    # --------------------------------------------------------
    # 2. Twitter image
    # --------------------------------------------------------

    twitter_image = soup.find(
        "meta",
        attrs={"name": "twitter:image"}
    )

    if (
        twitter_image
        and twitter_image.get("content")
    ):

        image_url = twitter_image["content"].strip()

        return urljoin(
            base_url,
            image_url
        )


    # --------------------------------------------------------
    # 3. Article image
    # --------------------------------------------------------

    article_selectors = [
        "article",
        ".article",
        ".article-body",
        ".article-content",
        ".story",
        ".story-content",
        ".post-content",
        "main",
    ]

    for selector in article_selectors:

        container = soup.select_one(selector)

        if not container:
            continue

        image = container.find("img")

        if not image:
            continue

        image_url = (
            image.get("src")
            or image.get("data-src")
            or image.get("data-lazy-src")
        )

        if image_url:

            return urljoin(
                base_url,
                image_url
            )


    # --------------------------------------------------------
    # 4. First useful image
    # --------------------------------------------------------

    images = soup.find_all("img")

    for image in images:

        image_url = (
            image.get("src")
            or image.get("data-src")
            or image.get("data-lazy-src")
        )

        if not image_url:
            continue

        # Ignore tiny icons/logos when dimensions exist
        width = image.get("width")
        height = image.get("height")

        try:

            if width and int(width) < 150:
                continue

            if height and int(height) < 100:
                continue

        except (ValueError, TypeError):
            pass

        return urljoin(
            base_url,
            image_url
        )


    return None


# ============================================================
# CONTENT WARNING
# ============================================================

def detect_content_warning(text):
    """
    Basic content warning detection.

    This is not a medical or safety classifier.
    It simply identifies potentially sensitive keywords.
    """

    if not text:
        return "None detected"

    text_lower = text.lower()

    warning_terms = [
        "violence",
        "murder",
        "death",
        "war",
        "terror",
        "attack",
        "graphic",
        "injured",
        "crime",
    ]

    found = []

    for term in warning_terms:

        if term in text_lower:
            found.append(term)

    if not found:
        return "None detected"

    unique_terms = list(
        dict.fromkeys(found)
    )

    return (
        "Potential sensitive content: "
        + ", ".join(unique_terms[:5])
    )


# ============================================================
# TRAFILATURA EXTRACTION
# ============================================================

def extract_main_text(html, url):
    """
    Use Trafilatura to extract the main article text.

    Returns clean text.
    """

    try:

        text = trafilatura.extract(
            html,
            include_comments=False,
            include_tables=False,
            include_links=False,
            include_images=False,
            favor_precision=True,
            url=url,
        )

        if text:
            return clean_text(text)

    except Exception as error:

        print(
            "Trafilatura extraction error:",
            error
        )

    return ""


# ============================================================
# FALLBACK TEXT EXTRACTION
# ============================================================

def fallback_text_extraction(soup):
    """
    Fallback extraction if Trafilatura cannot
    identify the article content.
    """

    # Remove unwanted elements
    for element in soup(
        [
            "script",
            "style",
            "noscript",
            "nav",
            "footer",
            "header",
            "aside",
            "form",
        ]
    ):
        element.decompose()


    # Try article containers
    selectors = [
        "article",
        ".article-content",
        ".article-body",
        ".story-content",
        ".story-body",
        ".post-content",
        "main",
    ]

    for selector in selectors:

        container = soup.select_one(selector)

        if not container:
            continue

        paragraphs = container.find_all("p")

        text_parts = []

        for paragraph in paragraphs:

            text = clean_text(
                paragraph.get_text(
                    " ",
                    strip=True
                )
            )

            if len(text) > 20:
                text_parts.append(text)

        if text_parts:

            return "\n\n".join(
                text_parts
            )


    # Final fallback
    paragraphs = soup.find_all("p")

    text_parts = []

    for paragraph in paragraphs:

        text = clean_text(
            paragraph.get_text(
                " ",
                strip=True
            )
        )

        if len(text) > 20:
            text_parts.append(text)


    return "\n\n".join(
        text_parts
    )


# ============================================================
# MAIN FUNCTION
# ============================================================

def extract_article(url):
    """
    Main article extraction function.

    This function is imported by app.py:

        from scraper import extract_article

    Returns a dictionary containing:
        title
        author
        published_date
        description
        text
        word_count
        content_warning
        image_url
        website
        url
    """

    # --------------------------------------------------------
    # Validate URL
    # --------------------------------------------------------

    url = normalize_url(url)

    if not url:
        raise ValueError(
            "A valid article URL is required."
        )


    # --------------------------------------------------------
    # Website
    # --------------------------------------------------------

    website = get_website(url)


    # --------------------------------------------------------
    # Download webpage
    # --------------------------------------------------------

    try:

        response = requests.get(
            url,
            headers=HEADERS,
            timeout=REQUEST_TIMEOUT,
            allow_redirects=True,
        )

        response.raise_for_status()

    except requests.RequestException as error:

        raise RuntimeError(
            f"Unable to access the article URL: {error}"
        )


    # --------------------------------------------------------
    # Parse HTML
    # --------------------------------------------------------

    html = response.text

    soup = BeautifulSoup(
        html,
        "html.parser"
    )


    # --------------------------------------------------------
    # Extract metadata
    # --------------------------------------------------------

    title = extract_title(soup)

    author = extract_author(soup)

    published_date = extract_published_date(
        soup
    )

    description = extract_description(
        soup
    )


    # --------------------------------------------------------
    # Extract image
    # --------------------------------------------------------

    image_url = extract_image(
        soup,
        response.url
    )


    # --------------------------------------------------------
    # Extract article text
    # --------------------------------------------------------

    text = extract_main_text(
        html,
        response.url
    )


    # --------------------------------------------------------
    # Fallback if Trafilatura fails
    # --------------------------------------------------------

    if not text or len(text) < 100:

        text = fallback_text_extraction(
            soup
        )


    text = clean_text(text)


    # --------------------------------------------------------
    # Word count
    # --------------------------------------------------------

    word_count = count_words(
        text
    )


    # --------------------------------------------------------
    # Content warning
    # --------------------------------------------------------

    content_warning = detect_content_warning(
        text
    )


    # --------------------------------------------------------
    # Build result
    # --------------------------------------------------------

    article = {
        "url": response.url,

        "website": website,

        "title": title,

        "author": author,

        "published_date": published_date,

        "description": description,

        "text": text,

        "word_count": word_count,

        "content_warning": content_warning,

        "image_url": image_url,
    }


    # --------------------------------------------------------
    # Debug information
    # --------------------------------------------------------

    print("\n" + "=" * 60)
    print("ARTICLE EXTRACTION")
    print("=" * 60)

    print("URL:", article["url"])

    print("Website:", article["website"])

    print("Title:", article["title"])

    print("Author:", article["author"])

    print(
        "Published:",
        article["published_date"]
    )

    print(
        "Word Count:",
        article["word_count"]
    )

    print(
        "Image:",
        article["image_url"]
    )

    print("=" * 60 + "\n")


    return article