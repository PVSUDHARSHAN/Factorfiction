import re


# ============================================================
# CLICKBAIT INDICATORS
# ============================================================

CLICKBAIT_WORDS = [
    "shocking",
    "breaking",
    "you won't believe",
    "you will not believe",
    "secret",
    "amazing",
    "viral",
    "must see",
    "unbelievable",
    "exposed",
    "urgent",
    "revealed",
    "incredible",
    "mind blowing",
    "mind-blowing",
    "what happens next",
    "this will shock you",
    "you need to see",
    "gone wrong",
    "can't believe",
    "cannot believe",
    "this is crazy",
    "crazy result",
    "jaw dropping",
    "jaw-dropping"
]


# ============================================================
# CLICKBAIT DETECTION
# ============================================================

def calculate_clickbait(title):

    title = title or ""

    title_lower = title.lower()

    score = 0

    matched_words = []

    for word in CLICKBAIT_WORDS:

        if word in title_lower:

            score += 10

            matched_words.append(word)

    # ----------------------------------------
    # Excessive punctuation
    # ----------------------------------------

    exclamation_count = title.count("!")

    question_count = title.count("?")

    if exclamation_count >= 2:

        score += 10

    if question_count >= 2:

        score += 5

    # ----------------------------------------
    # ALL CAPS detection
    # ----------------------------------------

    letters = [
        char for char in title
        if char.isalpha()
    ]

    if len(letters) >= 10:

        uppercase_letters = [
            char for char in letters
            if char.isupper()
        ]

        uppercase_ratio = (
            len(uppercase_letters)
            / len(letters)
        )

        if uppercase_ratio >= 0.75:

            score += 10

    score = min(
        score,
        100
    )

    return score, matched_words


# ============================================================
# CLAIM EXTRACTION
# ============================================================

def extract_claims(text):

    text = text or ""

    sentences = re.split(
        r'(?<=[.!?])\s+',
        text
    )

    claims = []

    for sentence in sentences:

        sentence = sentence.strip()

        words = sentence.split()

        if len(words) >= 8:

            claims.append(sentence)

        if len(claims) >= 5:

            break

    return claims


# ============================================================
# CONTENT QUALITY
# ============================================================

def calculate_content_score(
    word_count,
    claims_count
):

    # ----------------------------------------
    # Word count component
    # ----------------------------------------

    if word_count >= 1200:

        length_score = 100

    elif word_count >= 800:

        length_score = 95

    elif word_count >= 500:

        length_score = 85

    elif word_count >= 300:

        length_score = 75

    elif word_count >= 200:

        length_score = 65

    elif word_count >= 100:

        length_score = 50

    else:

        length_score = 25

    # ----------------------------------------
    # Claim extraction component
    # ----------------------------------------

    if claims_count >= 5:

        claim_score = 100

    elif claims_count >= 3:

        claim_score = 80

    elif claims_count >= 1:

        claim_score = 60

    else:

        claim_score = 30

    # ----------------------------------------
    # Combined content score
    # ----------------------------------------

    score = (
        length_score * 0.70
        + claim_score * 0.30
    )

    return round(score)


# ============================================================
# METADATA QUALITY
# ============================================================

def calculate_metadata_score(article):

    score = 0

    # Title
    if article.get("title"):

        score += 25

    # Description
    if article.get("description"):

        score += 20

    # Author
    if article.get("author"):

        score += 20

    # Published date
    if article.get("published_date"):

        score += 20

    # Domain
    if article.get("domain"):

        score += 15

    return score


# ============================================================
# SOURCE CORROBORATION SCORE
# ============================================================

def calculate_source_score(
    source_verification
):

    if not source_verification:

        return {
            "score": 0,
            "articles_found": 0,
            "other_sources": 0
        }

    articles_found = source_verification.get(
        "articles_found",
        0
    )

    other_sources = source_verification.get(
        "other_sources",
        0
    )

    # ----------------------------------------
    # No external coverage
    # ----------------------------------------

    if other_sources == 0:

        score = 20

    # One independent source
    elif other_sources == 1:

        score = 50

    # Two independent sources
    elif other_sources == 2:

        score = 65

    # Three independent sources
    elif other_sources == 3:

        score = 75

    # Four independent sources
    elif other_sources == 4:

        score = 85

    # Five or more
    else:

        score = 100

    return {

        "score": score,

        "articles_found":
            articles_found,

        "other_sources":
            other_sources

    }


# ============================================================
# TRUST SCORE
# ============================================================

def calculate_trust_score(

    source_score,

    clickbait_probability,

    content_score,

    metadata_score,

    other_sources

):

    # --------------------------------------------------------
    # Clickbait probability is a negative factor.
    #
    # Convert:
    #
    # 0% clickbait  -> 100 safety
    # 100% clickbait -> 0 safety
    # --------------------------------------------------------

    clickbait_safety = (
        100 - clickbait_probability
    )

    # --------------------------------------------------------
    # COMPONENTS
    # --------------------------------------------------------

    source_component = (
        source_score * 0.40
    )

    clickbait_component = (
        clickbait_safety * 0.25
    )

    content_component = (
        content_score * 0.20
    )

    metadata_component = (
        metadata_score * 0.15
    )

    # --------------------------------------------------------
    # FINAL SCORE
    # --------------------------------------------------------

    trust_score = (

        source_component
        + clickbait_component
        + content_component
        + metadata_component

    )

    trust_score = round(
        trust_score
    )

    # Keep between 0 and 100

    trust_score = max(
        0,
        min(
            100,
            trust_score
        )
    )

    # --------------------------------------------------------
    # EVIDENCE CAP
    # --------------------------------------------------------
    #
    # If there are no independent sources,
    # don't allow the system to call the
    # article highly reliable.
    #
    # This is important because:
    #
    # "No evidence found"
    #
    # is NOT the same as:
    #
    # "Confirmed true"
    # --------------------------------------------------------

    if other_sources == 0:

        trust_score = min(
            trust_score,
            65
        )

    elif other_sources == 1:

        trust_score = min(
            trust_score,
            75
        )

    return trust_score


# ============================================================
# LABEL
# ============================================================

def get_label(trust_score):

    if trust_score >= 85:

        return "Highly Supported"

    elif trust_score >= 70:

        return "Likely Reliable"

    elif trust_score >= 50:

        return "Needs Verification"

    else:

        return "Potentially Misleading"


# ============================================================
# MAIN ANALYSIS
# ============================================================

def analyze_article(

    article,

    source_verification=None

):

    # --------------------------------------------------------
    # BASIC ARTICLE DATA
    # --------------------------------------------------------

    title = article.get(
        "title",
        ""
    )

    text = article.get(
        "text",
        ""
    )

    word_count = article.get(
        "word_count",
        0
    )

    # --------------------------------------------------------
    # CLICKBAIT
    # --------------------------------------------------------

    (
        clickbait_probability,
        matched_words
    ) = calculate_clickbait(
        title
    )

    # --------------------------------------------------------
    # CLAIMS
    # --------------------------------------------------------

    claims = extract_claims(
        text
    )

    # --------------------------------------------------------
    # CONTENT
    # --------------------------------------------------------

    content_score = calculate_content_score(

        word_count,

        len(claims)

    )

    # --------------------------------------------------------
    # METADATA
    # --------------------------------------------------------

    metadata_score = calculate_metadata_score(
        article
    )

    # --------------------------------------------------------
    # SOURCE VERIFICATION
    # --------------------------------------------------------

    source_data = calculate_source_score(
        source_verification
    )

    source_score = source_data[
        "score"
    ]

    articles_found = source_data[
        "articles_found"
    ]

    other_sources = source_data[
        "other_sources"
    ]

    # --------------------------------------------------------
    # TRUST SCORE
    # --------------------------------------------------------

    trust_score = calculate_trust_score(

        source_score,

        clickbait_probability,

        content_score,

        metadata_score,

        other_sources

    )

    # --------------------------------------------------------
    # LABEL
    # --------------------------------------------------------

    label = get_label(
        trust_score
    )

    # --------------------------------------------------------
    # SCORE BREAKDOWN
    # --------------------------------------------------------

    clickbait_safety = (
        100 - clickbait_probability
    )

    score_breakdown = {

        "source_component": round(
            source_score * 0.40
        ),

        "clickbait_component": round(
            clickbait_safety * 0.25
        ),

        "content_component": round(
            content_score * 0.20
        ),

        "metadata_component": round(
            metadata_score * 0.15
        )

    }

    # --------------------------------------------------------
    # REASONING
    # --------------------------------------------------------

    reasons = []

    # Source reasoning

    if other_sources >= 3:

        reasons.append(
            "The story is covered by "
            "multiple independent sources."
        )

    elif other_sources > 0:

        reasons.append(
            "The story has limited "
            "independent source coverage."
        )

    else:

        reasons.append(
            "No independent corroborating "
            "sources were found."
        )

    # Clickbait reasoning

    if clickbait_probability >= 50:

        reasons.append(
            "The headline contains several "
            "clickbait indicators."
        )

    elif clickbait_probability > 0:

        reasons.append(
            "The headline contains some "
            "clickbait indicators."
        )

    else:

        reasons.append(
            "No major clickbait indicators "
            "were detected in the headline."
        )

    # Content reasoning

    if content_score >= 80:

        reasons.append(
            "The article contains substantial "
            "textual content."
        )

    elif content_score >= 50:

        reasons.append(
            "The article contains a moderate "
            "amount of content."
        )

    else:

        reasons.append(
            "The article contains limited "
            "content."
        )

    # --------------------------------------------------------
    # RESULT
    # --------------------------------------------------------

    return {

        "trust_score":
            trust_score,

        "label":
            label,

        "clickbait_probability":
            clickbait_probability,

        "source_alignment":
            source_score,

        "content_score":
            content_score,

        "metadata_score":
            metadata_score,

        "claims":
            claims,

        "matched_clickbait_words":
            matched_words,

        "title":
            title,

        "description":
            article.get(
                "description",
                ""
            ),

        "author":
            article.get(
                "author",
                ""
            ),

        "published_date":
            article.get(
                "published_date",
                ""
            ),

        "domain":
            article.get(
                "domain",
                ""
            ),

        "word_count":
            word_count,

        "url":
            article.get(
                "url",
                ""
            ),

        "source_articles":
            articles_found,

        "other_sources":
            other_sources,

        "score_breakdown":
            score_breakdown,

        "reasons":
            reasons

    }