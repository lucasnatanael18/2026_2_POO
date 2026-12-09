from excecoes import RegraNegocioException

class Entregador:
    def __init__(self, id, nome, email, fone):
        self.id = int(id)
        self.nome = self._validar(nome, "Nome")
        self.email = self._validar(email, "E-mail").lower()
        self.fone = str(fone or "")
    @staticmethod
    def _validar(valor, campo):
        if not isinstance(valor, str) or not valor.strip():
            raise RegraNegocioException(f"{campo} não pode ficar vazio.")
        return valor.strip()
    def __str__(self): return f"{self.id} - {self.nome} ({self.email})"
