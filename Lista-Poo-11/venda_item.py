from excecoes import RegraNegocioException

class VendaItem:
    def __init__(self, id, id_venda, id_produto, descricao, preco, quantidade):
        self.id = id
        self.id_venda = id_venda
        self.id_produto = id_produto
        self.descricao = descricao
        self.preco = preco
        self.quantidade = quantidade
        self.subtotal = self.preco * self.quantidade

    @property
    def id(self): return self.__id
    @id.setter
    def id(self, valor): self.__id = valor
    @property
    def id_venda(self): return self.__id_venda
    @id_venda.setter
    def id_venda(self, valor): self.__id_venda = valor
    @property
    def id_produto(self): return self.__id_produto
    @id_produto.setter
    def id_produto(self, valor): self.__id_produto = valor
    @property
    def descricao(self): return self.__descricao
    @descricao.setter
    def descricao(self, valor):
        if not isinstance(valor, str) or not valor.strip():
            raise RegraNegocioException("A descrição do item da venda não pode ficar vazia.")
        self.__descricao = valor.strip()
    @property
    def preco(self): return self.__preco
    @preco.setter
    def preco(self, valor):
        try: valor = float(valor)
        except (TypeError, ValueError): raise RegraNegocioException("O preço do item deve ser numérico.")
        if valor < 0: raise RegraNegocioException("O preço do item da venda não pode ser negativo.")
        self.__preco = valor
    @property
    def quantidade(self): return self.__quantidade
    @quantidade.setter
    def quantidade(self, valor):
        try: valor = int(valor)
        except (TypeError, ValueError): raise RegraNegocioException("A quantidade do item deve ser inteira.")
        if valor < 0: raise RegraNegocioException("A quantidade do item da venda não pode ser negativa.")
        self.__quantidade = valor
    @property
    def subtotal(self): return self.__subtotal
    @subtotal.setter
    def subtotal(self, valor): self.__subtotal = float(valor)

    def __str__(self):
        return f"{self.descricao} | {self.quantidade} x R$ {self.preco:.2f} = R$ {self.subtotal:.2f}"
