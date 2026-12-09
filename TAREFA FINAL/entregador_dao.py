from dao import DAO
from entregador import Entregador

class EntregadorDAO(DAO):
    def para_dict(self, e): return {"id":e.id,"nome":e.nome,"email":e.email,"fone":e.fone}
    def de_dict(self,d): return Entregador(d["id"],d["nome"],d["email"],d.get("fone",""))
