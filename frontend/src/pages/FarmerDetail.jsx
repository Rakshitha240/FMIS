import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { api } from "../api.js";
import ProductCard from "../components/ProductCard.jsx";

export default function FarmerDetail() {
  const { id } = useParams();
  const [farmer, setFarmer] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;
    setLoading(true);
    api
      .getFarmer(id)
      .then((data) => {
        if (active) setFarmer(data);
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
  }, [id]);

  if (loading) return <div className="page-loading">Loading farm…</div>;
  if (error) {
    return (
      <div className="container page-section">
        <div className="alert alert-error">{error}</div>
        <Link to="/farmers" className="btn btn-ghost">
          Back to farmers
        </Link>
      </div>
    );
  }
  if (!farmer) return null;

  return (
    <div className="container page-section">
      <nav className="breadcrumbs">
        <Link to="/farmers">Farmers</Link> <span>/</span>{" "}
        <span>{farmer.farm_name}</span>
      </nav>

      <section className="farm-hero">
        <div className="farmer-avatar large" aria-hidden="true">
          {farmer.farm_name.charAt(0)}
        </div>
        <div>
          <span className="eyebrow">Local farm</span>
          <h1>{farmer.farm_name}</h1>
          <p className="muted">📍 {farmer.location}</p>
          <p>{farmer.bio || "Local farm selling fresh produce."}</p>
          <div className="detail-actions">
            <a className="btn btn-primary" href={`tel:${farmer.phone.replace(/\s/g, "")}`}>
              Call {farmer.phone}
            </a>
          </div>
        </div>
      </section>

      <div className="section-heading section-heading-left">
        <h2>Available from this farm</h2>
      </div>

      {farmer.products.length ? (
        <div className="product-grid">
          {farmer.products.map((product) => (
            <ProductCard key={product.id} product={product} />
          ))}
        </div>
      ) : (
        <div className="empty-state">
          <h3>No produce listed yet</h3>
          <p>Check back soon or explore the wider market.</p>
          <Link to="/market" className="btn btn-ghost">
            Browse market
          </Link>
        </div>
      )}
    </div>
  );
}
