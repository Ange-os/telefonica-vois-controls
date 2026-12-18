from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.bootstrap import bootstrap_db
from app.config import settings
from app.database import close_pool, init_pool
from app.media import ensure_upload_dirs
from app.routers import admin, agente, auth, comercio, guia, novedades, reclamos, user, viajes


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_pool()
    bootstrap_db()
    yield
    close_pool()


app = FastAPI(
    title="Cooperativa Telefónica Merlo — API Demo",
    version="0.1.0",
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
app.include_router(user.router)
app.include_router(agente.router)
app.include_router(reclamos.router)
app.include_router(comercio.router)
app.include_router(guia.router)
app.include_router(viajes.router)
app.include_router(novedades.router)
app.include_router(admin.router)
app.mount("/media", StaticFiles(directory=str(ensure_upload_dirs())), name="media")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
