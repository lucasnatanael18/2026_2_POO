class Venda:
    def __init__(self, id, id_cliente, data, total):
        self.id = id
        self.id_cliente = id_cliente
        self.data = data
        self.total = total

    def __str__(self):
        return (
            f"Venda: {self.id} | Cliente: {self.id_cliente} | "
            f"Data: {self.data} | Total: R$ {self.total:.2f}"
        )
