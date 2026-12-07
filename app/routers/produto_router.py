from fastapi import APIRouter, Depends, Response, status
from redis import Redis
from sqlalchemy.orm import Session

from app.database.connection import get_db, get_redis
from app.schemas.produto import ProdutoCreate, ProdutoResponse, ProdutoUpdate
from app.services.produto_service import ProdutoService

router = APIRouter(prefix="/produtos", tags=["Produtos"])


def get_service(db: Session = Depends(get_db), cache: Redis = Depends(get_redis)):
    return ProdutoService(db, cache)


@router.get("", response_model=list[ProdutoResponse])
def listar(service: ProdutoService = Depends(get_service)):
    return service.listar()


@router.get("/{produto_id}", response_model=ProdutoResponse)
def buscar(produto_id: int, service: ProdutoService = Depends(get_service)):
    return service.buscar(produto_id)


@router.post("", response_model=ProdutoResponse, status_code=status.HTTP_201_CREATED)
def criar(dados: ProdutoCreate, service: ProdutoService = Depends(get_service)):
    return service.criar(dados.model_dump())


@router.patch("/{produto_id}", response_model=ProdutoResponse)
def atualizar(produto_id: int, dados: ProdutoUpdate, service: ProdutoService = Depends(get_service)):
    return service.atualizar(produto_id, dados.model_dump(exclude_unset=True))


@router.delete("/{produto_id}", status_code=status.HTTP_204_NO_CONTENT)
def excluir(produto_id: int, service: ProdutoService = Depends(get_service)):
    service.excluir(produto_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
