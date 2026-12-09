from excecoes import RegraNegocioException


class VendaItem:
    def __init__(self, id, id_venda, id_produto, descricao, preco, quantidade, imagem=None):
        self.id = id
        self.id_venda = id_venda
        self.id_produto = id_produto
        self.descricao = descricao
        self.preco = float(preco)
        self.quantidade = int(quantidade)
        self.imagem = imagem
        if self.preco < 0 or self.quantidade < 0:
            raise RegraNegocioException("Preço e quantidade do item não podem ser negativos.")
        self.subtotal = self.preco * self.quantidade

    def __str__(self):
        return f"{self.descricao} | {self.quantidade} x R$ {self.preco:.2f} = R$ {self.subtotal:.2f}"
