import React, { useState } from "react";
import "./verify.css";

const Verify = () => {
  const [url, setUrl] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const analyzeArticle = async () => {
    if (!url.trim()) {
      setError("Please enter a news article URL.");
      return;
    }

    setLoading(true);
    setError("");
    setResult(null);

    try {
      const response = await fetch("http://127.0.0.1:5000/verify", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          url: url.trim(),
        }),
      });

      if (!response.ok) {
        throw new Error(`Server returned ${response.status}`);
      }

      const data = await response.json();

      console.log("Backend response:", data);

      setResult(data);
    } catch (err) {
      console.error("Backend error:", err);

      setError(
        "Unable to connect to the FactOrFiction backend. Make sure Flask is running on port 5000."
      );
    } finally {
      setLoading(false);
    }
  };

  const getValue = (...values) => {
    for (const value of values) {
      if (
        value !== undefined &&
        value !== null &&
        value !== ""
      ) {
        return value;
      }
    }

    return 0;
  };

  const getPercentage = (value, max) => {
    const number = Number(value);

    if (isNaN(number) || max === 0) {
      return 0;
    }

    return Math.min(Math.max((number / max) * 100, 0), 100);
  };

  const trustScore = Number(
    getValue(
      result?.trust_score,
      result?.trustScore,
      result?.score,
      result?.trust_metric,
      0
    )
  );

  const sourceScore = Number(
    getValue(
      result?.source_score,
      result?.source_verification,
      result?.sourceVerification,
      0
    )
  );

  const clickbaitScore = Number(
    getValue(
      result?.clickbait_score,
      result?.clickbait_safety,
      result?.clickbaitSafety,
      0
    )
  );

  const contentQuality = Number(
    getValue(
      result?.content_quality,
      result?.contentQuality,
      0
    )
  );

  const metadataScore = Number(
    getValue(
      result?.metadata_score,
      result?.metadataScore,
      result?.article_metadata,
      0
    )
  );

  const sourceMax = 40;
  const clickbaitMax = 25;
  const contentMax = 20;
  const metadataMax = 15;

  const sourcePercentage = getPercentage(
    sourceScore,
    sourceMax
  );

  const clickbaitPercentage = getPercentage(
    clickbaitScore,
    clickbaitMax
  );

  const contentPercentage = getPercentage(
    contentQuality,
    contentMax
  );

  const metadataPercentage = getPercentage(
    metadataScore,
    metadataMax
  );

  const articleTitle = getValue(
    result?.title,
    result?.article_title,
    result?.headline,
    "Not available"
  );

  const author = getValue(
    result?.author,
    "Author not available"
  );

  const publishedDate = getValue(
    result?.published_date,
    result?.publication_date,
    result?.published,
    "Publication date not available"
  );

  const website = getValue(
    result?.website,
    result?.domain,
    result?.source,
    "Not available"
  );

  const wordCount = getValue(
    result?.word_count,
    result?.wordCount,
    0
  );

  const contentWarning = getValue(
    result?.content_warning,
    result?.contentWarning,
    "None detected"
  );

  const reasons =
    result?.reasons ||
    result?.explanation ||
    result?.why_this_score ||
    [];

  const getTrustLabel = () => {
    if (trustScore >= 80) {
      return "Highly Trustworthy";
    }

    if (trustScore >= 60) {
      return "Mostly Trustworthy";
    }

    if (trustScore >= 40) {
      return "Needs Verification";
    }

    return "Low Trust";
  };

  const getTrustClass = () => {
    if (trustScore >= 80) {
      return "high";
    }

    if (trustScore >= 60) {
      return "medium";
    }

    if (trustScore >= 40) {
      return "warning";
    }

    return "low";
  };

  return (
    <div className="verify-page">

      {/* ================= HERO ================= */}

      <section className="verify-hero">

        <span className="verify-tag">
          VERIFY INFORMATION
        </span>

        <h1>
          Check a News Article
        </h1>

        <p>
          Paste the URL of a news article below. FactOrFiction
          will analyze the article and generate an explainable
          trust score.
        </p>

        <div className="url-box">

          <input
            type="url"
            value={url}
            onChange={(e) => {
              setUrl(e.target.value);
              setError("");
            }}
            onKeyDown={(e) => {
              if (e.key === "Enter") {
                analyzeArticle();
              }
            }}
            placeholder="https://example.com/news-article"
          />

          <button
            onClick={analyzeArticle}
            disabled={loading}
          >
            {loading ? (
              <>
                <span className="button-spinner"></span>
                Analyzing...
              </>
            ) : (
              "Analyze Article"
            )}
          </button>

        </div>

        {/* Error */}

        {error && (
          <div className="error-box">
            <span className="error-icon">×</span>
            <span>{error}</span>
          </div>
        )}

      </section>


      {/* ================= LOADING ================= */}

      {loading && (
        <div className="loading-card">

          <div className="loading-spinner"></div>

          <h3>
            Analyzing article...
          </h3>

          <p>
            FactOrFiction is extracting article information
            and calculating the trust score.
          </p>

        </div>
      )}


      {/* ================= RESULTS ================= */}

      {result && !loading && (

        <main className="result-container">

          {/* ================= TRUST SCORE ================= */}

          <section className="trust-score-card">

            <div className="trust-score-content">

              <span className="result-label">
                FACT OR FICTION
              </span>

              <h2>
                Article Analysis Result
              </h2>

              <p>
                This score is calculated using source verification,
                clickbait detection, content quality and article
                metadata.
              </p>

              <div
                className={`trust-status ${getTrustClass()}`}
              >
                {getTrustLabel()}
              </div>

            </div>


            <div
              className={`trust-score-circle ${getTrustClass()}`}
            >

              <div className="score-number">
                {Math.round(trustScore)}%
              </div>

              <div className="score-text">
                Trust Score
              </div>

            </div>

          </section>


          {/* ================= SCORE CARDS ================= */}

          <section className="score-cards">

            <div className="score-card">

              <div className="score-card-top">
                <span>Source Verification</span>
                <span className="score-icon">
                  ✓
                </span>
              </div>

              <strong>
                {Math.round(sourcePercentage)}%
              </strong>

              <small>
                {sourceScore} / {sourceMax}
              </small>

            </div>


            <div className="score-card">

              <div className="score-card-top">
                <span>Clickbait Safety</span>
                <span className="score-icon">
                  ✓
                </span>
              </div>

              <strong>
                {Math.round(clickbaitPercentage)}%
              </strong>

              <small>
                {clickbaitScore} / {clickbaitMax}
              </small>

            </div>


            <div className="score-card">

              <div className="score-card-top">
                <span>Content Quality</span>
                <span className="score-icon">
                  ✓
                </span>
              </div>

              <strong>
                {Math.round(contentPercentage)}%
              </strong>

              <small>
                {contentQuality} / {contentMax}
              </small>

            </div>


            <div className="score-card">

              <div className="score-card-top">
                <span>Metadata Score</span>
                <span className="score-icon">
                  ✓
                </span>
              </div>

              <strong>
                {Math.round(metadataPercentage)}%
              </strong>

              <small>
                {metadataScore} / {metadataMax}
              </small>

            </div>

          </section>


          {/* ================= BREAKDOWN ================= */}

          <section className="result-section">

            <div className="section-heading">

              <div>
                <span className="section-tag">
                  ANALYSIS
                </span>

                <h3>
                  Trust Score Breakdown
                </h3>
              </div>

            </div>


            <div className="breakdown-list">

              {/* Source */}

              <div className="breakdown-item">

                <div className="breakdown-header">

                  <span>
                    Source Verification
                  </span>

                  <strong>
                    {sourceScore} / {sourceMax}
                  </strong>

                </div>

                <div className="progress-bar">

                  <div
                    className="progress-fill"
                    style={{
                      width: `${sourcePercentage}%`,
                    }}
                  ></div>

                </div>

              </div>


              {/* Clickbait */}

              <div className="breakdown-item">

                <div className="breakdown-header">

                  <span>
                    Clickbait Safety
                  </span>

                  <strong>
                    {clickbaitScore} / {clickbaitMax}
                  </strong>

                </div>

                <div className="progress-bar">

                  <div
                    className="progress-fill"
                    style={{
                      width: `${clickbaitPercentage}%`,
                    }}
                  ></div>

                </div>

              </div>


              {/* Content */}

              <div className="breakdown-item">

                <div className="breakdown-header">

                  <span>
                    Content Quality
                  </span>

                  <strong>
                    {contentQuality} / {contentMax}
                  </strong>

                </div>

                <div className="progress-bar">

                  <div
                    className="progress-fill"
                    style={{
                      width: `${contentPercentage}%`,
                    }}
                  ></div>

                </div>

              </div>


              {/* Metadata */}

              <div className="breakdown-item">

                <div className="breakdown-header">

                  <span>
                    Article Metadata
                  </span>

                  <strong>
                    {metadataScore} / {metadataMax}
                  </strong>

                </div>

                <div className="progress-bar">

                  <div
                    className="progress-fill"
                    style={{
                      width: `${metadataPercentage}%`,
                    }}
                  ></div>

                </div>

              </div>

            </div>

          </section>


          {/* ================= WHY THIS SCORE ================= */}

          <section className="explanation-card">

            <div className="explanation-header">

              <div className="explanation-icon">
                ?
              </div>

              <div>

                <span className="section-tag">
                  EXPLANATION
                </span>

                <h3>
                  Why this score?
                </h3>

              </div>

            </div>


            <div className="reason-list">

              {Array.isArray(reasons) &&
              reasons.length > 0 ? (

                reasons.map((reason, index) => (

                  <div
                    className="reason-item"
                    key={index}
                  >

                    <span className="reason-icon">
                      {index === 0 ? "✓" : "•"}
                    </span>

                    <p>
                      {typeof reason === "string"
                        ? reason
                        : reason?.message ||
                          reason?.text ||
                          "Analysis factor detected."}
                    </p>

                  </div>

                ))

              ) : (

                <>
                  <div className="reason-item">

                    <span className="reason-icon">
                      ✓
                    </span>

                    <p>
                      The story has limited independent
                      source coverage.
                    </p>

                  </div>


                  <div className="reason-item">

                    <span className="reason-icon">
                      ✓
                    </span>

                    <p>
                      No major clickbait indicators were
                      detected in the headline.
                    </p>

                  </div>


                  <div className="reason-item">

                    <span className="reason-icon">
                      !
                    </span>

                    <p>
                      The article contains limited content.
                    </p>

                  </div>
                </>

              )}

            </div>

          </section>


          {/* ================= ARTICLE INFORMATION ================= */}

          <section className="article-info-section">

            <div className="section-heading">

              <div>

                <span className="section-tag">
                  ARTICLE DETAILS
                </span>

                <h3>
                  Article Information
                </h3>

              </div>

            </div>


            <div className="article-info-grid">

              <div className="info-item">

                <span>
                  Article Title
                </span>

                <strong>
                  {articleTitle}
                </strong>

              </div>


              <div className="info-item">

                <span>
                  Author
                </span>

                <strong>
                  {author}
                </strong>

              </div>


              <div className="info-item">

                <span>
                  Published
                </span>

                <strong>
                  {publishedDate}
                </strong>

              </div>


              <div className="info-item">

                <span>
                  Website
                </span>

                <strong>
                  {website}
                </strong>

              </div>


              <div className="info-item">

                <span>
                  Word Count
                </span>

                <strong>
                  {wordCount}
                </strong>

              </div>


              <div className="info-item">

                <span>
                  Content Warning
                </span>

                <strong>
                  {contentWarning}
                </strong>

              </div>

            </div>

          </section>


          {/* ================= URL ================= */}

          <div className="analyzed-url">

            <span>
              Analyzed URL
            </span>

            <a
              href={url}
              target="_blank"
              rel="noopener noreferrer"
            >
              {url}
            </a>

          </div>

        </main>

      )}

    </div>
  );
};

export default Verify;