import json

from fastapi import HTTPException, status
from redis import Redis
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.repositories.categoria_repository import CategoriaRepository
from app.schemas.categoria import CategoriaResponse

CACHE_LIST_KEY = "categorias:lista"
CACHE_ITEM_KEY = "categorias:{id}"
CACHE_TTL_SECONDS = 300


class CategoriaService:
    def __init__(self, db: Session, cache: Redis):
        self.repository = CategoriaRepository(db)
        self.cache = cache

    def listar(self):
        cached = self.cache.get(CACHE_LIST_KEY)
        if cached:
            return json.loads(cached)
        result = [CategoriaResponse.model_validate(c).model_dump(mode="json") for c in self.repository.listar()]
        self.cache.setex(CACHE_LIST_KEY, CACHE_TTL_SECONDS, json.dumps(result))
        return result

    def buscar(self, categoria_id: int):
        key = CACHE_ITEM_KEY.format(id=categoria_id)
        cached = self.cache.get(key)
        if cached:
            return json.loads(cached)
        categoria = self.repository.buscar(categoria_id)
        if not categoria:
            raise HTTPException(status_code=404, detail="Categoria não encontrada")
        result = CategoriaResponse.model_validate(categoria).model_dump(mode="json")
        self.cache.setex(key, CACHE_TTL_SECONDS, json.dumps(result))
        return result

    def criar(self, dados: dict):
        try:
            categoria = self.repository.criar(dados)
        except IntegrityError as exc:
            self.repository.db.rollback()
            raise HTTPException(status_code=409, detail="Já existe uma categoria com esse nome") from exc
        self._invalidar_cache(categoria.id)
        return categoria

    def atualizar(self, categoria_id: int, dados: dict):
        categoria = self.repository.buscar(categoria_id)
        if not categoria:
            raise HTTPException(status_code=404, detail="Categoria não encontrada")
        try:
            categoria = self.repository.atualizar(categoria, dados)
        except IntegrityError as exc:
            self.repository.db.rollback()
            raise HTTPException(status_code=409, detail="Já existe uma categoria com esse nome") from exc
        self._invalidar_cache(categoria_id)
        return categoria

    def excluir(self, categoria_id: int):
        categoria = self.repository.buscar(categoria_id)
        if not categoria:
            raise HTTPException(status_code=404, detail="Categoria não encontrada")
        self.repository.excluir(categoria)
        self._invalidar_cache(categoria_id)
        # A exclusão em cascata também remove os produtos dessa categoria.
        chaves_produtos = list(self.cache.scan_iter(match="produtos:*"))
        if chaves_produtos:
            self.cache.delete(*chaves_produtos)

    def _invalidar_cache(self, categoria_id: int):
        self.cache.delete(CACHE_LIST_KEY, CACHE_ITEM_KEY.format(id=categoria_id))
