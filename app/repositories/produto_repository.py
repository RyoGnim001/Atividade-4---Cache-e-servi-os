from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.produto import Produto


class ProdutoRepository:
    def __init__(self, db: Session):
        self.db = db

    def listar(self) -> list[Produto]:
        return list(self.db.scalars(select(Produto).order_by(Produto.id)))

    def buscar(self, produto_id: int) -> Produto | None:
        return self.db.get(Produto, produto_id)

    def criar(self, dados: dict) -> Produto:
        produto = Produto(**dados)
        self.db.add(produto)
        self.db.commit()
        self.db.refresh(produto)
        return produto

    def atualizar(self, produto: Produto, dados: dict) -> Produto:
        for campo, valor in dados.items():
            setattr(produto, campo, valor)
        self.db.commit()
        self.db.refresh(produto)
        return produto

    def excluir(self, produto: Produto) -> None:
        self.db.delete(produto)
        self.db.commit()
