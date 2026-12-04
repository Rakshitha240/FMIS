# Local Farmer Market Information System (FMIS)

The **Local Farmer Market Information System** is a digital platform that connects
**local farmers directly with consumers**. It publishes available crops, prices,
farmer contact details, and farm locations so consumers can buy fresh produce
without depending on middlemen.

- **Aim:** connect local farmers and consumers around crop availability, prices,
  locations, and direct contact.
- **Users:** farmers publish produce; consumers browse, compare, and contact farms.
- **Core flow:** register → farmer adds produce → consumer searches → views product
  and farm → contacts the farmer directly.

---

## Project status

**Stage:** early MVP, recently migrated from a single static page to a working
full-stack scaffold (December 2026).

| Area | Status |
| --- | --- |
| Project definition (README) | ✅ Complete |
| Original static homepage prototype (`index.html`) | ✅ Preserved for reference |
| Python REST API | ✅ Working |
| Database models + demo seed data | ✅ Working |
| Registration / login (JWT in HttpOnly cookie) | ✅ Working |
| Product browsing, search, category filters | ✅ Working |
| Farmer dashboard + product CRUD | ✅ Working |
| Responsive React UI | ✅ Working |
| Automated tests | ⬜ Not started |
| Orders / payments / messaging | ⬜ Planned |
| Image uploads / maps / ratings | ⬜ Planned |
| Production deployment | ⬜ Planned |

### Known gaps

- The root `index.html` is the original prototype and references Flask `url_for`
  assets that never existed. It is kept only as a design reference; the live app
  is now `frontend/`.
- Authentication uses a development secret and local SQLite database. Both must be
  replaced before production.
- Cookie settings (`COOKIE_SECURE`, `COOKIE_SAMESITE`) must be reviewed before
  deploying to a non-localhost or cross-origin environment.
- No automated test suite yet. Database schema changes are managed with Alembic
  migrations (see backend setup below).

---

## Technology stack

| Layer | Technology | Purpose |
| --- | --- | --- |
| Frontend | **React 19** | Component-based UI |
| Frontend build | **Vite 7** | Dev server, fast builds, API proxy |
| Routing | **React Router 7** | Client-side pages and protected routes |
| Styling | **Modern CSS** (custom design tokens) | Responsive, dependency-free styling |
| HTTP | **Fetch API** | Calls the REST API |
| Backend | **Python 3.12+ / FastAPI** | Typed REST API, automatic OpenAPI docs |
| ASGI server | **Uvicorn** | Local and production server |
| Validation | **Pydantic v2** | Request/response schemas |
| ORM | **SQLAlchemy 2** | Database models and queries |
| Database | **SQLite** (dev) → **PostgreSQL** (prod) | Persistent storage |
| Auth | **JWT in HttpOnly cookie + CSRF + PBKDF2-SHA256** | Session cookie, password hashing |
| API docs | **Swagger UI / ReDoc** (built into FastAPI) | Interactive endpoint docs |

**Recommended production additions:** PostgreSQL, Alembic migrations, Docker,
pytest + httpx, a reverse proxy (Nginx/Caddy), and object storage for product
images.

---

## Repository structure

```text
FMIS/
├── index.html              # Original static prototype (reference only)
├── README.md
├── backend/
│   ├── requirements.txt
│   ├── .env.example
│   └── app/
│       ├── main.py         # FastAPI app, CORS, health check
│       ├── config.py       # Environment settings
│       ├── database.py     # Engine, session, Base
│       ├── models.py       # User, Farmer, Product
│       ├── schemas.py      # Pydantic request/response models
│       ├── security.py     # Password hashing + JWT
│       ├── deps.py         # Auth dependencies
│       ├── seed.py         # Demo data
│       └── routers/
│           ├── auth.py
│           ├── farmers.py
│           └── products.py
└── frontend/
    ├── package.json
    ├── vite.config.js      # /api proxy → localhost:8000
    └── src/
        ├── api.js
        ├── App.jsx
        ├── styles.css
        ├── context/AuthContext.jsx
        ├── components/
        └── pages/
```

---

## Getting started

### 1. Backend

```powershell
cd backend
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
alembic upgrade head
uvicorn app.main:app --reload
```

On macOS/Linux use `python3 -m venv .venv`, `source .venv/bin/activate`, and
`cp .env.example .env`.

- API: <http://127.0.0.1:8000>
- Interactive docs: <http://127.0.0.1:8000/docs>
- Health check: <http://127.0.0.1:8000/api/health>

Apply database migrations before starting the API (run from `backend/`):

```powershell
alembic upgrade head
```

If you have an existing local database that was created before Alembic was
introduced (for example, an older `fmis.db` created by `create_all()`), do
**not** run `upgrade` against it blindly. Mark the current schema as migrated
once, then use normal migrations going forward:

```powershell
alembic stamp head
```

For future schema changes, update the SQLAlchemy models and generate/review a
migration:

```powershell
alembic revision --autogenerate -m "describe change"
alembic upgrade head
```

Demo data seeding is **disabled by default** because it creates known development
credentials. To seed manually (after migrations), run `python -m app.seed`. For
local development only, you can opt in to automatic seeding by setting
`SEED_ON_START=true` in `backend/.env`.

Login sets a Secure, HttpOnly, SameSite session cookie. In development, open the
frontend via `http://localhost:5173`; if you use a non-localhost HTTP host,
set `COOKIE_SECURE=false` in `backend/.env` for local development only.

### 2. Frontend

```powershell
cd frontend
npm install
npm run dev
```

Open <http://localhost:5173>. Vite proxies `/api` requests to the backend, so no
CORS setup is needed in development.

### Demo accounts (after seeding)

| Role | Email | Password |
| --- | --- | --- |
| Farmer | `ramesh@fmis.dev` | `farmer123` |
| Farmer | `lakshmi@fmis.dev` | `farmer123` |
| Consumer | `asha@fmis.dev` | `consumer123` |

---

## API overview

| Method | Endpoint | Auth | Description |
| --- | --- | --- | --- |
| `GET` | `/api/health` | Public | Health check |
| `POST` | `/api/auth/register` | Public | Register consumer or farmer |
| `POST` | `/api/auth/login` | Public | Form login (`username` = email) |
| `POST` | `/api/auth/logout` | Cookie | End the current session |
| `GET` | `/api/auth/me` | Cookie | Current user |
| `GET` | `/api/products` | Public | List/search (`search`, `category`, `farmer_id`) |
| `GET` | `/api/products/categories` | Public | Distinct categories |
| `GET` | `/api/products/{id}` | Public | Product details |
| `POST` | `/api/products` | Farmer (cookie + CSRF) | Create listing |
| `PATCH` | `/api/products/{id}` | Farmer (cookie + CSRF) | Update listing |
| `DELETE` | `/api/products/{id}` | Farmer (owner, cookie + CSRF) | Delete listing |
| `GET` | `/api/farmers` | Public | List farms and their produce |
| `GET` | `/api/farmers/{id}` | Public | Farm details |
| `GET` | `/api/farmers/me` | Farmer (cookie) | Own farm profile |
| `GET` | `/api/farmers/me/products` | Farmer (cookie) | Own listings |

Auth uses a Secure, HttpOnly, SameSite cookie set by login/register. State-changing
cookie-authenticated requests must send `X-CSRF-Token` matching the readable
`fmis_csrf` cookie (override with `VITE_CSRF_COOKIE` / `VITE_CSRF_HEADER` if the
backend names are changed); the frontend does this automatically. Login expects
`application/x-www-form-urlencoded` with `username` and `password`. Existing
Bearer tokens are still accepted by the API for compatibility, but login no
longer returns a token in the response body.

---

## Data model

```text
User 1 ── 0..1 Farmer 1 ── * Product
  id          id              id
  name        user_id         farmer_id
  email       farm_name       name
  password    location        category
  role        phone           price / unit
              bio             quantity_available
                              description / image_url
```

---

## Suggested next steps

1. **Tests:** pytest + httpx against an isolated SQLite database; add frontend
   smoke tests with Vitest.
2. **Migration discipline:** review every generated Alembic revision before
   applying it, and keep schema changes in versioned migrations.
3. **Production database:** move to PostgreSQL via `DATABASE_URL`.
4. **Security:** rotate `SECRET_KEY`, shorten token lifetime, add refresh tokens,
   rate-limit login, enforce HTTPS, and keep `COOKIE_SECURE` enabled with the
   correct `COOKIE_SAMESITE` setting for the deployment origin.
5. **Features:** shopping enquiries/orders, farmer messaging, image uploads,
   map-based search, ratings, and price history.
6. **Deployment:** containerise both apps, serve the built frontend through a CDN
   or reverse proxy, and deploy the API to a managed host.

---

## Original project description

The system provides information about available crops, crop prices, farmer
contact information, farmer locations, and products available in the local
market. Its main goal is to make it easier for consumers to find fresh
agricultural products directly from local farmers while helping farmers reach
customers without depending completely on middlemen.

### Objectives

1. Connect local farmers directly with consumers.
2. Provide information about available crops and products.
3. Display crop prices clearly.
4. Provide farmer contact information.
5. Help consumers find farmers based on location.
6. Reduce dependency on intermediaries.
7. Make local agricultural products easier to discover.

### Benefits

**Farmers:** better access to local customers, direct communication, improved
product visibility, less dependence on intermediaries, and fairer prices.

**Consumers:** easy access to local produce, price comparison, availability
information, nearby farms, and direct contact with farmers.
