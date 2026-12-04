import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { api } from "../api.js";
import ProductCard from "../components/ProductCard.jsx";

const FEATURES = [
  {
    icon: "🌱",
    title: "Fresh produce",
    text: "Discover fruit and vegetables picked by farms in your area.",
  },
  {
    icon: "💰",
    title: "Clear prices",
    text: "Compare per-unit prices without middlemen adding a markup.",
  },
  {
    icon: "🤝",
    title: "Support farmers",
    text: "Buy directly and help local growers keep a fair share.",
  },
  {
    icon: "📍",
    title: "Local markets",
    text: "Find produce and farmers close to where you live.",
  },
];

export default function Home() {
  const [products, setProducts] = useState([]);
  const [term, setTerm] = useState("");
  const navigate = useNavigate();

  useEffect(() => {
    let active = true;
    api
      .listProducts({ limit: 6 })
      .then((data) => {
        if (active) setProducts(data);
      })
      .catch(() => {
        if (active) setProducts([]);
      });
    return () => {
      active = false;
    };
  }, []);

  function handleSearch(event) {
    event.preventDefault();
    const query = term.trim();
    navigate(query ? `/market?q=${encodeURIComponent(query)}` : "/market");
  }

  return (
    <>
      <section className="hero">
        <div className="container hero-grid">
          <div className="hero-content">
            <span className="eyebrow">Fresh · Local · Natural</span>
            <h1>Connecting local farmers with their community.</h1>
            <p className="lead">
              Discover fresh farm produce, compare local market prices, and
              support the farmers who grow your food.
            </p>

            <form className="search-bar" onSubmit={handleSearch}>
              <input
                type="search"
                value={term}
                onChange={(event) => setTerm(event.target.value)}
                placeholder="Search vegetables, fruits, grains…"
                aria-label="Search market products"
              />
              <button type="submit" className="btn btn-primary">
                Search
              </button>
            </form>

            <div className="hero-actions">
              <Link to="/market" className="btn btn-primary">
                Explore market
              </Link>
              <Link to="/register?role=farmer" className="btn btn-ghost">
                Join as farmer
              </Link>
            </div>

            <ul className="hero-points">
              <li>Direct from farms</li>
              <li>No middlemen</li>
              <li>Local pickup</li>
            </ul>
          </div>

          <div className="hero-media">
            <img
              src="https://images.unsplash.com/photo-1500382017468-9049fed747ef?auto=format&fit=crop&w=1000&q=85"
              alt="Green agricultural fields"
            />
            <div className="hero-badge">
              <strong>Farm to table</strong>
              <span>Support your local growers</span>
            </div>
          </div>
        </div>
      </section>

      <section className="feature-band" id="about">
        <div className="container feature-grid">
          {FEATURES.map((feature) => (
            <div className="feature" key={feature.title}>
              <span aria-hidden="true">{feature.icon}</span>
              <h3>{feature.title}</h3>
              <p>{feature.text}</p>
            </div>
          ))}
        </div>
      </section>

      <section className="container page-section">
        <div className="section-heading">
          <span className="eyebrow">From farm to community</span>
          <h2>Explore farm products</h2>
          <p>Popular produce available in local markets right now.</p>
        </div>

        {products.length ? (
          <div className="product-grid">
            {products.map((product) => (
              <ProductCard key={product.id} product={product} />
            ))}
          </div>
        ) : (
          <div className="empty-state">
            <h3>Stock is loading</h3>
            <p>Start the API and refresh to see the latest produce.</p>
          </div>
        )}

        <div className="centered">
          <Link to="/market" className="btn btn-ghost">
            Browse all products
          </Link>
        </div>
      </section>

      <section className="cta-band">
        <div className="container cta-inner">
          <div>
            <span className="eyebrow">Grow your opportunities</span>
            <h2>Are you a local farmer?</h2>
            <p>
              Register with FMIS to showcase your products and connect with
              consumers in your community.
            </p>
          </div>
          <Link to="/register?role=farmer" className="btn btn-light">
            Register today →
          </Link>
        </div>
      </section>
    </>
  );
}
