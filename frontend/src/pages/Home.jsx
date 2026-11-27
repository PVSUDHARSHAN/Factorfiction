import { Link } from "react-router-dom";

function Home() {
  return (
    <>
      {/* HERO SECTION */}
      <section className="hero">

        <div className="hero-content">

          <p className="tag">
            AI-POWERED FACT CHECKING
          </p>

          <h1>
            Don't Believe Everything
            <br />
            You Read Online.
          </h1>

          <p className="description">
            FactOrFiction uses Artificial Intelligence
            and Natural Language Processing to analyze
            news articles, headlines and online claims.
          </p>

          <Link to="/verify">
            <button className="primary-btn">
              Check a Claim →
            </button>
          </Link>

        </div>

      </section>


      {/* FEATURES SECTION */}
      <section className="features">

        <h2>
          What We Analyze
        </h2>

        <div className="feature-grid">

          {/* CARD 1 */}
          <div className="feature-card">

            <div className="icon">
              📰
            </div>

            <h3>
              News Articles
            </h3>

            <p>
              Analyze online news articles and
              identify potentially misleading information.
            </p>

          </div>


          {/* CARD 2 */}
          <div className="feature-card">

            <div className="icon">
              🎯
            </div>

            <h3>
              Clickbait Detection
            </h3>

            <p>
              Detect exaggerated and attention-grabbing
              headlines using Natural Language Processing.
            </p>

          </div>


          {/* CARD 3 */}
          <div className="feature-card">

            <div className="icon">
              🔎
            </div>

            <h3>
              Claim Verification
            </h3>

            <p>
              Extract important claims and compare
              them with available sources.
            </p>

          </div>

        </div>

      </section>
    </>
  );
}

export default Home;