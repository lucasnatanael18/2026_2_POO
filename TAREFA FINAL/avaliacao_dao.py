from dao import DAO
from avaliacao import Avaliacao
class AvaliacaoDAO(DAO):
    def para_dict(self,a): return {"id":a.id,"id_cliente":a.id_cliente,"id_produto":a.id_produto,"nota":a.nota,"comentario":a.comentario}
    def de_dict(self,d): return Avaliacao(d["id"],d["id_cliente"],d["id_produto"],d["nota"],d.get("comentario",""))
    def listar_produto(self,id_produto): return [a for a in self.objetos if a.id_produto==int(id_produto)]
