from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database.connection import Base, SessionLocal, engine, redis_client
from app.models import Categoria, Produto  # noqa: F401 - registra os modelos no metadata
from app.routers.categoria_router import router as categoria_router
from app.routers.produto_router import router as produto_router


def inserir_dados_de_exemplo() -> None:
    """Cria categorias e produtos de demonstração se ainda não existirem."""
    with SessionLocal() as db:
        categorias = {
            "Eletrônicos": "Dispositivos eletrônicos para demonstração",
            "Periféricos": "Acessórios para computadores",
            "Acessórios": "Itens complementares de tecnologia",
        }
        categorias_db = {}
        for nome, descricao in categorias.items():
            categoria = db.query(Categoria).filter_by(nome=nome).first()
            if categoria is None:
                categoria = Categoria(nome=nome, descricao=descricao)
                db.add(categoria)
                db.flush()
            categorias_db[nome] = categoria

        produtos = [
            ("Teclado de teste", 129.90, "Periféricos"),
            ("Mouse de teste", 79.90, "Periféricos"),
            ("Monitor de teste", 899.90, "Eletrônicos"),
            ("Webcam de teste", 249.90, "Eletrônicos"),
            ("Cabo USB de teste", 29.90, "Acessórios"),
        ]
        for nome, preco, categoria_nome in produtos:
            categoria = categorias_db[categoria_nome]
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
    chaves_cache = list(redis_client.scan_iter(match="categorias:*")) + list(
        redis_client.scan_iter(match="produtos:*")
    )
    if chaves_cache:
        redis_client.delete(*chaves_cache)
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
