import { Link } from "react-router-dom";

export default function Footer() {
  return (
    <footer className="footer">
      <div className="container footer-grid">
        <div>
          <Link to="/" className="logo footer-logo">
            <span aria-hidden="true">🌿</span> FMIS
          </Link>
          <p>Connecting farmers, markets and consumers.</p>
        </div>

        <div className="footer-links">
          <Link to="/">Home</Link>
          <Link to="/market">Market</Link>
          <Link to="/farmers">Farmers</Link>
          <Link to="/login">Log in</Link>
        </div>

        <p className="copyright">
          © {new Date().getFullYear()} Local Farmer Market Information System
        </p>
      </div>
    </footer>
  );
}
