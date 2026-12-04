from excecoes import RegraNegocioException

class Cliente:
    def __init__(self, id, nome, email, fone, senha=None):
        self.id = id
        self.nome = nome
        self.email = email
        self.fone = fone
        if senha is not None and (not isinstance(senha, str) or not senha.strip()):
            raise RegraNegocioException("A senha do cliente não pode ficar vazia.")

    @property
    def id(self): return self.__id
    @id.setter
    def id(self, valor): self.__id = valor

    @property
    def nome(self): return self.__nome
    @nome.setter
    def nome(self, valor):
        if not isinstance(valor, str) or not valor.strip():
            raise RegraNegocioException("O nome do cliente não pode ficar vazio.")
        self.__nome = valor.strip()

    @property
    def email(self): return self.__email
    @email.setter
    def email(self, valor):
        if not isinstance(valor, str) or not valor.strip():
            raise RegraNegocioException("O e-mail do cliente não pode ficar vazio.")
        self.__email = valor.strip()

    @property
    def fone(self): return self.__fone
    @fone.setter
    def fone(self, valor): self.__fone = valor.strip() if isinstance(valor, str) else valor

    def __str__(self):
        return f"ID: {self.id} | Nome: {self.nome} | E-mail: {self.email} | Fone: {self.fone}"
