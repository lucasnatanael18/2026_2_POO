from excecoes import RegraNegocioException


class Cliente:
    def __init__(self, id, nome, email, fone):
        self.id = id
        self.nome = nome
        self.email = email
        self.fone = fone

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
        self.__email = valor.strip().lower()

    @property
    def fone(self): return self.__fone
    @fone.setter
    def fone(self, valor):
        self.__fone = str(valor).strip()

    def __str__(self):
        return f"ID: {self.id} | {self.nome} | {self.email} | {self.fone}"
