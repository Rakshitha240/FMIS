import { Link } from "react-router-dom";

const FALLBACK_IMAGE =
  "https://images.unsplash.com/photo-1488459716781-31db52582fe9?auto=format&fit=crop&w=600&q=80";

export default function ProductCard({ product }) {
  return (
    <article className="product-card">
      <Link to={`/products/${product.id}`} className="product-image">
        <img
          src={product.image_url || FALLBACK_IMAGE}
          alt={product.name}
          loading="lazy"
          onError={(event) => {
            event.currentTarget.src = FALLBACK_IMAGE;
          }}
        />
      </Link>

      <div className="product-info">
        <span className="category">{product.category}</span>
        <h3>
          <Link to={`/products/${product.id}`}>{product.name}</Link>
        </h3>
        <p className="product-farm">
          {product.farmer?.farm_name} · {product.farmer?.location}
        </p>

        <div className="product-bottom">
          <span className="price">
            ₹{Number(product.price).toLocaleString("en-IN")}
            <small> / {product.unit}</small>
          </span>
          <Link className="btn btn-small" to={`/products/${product.id}`}>
            View
          </Link>
        </div>
      </div>
    </article>
  );
}
