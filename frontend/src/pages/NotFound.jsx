import { Link } from "react-router-dom";

export default function NotFound() {
  return (
    <div className="container page-section centered-block">
      <span className="eyebrow">404</span>
      <h1>This page has not sprouted.</h1>
      <p className="muted">
        The page you are looking for does not exist or has moved.
      </p>
      <Link to="/" className="btn btn-primary">
        Back home
      </Link>
    </div>
  );
}
