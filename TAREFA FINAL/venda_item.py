class VendaItem:
    def __init__(self, id, id_venda, id_produto, descricao, preco, quantidade):
        self.id = id
        self.id_venda = id_venda
        self.id_produto = id_produto
        self.descricao = descricao
        self.preco = preco
        self.quantidade = quantidade
        self.subtotal = preco * quantidade

    def __str__(self):
        return (
            f"{self.descricao} | {self.quantidade} x R$ {self.preco:.2f} "
            f"= R$ {self.subtotal:.2f}"
        )
