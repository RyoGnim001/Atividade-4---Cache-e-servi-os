from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database.connection import Base, engine, redis_client
from app.models import Categoria, Produto  # noqa: F401 - registra os modelos no metadata
from app.routers.categoria_router import router as categoria_router
from app.routers.produto_router import router as produto_router


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(bind=engine)
    redis_client.ping()
    yield
    redis_client.close()


app = FastAPI(
    title="API de Produtos e Categorias",
    description="API REST com FastAPI, PostgreSQL e cache Redis.",
    version="1.0.0",
    lifespan=lifespan,
)
app.include_router(categoria_router, prefix="/api")
app.include_router(produto_router, prefix="/api")


@app.get("/health", tags=["Health"])
def health():
    return {"status": "ok"}
