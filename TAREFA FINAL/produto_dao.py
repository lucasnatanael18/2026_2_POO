from dao import DAO
from produto import Produto


class ProdutoDAO(DAO):
    def __init__(self, arquivo):
        super().__init__(arquivo)

    def para_dict(self, p):
        return {
            "id": p.id, "descricao": p.descricao, "preco": p.preco,
            "estoque": p.estoque, "id_categoria": p.id_categoria, "imagem": p.imagem
        }

    def de_dict(self, d):
        return Produto(d["id"], d["descricao"], d["preco"], d["estoque"], d["id_categoria"], d.get("imagem"))

    def reajustar(self, percentual):
        for produto in self.objetos:
            produto.preco *= 1 + percentual / 100
        self.salvar()
