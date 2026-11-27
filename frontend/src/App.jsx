import { Routes, Route } from "react-router-dom";

import Home from "./pages/Home";
import Verify from "./pages/Verify";
import HowItWorks from "./pages/HowItWorks";
import About from "./pages/About";

function App() {
  return (
    <>
      <nav className="navbar">

        <div className="logo">
          Fact<span>Or</span>Fiction
        </div>

        <div className="nav-links">

          <a href="/">Home</a>

          <a href="/verify">Verify</a>

          <a href="/how-it-works">
            How It Works
          </a>

          <a href="/about">
            About
          </a>

        </div>

      </nav>


      <Routes>

        <Route
          path="/"
          element={<Home />}
        />

        <Route
          path="/verify"
          element={<Verify />}
        />

        <Route
          path="/how-it-works"
          element={<HowItWorks />}
        />

        <Route
          path="/about"
          element={<About />}
        />

      </Routes>


      <footer>

        <h3>FactOrFiction</h3>

        <p>
          AI-powered News & Social Post Verifier Engine
        </p>

        <p>
          © 2026 FactOrFiction
        </p>

      </footer>

    </>
  );
}

export default App;