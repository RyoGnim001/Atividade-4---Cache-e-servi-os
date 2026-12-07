from fastapi import APIRouter, Depends, Response, status
from redis import Redis
from sqlalchemy.orm import Session

from app.database.connection import get_db, get_redis
from app.schemas.categoria import CategoriaCreate, CategoriaResponse, CategoriaUpdate
from app.services.categoria_service import CategoriaService

router = APIRouter(prefix="/categorias", tags=["Categorias"])


def get_service(db: Session = Depends(get_db), cache: Redis = Depends(get_redis)):
    return CategoriaService(db, cache)


@router.get("", response_model=list[CategoriaResponse])
def listar(service: CategoriaService = Depends(get_service)):
    return service.listar()


@router.get("/{categoria_id}", response_model=CategoriaResponse)
def buscar(categoria_id: int, service: CategoriaService = Depends(get_service)):
    return service.buscar(categoria_id)


@router.post("", response_model=CategoriaResponse, status_code=status.HTTP_201_CREATED)
def criar(dados: CategoriaCreate, service: CategoriaService = Depends(get_service)):
    return service.criar(dados.model_dump())


@router.patch("/{categoria_id}", response_model=CategoriaResponse)
def atualizar(categoria_id: int, dados: CategoriaUpdate, service: CategoriaService = Depends(get_service)):
    return service.atualizar(categoria_id, dados.model_dump(exclude_unset=True))


@router.delete("/{categoria_id}", status_code=status.HTTP_204_NO_CONTENT)
def excluir(categoria_id: int, service: CategoriaService = Depends(get_service)):
    service.excluir(categoria_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
