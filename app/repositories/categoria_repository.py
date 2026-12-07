from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.categoria import Categoria


class CategoriaRepository:
    def __init__(self, db: Session):
        self.db = db

    def listar(self) -> list[Categoria]:
        return list(self.db.scalars(select(Categoria).order_by(Categoria.id)))

    def buscar(self, categoria_id: int) -> Categoria | None:
        return self.db.get(Categoria, categoria_id)

    def criar(self, dados: dict) -> Categoria:
        categoria = Categoria(**dados)
        self.db.add(categoria)
        self.db.commit()
        self.db.refresh(categoria)
        return categoria

    def atualizar(self, categoria: Categoria, dados: dict) -> Categoria:
        for campo, valor in dados.items():
            setattr(categoria, campo, valor)
        self.db.commit()
        self.db.refresh(categoria)
        return categoria

    def excluir(self, categoria: Categoria) -> None:
        self.db.delete(categoria)
        self.db.commit()
