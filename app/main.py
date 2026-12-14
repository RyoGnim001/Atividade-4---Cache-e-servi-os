from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database.connection import Base, SessionLocal, engine, redis_client
from app.models import Categoria, Produto  # noqa: F401 - registra os modelos no metadata
from app.routers.categoria_router import router as categoria_router
from app.routers.produto_router import router as produto_router


def inserir_dados_de_exemplo() -> None:
    """Cria a categoria e os produtos de demonstração se ainda não existirem."""
    with SessionLocal() as db:
        categoria = db.query(Categoria).filter_by(nome="Eletrônicos").first()
        if categoria is None:
            categoria = Categoria(
                nome="Eletrônicos",
                descricao="Produtos para demonstração do cache Redis",
            )
            db.add(categoria)
            db.flush()

        produtos = [
            ("Teclado de teste", 129.90),
            ("Mouse de teste", 79.90),
            ("Monitor de teste", 899.90),
        ]
        for nome, preco in produtos:
            existe = (
                db.query(Produto)
                .filter_by(nome=nome, categoria_id=categoria.id)
                .first()
            )
            if existe is None:
                db.add(Produto(nome=nome, preco=preco, categoria_id=categoria.id))

        db.commit()


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(bind=engine)
    inserir_dados_de_exemplo()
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
