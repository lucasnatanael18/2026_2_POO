from dao import DAO


class CarrinhoRegistro:
    def __init__(self, id, id_cliente, id_produto, quantidade):
        self.id = id
        self.id_cliente = int(id_cliente)
        self.id_produto = int(id_produto)
        self.quantidade = int(quantidade)


class CarrinhoDAO(DAO):
    def __init__(self, arquivo):
        super().__init__(arquivo)

    def para_dict(self, item):
        return {
            "id": item.id, "id_cliente": item.id_cliente,
            "id_produto": item.id_produto, "quantidade": item.quantidade
        }

    def de_dict(self, d):
        return CarrinhoRegistro(d["id"], d["id_cliente"], d["id_produto"], d["quantidade"])

    def listar_cliente(self, id_cliente):
        return [i for i in self.objetos if i.id_cliente == int(id_cliente)]

    def salvar_cliente(self, id_cliente, itens):
        self.objetos = [i for i in self.objetos if i.id_cliente != int(id_cliente)]
        for item in itens:
            self.inserir(CarrinhoRegistro(
                0, id_cliente, item["id_produto"], item["quantidade"]
            ))
        self.salvar()

    def remover_cliente(self, id_cliente):
        self.objetos = [i for i in self.objetos if i.id_cliente != int(id_cliente)]
        self.salvar()

    def cliente_tem_carrinho(self, id_cliente):
        return bool(self.listar_cliente(id_cliente))

    def produto_em_carrinho(self, id_produto):
        return any(i.id_produto == int(id_produto) for i in self.objetos)
