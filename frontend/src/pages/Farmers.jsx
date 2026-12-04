import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../api.js";

export default function Farmers() {
  const [farmers, setFarmers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;
    api
      .listFarmers()
      .then((data) => {
        if (active) setFarmers(data);
      })
      .catch((err) => {
        if (active) setError(err.message);
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, []);

  return (
    <div className="container page-section">
      <div className="section-heading section-heading-left">
        <span className="eyebrow">Meet the growers</span>
        <h1>Local farmers</h1>
        <p>Get to know the people behind your food and what they have today.</p>
      </div>

      {error && <div className="alert alert-error">{error}</div>}
      {loading && <p className="muted">Loading farms…</p>}

      <div className="farmer-grid">
        {farmers.map((farmer) => (
          <article className="farmer-card" key={farmer.id}>
            <div className="farmer-avatar" aria-hidden="true">
              {farmer.farm_name.charAt(0)}
            </div>
            <div>
              <h3>{farmer.farm_name}</h3>
              <p className="muted">📍 {farmer.location}</p>
              <p>{farmer.bio || "Local farm selling fresh produce."}</p>
              <div className="farmer-card-footer">
                <span className="badge">
                  {farmer.products.length} product
                  {farmer.products.length === 1 ? "" : "s"}
                </span>
                <Link to={`/farmers/${farmer.id}`} className="btn btn-small">
                  View farm
                </Link>
              </div>
            </div>
          </article>
        ))}
      </div>
    </div>
  );
}
