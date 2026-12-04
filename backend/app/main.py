from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from . import __version__
from .config import settings
from .routers import auth, farmers, products
from .seed import seed_if_empty


@asynccontextmanager
async def lifespan(_: FastAPI):
    # Database schema is managed by Alembic migrations.
    # Run `alembic upgrade head` before starting the app on a new database.
    if settings.seed_on_start:
        seed_if_empty()
    yield


app = FastAPI(
    title=settings.app_name,
    version=__version__,
    description="REST API connecting local farmers directly with consumers.",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(farmers.router)
app.include_router(products.router)


@app.get("/api/health", tags=["health"])
def health() -> dict[str, str]:
    return {"status": "ok", "service": settings.app_name}


@app.get("/", include_in_schema=False)
def root() -> dict[str, str]:
    return {"message": "FMIS API", "docs": "/docs"}
