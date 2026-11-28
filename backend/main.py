from contextlib import asynccontextmanager
from pathlib import Path


from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles

# Importing the models registers every table with SQLModel before create_all runs.
from app.admin.router import router as admin_router
from app.audit import models as _audit_models  # noqa: F401
from app.auth import models as _auth_models  # noqa: F401
from app.auth.router import router as auth_router
from app.categories.router import router as categories_router
from app.gear import models as _gear_models  # noqa: F401
from app.gear.router import router as gear_router
from app.groups import models as _group_models  # noqa: F401
from app.groups.router import router as groups_router
from app.rentals import models as _rental_models  # noqa: F401
from app.rentals.router import router as rentals_router
from app.config import settings
from app.database import create_db_and_tables
from app.errors import register_error_handlers
from app.rbac import assert_route_policies
from app.users import models as _user_models  # noqa: F401


@asynccontextmanager
async def lifespan(app: FastAPI):
    assert_route_policies(app)  # refuse to start if a route has no access policy
    create_db_and_tables()
    yield


app = FastAPI(
    title="GearLoop API",
    docs_url="/api/docs",
    openapi_url="/api/openapi.json",
    lifespan=lifespan,
)

# Only the configured frontend origin may call the API from a browser.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_origin],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
register_error_handlers(app)

app.include_router(auth_router)
app.include_router(categories_router)
app.include_router(gear_router)
app.include_router(rentals_router)
app.include_router(groups_router)
app.include_router(admin_router)




@app.get("/api", include_in_schema=False)
def api_root() -> RedirectResponse:
    return RedirectResponse(url="/api/docs")


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend" / "dist"

# dist/ only exists after `npm run build`; in dev the Vite server serves the UI.
if FRONTEND_DIR.is_dir():
    app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")
