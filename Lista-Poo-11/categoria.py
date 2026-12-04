from excecoes import RegraNegocioException

class Categoria:
    def __init__(self, id, descricao):
        self.id = id
        self.descricao = descricao

    @property
    def id(self): return self.__id
    @id.setter
    def id(self, valor): self.__id = valor

    @property
    def descricao(self): return self.__descricao
    @descricao.setter
    def descricao(self, valor):
        if not isinstance(valor, str) or not valor.strip():
            raise RegraNegocioException("A descrição da categoria não pode ficar vazia.")
        self.__descricao = valor.strip()

    def __str__(self): return f"ID: {self.id} | Descrição: {self.descricao}"
