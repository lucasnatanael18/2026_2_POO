from datetime import datetime
from service import Service
from venda import Venda
from venda_item import VendaItem
from venda_dao import VendaDAO
from venda_item_dao import VendaItemDAO
from usuario_dao import UsuarioDAO
from carrinho_dao import CarrinhoDAO
from excecoes import RegraNegocioException

class ServiceLista11:
    @staticmethod
    def abrir_conta(nome,email,fone,senha):
        if not isinstance(senha,str) or not senha.strip():
            raise RegraNegocioException("A senha não pode ficar vazia.")
        email=email.strip().lower() if isinstance(email,str) else email
        if email=="admin": raise RegraNegocioException("O e-mail 'admin' é reservado ao administrador.")
        Service.cliente_inserir(nome,email,fone)
        if not UsuarioDAO.cadastrar(email,senha,"cliente"):
            raise RegraNegocioException("Já existem credenciais cadastradas para esse e-mail.")
        return True,"Conta criada com sucesso."

    @staticmethod
    def entrar(email,senha):
        if not isinstance(email,str) or not email.strip() or not isinstance(senha,str) or not senha.strip():
            raise RegraNegocioException("Informe e-mail e senha para entrar.")
        email=email.strip().lower()
        cliente=next((c for c in Service.cliente_listar() if c.email.strip().lower()==email),None)
        if cliente is None or UsuarioDAO.autenticar(email,senha) is None: return None
        perfil="admin" if email=="admin" else "cliente"
        return {"id":cliente.id,"nome":cliente.nome,"email":cliente.email,"perfil":perfil}

    @staticmethod
    def inicializar_admin():
        admin=next((c for c in Service.cliente_listar() if c.email.strip().lower()=="admin"),None)
        if admin is None: Service.cliente_inserir("Administrador","admin","0000")
        if "admin" not in UsuarioDAO.usuarios: UsuarioDAO.cadastrar("admin","admin","admin")

    @staticmethod
    def venda_comprar(id_cliente,carrinho):
        if not carrinho: raise RegraNegocioException("O carrinho está vazio.")
        itens=[]; total=0.0
        for registro in carrinho:
            produto=Service.produto_listar_id(int(registro["id_produto"]))
            quantidade=int(registro["quantidade"])
            if produto is None: raise RegraNegocioException("Um produto do carrinho não está mais cadastrado.")
            if produto.estoque<0: raise RegraNegocioException(f"O produto {produto.descricao} possui estoque negativo e não pode ser vendido.")
            if quantidade<=0: raise RegraNegocioException("A quantidade de cada produto deve ser maior que zero.")
            if produto.estoque<quantidade: raise RegraNegocioException(f"Estoque insuficiente para {produto.descricao}.")
            itens.append((produto,quantidade)); total+=produto.preco*quantidade
        venda=Venda(0,id_cliente,datetime.now().strftime("%d/%m/%Y %H:%M:%S"),total)
        VendaDAO.inserir(venda)
        for produto,quantidade in itens:
            VendaItemDAO.inserir(VendaItem(0,venda.id,produto.id,produto.descricao,produto.preco,quantidade))
            Service.produto_atualizar(produto.id,produto.descricao,produto.preco,produto.estoque-quantidade,produto.id_categoria)
        CarrinhoDAO.remover_cliente(id_cliente)
        return True,f"Compra realizada! Número do pedido: {venda.id}."

    @staticmethod
    def venda_listar(): return VendaDAO.listar()
    @staticmethod
    def venda_listar_cliente(id_cliente): return VendaDAO.listar_cliente(id_cliente)
    @staticmethod
    def venda_itens_listar(id_venda): return VendaItemDAO.listar_venda(id_venda)
