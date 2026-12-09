from dao import DAO
from venda_item import VendaItem


class VendaItemDAO(DAO):
    def __init__(self, arquivo):
        super().__init__(arquivo)

    def para_dict(self, i):
        return {
            "id": i.id, "id_venda": i.id_venda, "id_produto": i.id_produto,
            "descricao": i.descricao, "preco": i.preco,
            "quantidade": i.quantidade, "subtotal": i.subtotal, "imagem": i.imagem
        }

    def de_dict(self, d):
        return VendaItem(
            d["id"], d["id_venda"], d["id_produto"], d["descricao"],
            d["preco"], d["quantidade"], d.get("imagem")
        )

    def listar_venda(self, id_venda):
        return [i for i in self.objetos if i.id_venda == int(id_venda)]
