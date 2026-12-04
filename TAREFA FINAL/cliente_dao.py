from dao import DAO
from cliente import Cliente


class ClienteDAO(DAO):
    def __init__(self, arquivo):
        super().__init__(arquivo)

    def para_dict(self, c):
        return {"id": c.id, "nome": c.nome, "email": c.email, "fone": c.fone}

    def de_dict(self, d):
        return Cliente(d["id"], d["nome"], d["email"], d.get("fone", ""))
