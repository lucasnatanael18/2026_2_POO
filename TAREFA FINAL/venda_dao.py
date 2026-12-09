from dao import DAO
from venda import Venda


class VendaDAO(DAO):
    def __init__(self, arquivo):
        super().__init__(arquivo)

    def para_dict(self, v):
        return {"id": v.id, "id_cliente": v.id_cliente, "data": v.data, "total": v.total, "situacao": v.situacao, "id_entregador": v.id_entregador}

    def de_dict(self, d):
        return Venda(d["id"], d["id_cliente"], d["data"], d["total"], d.get("situacao", "Pedido realizado"), d.get("id_entregador"))

    def listar_cliente(self, id_cliente):
        return [v for v in self.objetos if v.id_cliente == int(id_cliente)]
