from excecoes import RegraNegocioException

class Produto:
    def __init__(self, id, descricao, preco, estoque, id_categoria):
        self.id = id
        self.descricao = descricao
        self.preco = preco
        self.estoque = estoque
        self.id_categoria = id_categoria

    @property
    def id(self): return self.__id
    @id.setter
    def id(self, valor): self.__id = valor

    @property
    def descricao(self): return self.__descricao
    @descricao.setter
    def descricao(self, valor):
        if not isinstance(valor, str) or not valor.strip():
            raise RegraNegocioException("A descrição do produto não pode ficar vazia.")
        self.__descricao = valor.strip()

    @property
    def preco(self): return self.__preco
    @preco.setter
    def preco(self, valor):
        try: valor = float(valor)
        except (TypeError, ValueError): raise RegraNegocioException("O preço do produto deve ser numérico.")
        if valor < 0: raise RegraNegocioException("O preço do produto não pode ser negativo.")
        self.__preco = valor

    @property
    def estoque(self): return self.__estoque
    @estoque.setter
    def estoque(self, valor):
        try: valor = int(valor)
        except (TypeError, ValueError): raise RegraNegocioException("O estoque deve ser um número inteiro.")
        if valor < 0: raise RegraNegocioException("O estoque do produto não pode ser negativo.")
        self.__estoque = valor

    @property
    def id_categoria(self): return self.__id_categoria
    @id_categoria.setter
    def id_categoria(self, valor): self.__id_categoria = valor

    def __str__(self):
        return (f"ID: {self.id} | Descrição: {self.descricao} | "
                f"Preço: R$ {self.preco:.2f} | Estoque: {self.estoque} | "
                f"ID da categoria: {self.id_categoria}")
