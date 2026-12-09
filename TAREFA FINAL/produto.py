from excecoes import RegraNegocioException


class Produto:
    def __init__(self, id, descricao, preco, estoque, id_categoria, imagem=None):
        self.id = id
        self.descricao = descricao
        self.preco = preco
        self.estoque = estoque
        self.id_categoria = id_categoria
        self.imagem = imagem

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
        except (TypeError, ValueError):
            raise RegraNegocioException("O preço deve ser numérico.")
        if valor < 0:
            raise RegraNegocioException("O preço não pode ser negativo.")
        self.__preco = valor

    @property
    def estoque(self): return self.__estoque
    @estoque.setter
    def estoque(self, valor):
        try: valor = int(valor)
        except (TypeError, ValueError):
            raise RegraNegocioException("O estoque deve ser inteiro.")
        if valor < 0:
            raise RegraNegocioException("O estoque não pode ser negativo.")
        self.__estoque = valor

    def __str__(self):
        return (
            f"ID: {self.id} | {self.descricao} | R$ {self.preco:.2f} | "
            f"Estoque: {self.estoque} | Categoria: {self.id_categoria}"
        )
