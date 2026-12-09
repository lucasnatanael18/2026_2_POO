class Avaliacao:
    def __init__(self,id,id_cliente,id_produto,nota,comentario):
        self.id=int(id); self.id_cliente=int(id_cliente); self.id_produto=int(id_produto)
        self.nota=int(nota); self.comentario=str(comentario or "")
