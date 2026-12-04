from dao import DAO
from categoria import Categoria


class CategoriaDAO(DAO):
    def __init__(self, arquivo):
        super().__init__(arquivo)

    def para_dict(self, c):
        return {"id": c.id, "descricao": c.descricao}

    def de_dict(self, d):
        return Categoria(d["id"], d["descricao"])
