import streamlit as st

from service import Service
from service_lista10 import ServiceLista10
from usuario_dao import UsuarioDAO
from manter_cliente_ui import ManterClienteUI
from manter_categoria_ui import ManterCategoriaUI
from manter_produto_ui import ManterProdutoUI
from reajustar_produto_ui import ReajustarProdutoUI


class IndexUILista10:
    @staticmethod
    def Main():
        ServiceLista10.inicializar_admin()

        if "usuario" not in st.session_state:
            st.session_state.usuario = None
        if "carrinho" not in st.session_state:
            st.session_state.carrinho = []

        usuario = st.session_state.usuario
        st.sidebar.title("Comércio Eletrônico")

        if usuario is None:
            pagina = st.sidebar.radio("Acesso", ["Entrar", "Abrir conta"])
            if pagina == "Entrar":
                IndexUILista10.Entrar()
            else:
                IndexUILista10.AbrirConta()
            return

        st.sidebar.write(f"Olá, **{usuario['nome']}**")
        st.sidebar.caption(f"Perfil: {usuario['perfil'].capitalize()}")

        if usuario["perfil"] == "admin":
            paginas = [
                "Início", "Manter clientes", "Manter categorias",
                "Manter produtos", "Reajustar preços", "Listar vendas",
            ]
        else:
            paginas = [
                "Listar produtos", "Visualizar carrinho", "Minhas compras",
            ]

        pagina = st.sidebar.radio("Menu", paginas)
        if st.sidebar.button("Sair do sistema"):
            st.session_state.usuario = None
            st.session_state.carrinho = []
            st.rerun()

        if pagina == "Início":
            st.title("Painel administrativo")
            st.write("Gerencie os cadastros e acompanhe as vendas.")
        elif pagina == "Manter clientes":
            ManterClienteUI.Main()
        elif pagina == "Manter categorias":
            ManterCategoriaUI.Main()
        elif pagina == "Manter produtos":
            ManterProdutoUI.Main()
        elif pagina == "Reajustar preços":
            ReajustarProdutoUI.Main()
        elif pagina == "Listar vendas":
            IndexUILista10.ListarVendas()
        elif pagina == "Listar produtos":
            IndexUILista10.ListarProdutos()
        elif pagina == "Visualizar carrinho":
            IndexUILista10.VisualizarCarrinho()
        elif pagina == "Minhas compras":
            IndexUILista10.MinhasCompras()

    @staticmethod
    def Entrar():
        st.title("Entrar no sistema")
        with st.form("form_login"):
            email = st.text_input("E-mail")
            senha = st.text_input("Senha", type="password")
            enviar = st.form_submit_button("Entrar")
        if enviar:
            usuario = ServiceLista10.entrar(email, senha)
            if usuario is None:
                st.error("E-mail ou senha inválidos.")
            else:
                st.session_state.usuario = usuario
                st.session_state.carrinho = []
                st.rerun()
        st.caption("Acesso inicial do administrador: e-mail admin / senha admin.")

    @staticmethod
    def AbrirConta():
        st.title("Abrir conta de cliente")
        with st.form("form_abrir_conta", clear_on_submit=True):
            nome = st.text_input("Nome")
            email = st.text_input("E-mail")
            fone = st.text_input("Telefone")
            senha = st.text_input("Senha", type="password")
            confirmar = st.text_input("Confirmar senha", type="password")
            enviar = st.form_submit_button("Criar conta")
        if enviar:
            if senha != confirmar:
                st.error("As senhas não coincidem.")
                return
            ok, mensagem = ServiceLista10.abrir_conta(nome, email, fone, senha)
            (st.success if ok else st.error)(mensagem)

    @staticmethod
    def ListarProdutos():
        st.title("Produtos disponíveis")
        produtos = Service.produto_listar()
        if not produtos:
            st.info("Não há produtos cadastrados.")
            return
        for produto in produtos:
            categoria = Service.categoria_listar_id(produto.id_categoria)
            with st.container(border=True):
                col1, col2, col3 = st.columns([3, 1, 1])
                col1.subheader(produto.descricao)
                col1.caption(f"Categoria: {categoria.descricao if categoria else 'Não informada'}")
                col2.write(f"**R$ {produto.preco:.2f}**")
                col2.caption(f"Estoque: {produto.estoque}")
                quantidade = col3.number_input(
                    "Quantidade", min_value=1, max_value=max(1, produto.estoque),
                    value=1, step=1, key=f"qtd_produto_{produto.id}",
                    disabled=produto.estoque <= 0,
                )
                if produto.estoque <= 0:
                    col3.caption("Sem estoque")
                elif col3.button("Adicionar", key=f"add_produto_{produto.id}"):
                    carrinho = st.session_state.carrinho
                    existente = next(
                        (i for i in carrinho if i["id_produto"] == produto.id), None
                    )
                    nova_qtd = quantidade + (existente["quantidade"] if existente else 0)
                    if nova_qtd > produto.estoque:
                        st.error("A quantidade no carrinho ultrapassa o estoque.")
                    elif existente:
                        existente["quantidade"] = nova_qtd
                        st.success("Quantidade atualizada no carrinho.")
                    else:
                        carrinho.append({
                            "id_produto": produto.id, "quantidade": int(quantidade)
                        })
                        st.success("Produto adicionado ao carrinho.")

    @staticmethod
    def VisualizarCarrinho():
        st.title("Meu carrinho")
        carrinho = st.session_state.carrinho
        if not carrinho:
            st.info("Seu carrinho está vazio.")
            return

        total = 0.0
        removidos = []
        for registro in carrinho:
            produto = Service.produto_listar_id(registro["id_produto"])
            if produto is None:
                removidos.append(registro)
                continue
            subtotal = produto.preco * registro["quantidade"]
            total += subtotal
            col1, col2, col3, col4 = st.columns([3, 1, 1, 1])
            col1.write(produto.descricao)
            col2.write(f"{registro['quantidade']} un.")
            col3.write(f"R$ {subtotal:.2f}")
            if col4.button("Remover", key=f"remover_{produto.id}"):
                carrinho.remove(registro)
                st.rerun()

        for registro in removidos:
            carrinho.remove(registro)

        st.divider()
        st.subheader(f"Total: R$ {total:.2f}")
        if st.button("Confirmar compra", type="primary"):
            usuario = st.session_state.usuario
            ok, mensagem = ServiceLista10.venda_comprar(usuario["id"], carrinho)
            if ok:
                st.session_state.carrinho = []
                st.success(mensagem)
                st.rerun()
            else:
                st.error(mensagem)

    @staticmethod
    def MinhasCompras():
        st.title("Minhas compras")
        usuario = st.session_state.usuario
        vendas = ServiceLista10.venda_listar_cliente(usuario["id"])
        if not vendas:
            st.info("Você ainda não realizou compras.")
            return
        for venda in reversed(vendas):
            with st.expander(
                f"Pedido #{venda.id} — {venda.data} — R$ {venda.total:.2f}"
            ):
                for item in ServiceLista10.venda_itens_listar(venda.id):
                    st.write(
                        f"{item.descricao} — {item.quantidade} x "
                        f"R$ {item.preco:.2f} = R$ {item.subtotal:.2f}"
                    )

    @staticmethod
    def ListarVendas():
        st.title("Vendas realizadas")
        vendas = ServiceLista10.venda_listar()
        if not vendas:
            st.info("Nenhuma venda realizada.")
            return
        clientes = {c.id: c for c in Service.cliente_listar()}
        for venda in reversed(vendas):
            cliente = clientes.get(venda.id_cliente)
            nome = cliente.nome if cliente else f"Cliente #{venda.id_cliente}"
            with st.expander(
                f"Pedido #{venda.id} — {nome} — {venda.data} — R$ {venda.total:.2f}"
            ):
                for item in ServiceLista10.venda_itens_listar(venda.id):
                    st.write(
                        f"{item.descricao} — {item.quantidade} x "
                        f"R$ {item.preco:.2f} = R$ {item.subtotal:.2f}"
                    )
