import { useState } from "react";
import { Link, useNavigate, useSearchParams } from "react-router-dom";
import { useAuth } from "../context/AuthContext.jsx";

const EMPTY = {
  name: "",
  email: "",
  password: "",
  role: "consumer",
  farm_name: "",
  location: "",
  phone: "",
  bio: "",
};

export default function Register() {
  const { register } = useAuth();
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const initialRole = searchParams.get("role") === "farmer" ? "farmer" : "consumer";
  const [form, setForm] = useState({ ...EMPTY, role: initialRole });
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  function handleChange(event) {
    setForm((current) => ({
      ...current,
      [event.target.name]: event.target.value,
    }));
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setError("");
    setSubmitting(true);
    try {
      const payload = {
        name: form.name,
        email: form.email,
        password: form.password,
        role: form.role,
      };

      if (form.role === "farmer") {
        Object.assign(payload, {
          farm_name: form.farm_name,
          location: form.location,
          phone: form.phone,
          bio: form.bio,
        });
      }

      const user = await register(payload);
      navigate(user.role === "farmer" ? "/dashboard" : "/market", {
        replace: true,
      });
    } catch (err) {
      setError(err.message);
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div className="auth-page">
      <div className="auth-card wide">
        <span className="eyebrow">Join FMIS</span>
        <h1>Create your account</h1>
        <p className="muted">
          Shop local produce as a consumer, or list your harvest as a farmer.
        </p>

        {error && <div className="alert alert-error">{error}</div>}

        <div className="role-toggle" role="group" aria-label="Account type">
          <button
            type="button"
            className={form.role === "consumer" ? "active" : ""}
            onClick={() => setForm((current) => ({ ...current, role: "consumer" }))}
          >
            I'm a consumer
          </button>
          <button
            type="button"
            className={form.role === "farmer" ? "active" : ""}
            onClick={() => setForm((current) => ({ ...current, role: "farmer" }))}
          >
            I'm a farmer
          </button>
        </div>

        <form className="form" onSubmit={handleSubmit}>
          <div className="form-row">
            <label className="field">
              <span>Full name</span>
              <input
                name="name"
                value={form.name}
                onChange={handleChange}
                autoComplete="name"
                required
                minLength={2}
              />
            </label>

            <label className="field">
              <span>Email</span>
              <input
                type="email"
                name="email"
                value={form.email}
                onChange={handleChange}
                autoComplete="email"
                required
              />
            </label>
          </div>

          <label className="field">
            <span>Password</span>
            <input
              type="password"
              name="password"
              value={form.password}
              onChange={handleChange}
              autoComplete="new-password"
              minLength={6}
              required
            />
          </label>

          {form.role === "farmer" && (
            <>
              <div className="form-row">
                <label className="field">
                  <span>Farm name</span>
                  <input
                    name="farm_name"
                    value={form.farm_name}
                    onChange={handleChange}
                    required
                  />
                </label>

                <label className="field">
                  <span>Location</span>
                  <input
                    name="location"
                    value={form.location}
                    onChange={handleChange}
                    placeholder="Village / town, district"
                    required
                  />
                </label>
              </div>

              <label className="field">
                <span>Contact phone</span>
                <input
                  name="phone"
                  value={form.phone}
                  onChange={handleChange}
                  placeholder="+91 98765 43210"
                  required
                />
              </label>

              <label className="field">
                <span>About your farm (optional)</span>
                <textarea
                  name="bio"
                  value={form.bio}
                  onChange={handleChange}
                  rows={3}
                  placeholder="What do you grow? How do customers buy from you?"
                />
              </label>
            </>
          )}

          <button className="btn btn-primary btn-block" disabled={submitting}>
            {submitting ? "Creating account…" : "Create account"}
          </button>
        </form>

        <p className="form-note">
          Already have an account? <Link to="/login">Log in</Link>
        </p>
      </div>
    </div>
  );
}
