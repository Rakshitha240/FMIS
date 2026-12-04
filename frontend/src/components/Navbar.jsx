import { Link, NavLink, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext.jsx";

export default function Navbar() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  async function handleLogout() {
    try {
      await logout();
    } catch {
      // AuthContext clears local state even if the backend call fails.
    } finally {
      navigate("/");
    }
  }

  return (
    <header className="navbar">
      <div className="container navbar-inner">
        <Link to="/" className="logo">
          <span aria-hidden="true">🌿</span> FMIS
        </Link>

        <nav className="nav-links" aria-label="Main navigation">
          <NavLink to="/" end>
            Home
          </NavLink>
          <NavLink to="/market">Market</NavLink>
          <NavLink to="/farmers">Farmers</NavLink>
        </nav>

        <div className="nav-actions">
          {user ? (
            <>
              {user.role === "farmer" && (
                <NavLink to="/dashboard" className="nav-dashboard">
                  Dashboard
                </NavLink>
              )}
              <span className="user-chip" title={user.email}>
                {user.name.split(" ")[0]}
              </span>
              <button className="btn btn-ghost btn-small" onClick={handleLogout}>
                Log out
              </button>
            </>
          ) : (
            <>
              <Link to="/login" className="btn btn-ghost btn-small">
                Log in
              </Link>
              <Link to="/register" className="btn btn-primary btn-small">
                Join as farmer
              </Link>
            </>
          )}
        </div>
      </div>
    </header>
  );
}
