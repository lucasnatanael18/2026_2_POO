from datetime import datetime
from service import Service
from produto import Produto
from venda import Venda
from venda_item import VendaItem
from venda_dao import VendaDAO
from venda_item_dao import VendaItemDAO
from usuario_dao import UsuarioDAO


class ServiceLista10:
    """Serviços novos da Lista 10. Reutiliza a Service original da Lista 07."""

    @staticmethod
    def abrir_conta(nome, email, fone, senha):
        email = email.strip().lower()
        if not nome.strip() or not email or not fone.strip() or not senha:
            return False, "Preencha todos os campos."
        if email == "admin":
            return False, "O e-mail 'admin' é reservado ao administrador."
        if any(c.email.strip().lower() == email for c in Service.cliente_listar()):
            return False, "Já existe um cliente cadastrado com esse e-mail."
        Service.cliente_inserir(nome.strip(), email, fone.strip())
        if not UsuarioDAO.cadastrar(email, senha, "cliente"):
            return False, "Não foi possível criar as credenciais."
        return True, "Conta criada com sucesso."

    @staticmethod
    def entrar(email, senha):
        email = email.strip().lower()
        cliente = next(
            (c for c in Service.cliente_listar() if c.email.strip().lower() == email),
            None,
        )
        if cliente is None:
            return None
        perfil = UsuarioDAO.autenticar(email, senha)
        if perfil is None:
            return None
        if email == "admin":
            perfil = "admin"
        return {"id": cliente.id, "nome": cliente.nome, "email": cliente.email, "perfil": perfil}

    @staticmethod
    def inicializar_admin():
        """Cria a conta administrativa inicial, caso ainda não exista."""
        admin = next(
            (c for c in Service.cliente_listar() if c.email.strip().lower() == "admin"),
            None,
        )
        if admin is None:
            Service.cliente_inserir("Administrador", "admin", "0000")
        if "admin" not in UsuarioDAO.usuarios:
            UsuarioDAO.cadastrar("admin", "admin", "admin")

    @staticmethod
    def venda_comprar(id_cliente, carrinho):
        if not carrinho:
            return False, "O carrinho está vazio."

        itens_para_venda = []
        total = 0.0
        for registro in carrinho:
            produto = Service.produto_listar_id(int(registro["id_produto"]))
            quantidade = int(registro["quantidade"])
            if produto is None:
                return False, "Um produto do carrinho não está mais cadastrado."
            if quantidade <= 0:
                return False, "A quantidade precisa ser maior que zero."
            if produto.estoque < quantidade:
                return False, f"Estoque insuficiente para {produto.descricao}."
            itens_para_venda.append((produto, quantidade))
            total += produto.preco * quantidade

        venda = Venda(0, id_cliente, datetime.now().strftime("%d/%m/%Y %H:%M:%S"), total)
        VendaDAO.inserir(venda)

        for produto, quantidade in itens_para_venda:
            item = VendaItem(
                0, venda.id, produto.id, produto.descricao,
                float(produto.preco), quantidade
            )
            VendaItemDAO.inserir(item)
            Service.produto_atualizar(
                produto.id, produto.descricao, produto.preco,
                produto.estoque - quantidade, produto.id_categoria
            )

        return True, f"Compra realizada! Número do pedido: {venda.id}."

    @staticmethod
    def venda_listar():
        return VendaDAO.listar()

    @staticmethod
    def venda_listar_cliente(id_cliente):
        return VendaDAO.listar_cliente(id_cliente)

    @staticmethod
    def venda_itens_listar(id_venda):
        return VendaItemDAO.listar_venda(id_venda)
