function HowItWorks() {

  return (

    <section className="info-page">

      <p className="tag">
        OUR PROCESS
      </p>

      <h1>
        How FactOrFiction Works
      </h1>

      <p className="info-description">
        Our system combines web scraping,
        Natural Language Processing and
        Machine Learning to analyze online information.
      </p>


      <div className="steps">

        <div className="step">

          <span>01</span>

          <h2>
            Enter a URL
          </h2>

          <p>
            The user enters the URL of a news article.
          </p>

        </div>


        <div className="step">

          <span>02</span>

          <h2>
            Extract Article
          </h2>

          <p>
            The system extracts the headline
            and main article text.
          </p>

        </div>


        <div className="step">

          <span>03</span>

          <h2>
            NLP Analysis
          </h2>

          <p>
            Natural Language Processing analyzes
            the content and detects possible clickbait.
          </p>

        </div>


        <div className="step">

          <span>04</span>

          <h2>
            Verify Claims
          </h2>

          <p>
            Important claims are compared with
            available reliable sources.
          </p>

        </div>


        <div className="step">

          <span>05</span>

          <h2>
            Generate Trust Score
          </h2>

          <p>
            The system combines the analysis results
            into an easy-to-understand trust score.
          </p>

        </div>

      </div>

    </section>
  );
}

export default HowItWorks;