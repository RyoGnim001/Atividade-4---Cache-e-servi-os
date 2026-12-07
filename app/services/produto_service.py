import json

from fastapi import HTTPException
from redis import Redis
from sqlalchemy.orm import Session

from app.repositories.categoria_repository import CategoriaRepository
from app.repositories.produto_repository import ProdutoRepository
from app.schemas.produto import ProdutoResponse

CACHE_LIST_KEY = "produtos:lista"
CACHE_ITEM_KEY = "produtos:{id}"
CACHE_TTL_SECONDS = 300


class ProdutoService:
    def __init__(self, db: Session, cache: Redis):
        self.repository = ProdutoRepository(db)
        self.categorias = CategoriaRepository(db)
        self.cache = cache

    def listar(self):
        cached = self.cache.get(CACHE_LIST_KEY)
        if cached:
            return json.loads(cached)
        result = [ProdutoResponse.model_validate(p).model_dump(mode="json") for p in self.repository.listar()]
        self.cache.setex(CACHE_LIST_KEY, CACHE_TTL_SECONDS, json.dumps(result))
        return result

    def buscar(self, produto_id: int):
        key = CACHE_ITEM_KEY.format(id=produto_id)
        cached = self.cache.get(key)
        if cached:
            return json.loads(cached)
        produto = self.repository.buscar(produto_id)
        if not produto:
            raise HTTPException(status_code=404, detail="Produto não encontrado")
        result = ProdutoResponse.model_validate(produto).model_dump(mode="json")
        self.cache.setex(key, CACHE_TTL_SECONDS, json.dumps(result))
        return result

    def criar(self, dados: dict):
        self._validar_categoria(dados["categoria_id"])
        produto = self.repository.criar(dados)
        self._invalidar_cache(produto.id)
        return produto

    def atualizar(self, produto_id: int, dados: dict):
        produto = self.repository.buscar(produto_id)
        if not produto:
            raise HTTPException(status_code=404, detail="Produto não encontrado")
        if "categoria_id" in dados:
            self._validar_categoria(dados["categoria_id"])
        produto = self.repository.atualizar(produto, dados)
        self._invalidar_cache(produto_id)
        return produto

    def excluir(self, produto_id: int):
        produto = self.repository.buscar(produto_id)
        if not produto:
            raise HTTPException(status_code=404, detail="Produto não encontrado")
        self.repository.excluir(produto)
        self._invalidar_cache(produto_id)

    def _validar_categoria(self, categoria_id: int):
        if not self.categorias.buscar(categoria_id):
            raise HTTPException(status_code=404, detail="Categoria não encontrada")

    def _invalidar_cache(self, produto_id: int):
        self.cache.delete(CACHE_LIST_KEY, CACHE_ITEM_KEY.format(id=produto_id))
