import streamlit as st
from service import Service
from excecoes import RegraNegocioException
from manter_cliente_ui import ManterClienteUI
from manter_categoria_ui import ManterCategoriaUI
from manter_produto_ui import ManterProdutoUI
from reajustar_produto_ui import ReajustarProdutoUI


def tela_login():
    st.title("Comércio Eletrônico")
    escolha = st.radio("Acesso", ["Entrar", "Abrir conta"], horizontal=True)
    if escolha == "Entrar":
        with st.form("login"):
            email = st.text_input("E-mail")
            senha = st.text_input("Senha", type="password")
            enviar = st.form_submit_button("Entrar")
        if enviar:
            try:
                usuario = Service.entrar(email, senha)
                if usuario is None:
                    st.error("E-mail ou senha inválidos.")
                else:
                    st.session_state.usuario = usuario
                    st.rerun()
            except RegraNegocioException as erro:
                st.error(str(erro))
    else:
        with st.form("cadastro"):
            nome = st.text_input("Nome")
            email = st.text_input("E-mail")
            fone = st.text_input("Telefone")
            senha = st.text_input("Senha", type="password")
            confirmar = st.text_input("Confirmar senha", type="password")
            enviar = st.form_submit_button("Criar conta")
        if enviar:
            if senha != confirmar:
                st.error("As senhas não coincidem.")
            else:
                try:
                    Service.abrir_conta(nome, email, fone, senha)
                    st.success("Conta criada com sucesso. Faça login.")
                except RegraNegocioException as erro:
                    st.error(str(erro))


def admin_menu(usuario):
    st.sidebar.title("Painel administrativo")
    st.sidebar.write(f"Olá, {usuario['nome']}")
    pagina = st.sidebar.radio("Menu", [
        "Início", "Manter clientes", "Manter categorias", "Manter produtos",
        "Reajustar preços", "Vendas"
    ])
    if pagina == "Início":
        st.title("Painel administrativo")
        c1, c2, c3 = st.columns(3)
        c1.metric("Clientes", len(Service.cliente_listar()))
        c2.metric("Categorias", len(Service.categoria_listar()))
        c3.metric("Produtos", len(Service.produto_listar()))
    elif pagina == "Manter clientes":
        try: ManterClienteUI.Main()
        except RegraNegocioException as erro: st.error(str(erro))
    elif pagina == "Manter categorias":
        try: ManterCategoriaUI.Main()
        except RegraNegocioException as erro: st.error(str(erro))
    elif pagina == "Manter produtos":
        try: ManterProdutoUI.Main()
        except RegraNegocioException as erro: st.error(str(erro))
    elif pagina == "Reajustar preços":
        try: ReajustarProdutoUI.Main()
        except RegraNegocioException as erro: st.error(str(erro))
    elif pagina == "Vendas":
        st.title("Vendas realizadas")
        vendas = Service.venda_listar()
        if not vendas:
            st.info("Nenhuma venda realizada.")
        for venda in reversed(vendas):
            cliente = Service.cliente_listar_id(venda.id_cliente)
            nome = cliente.nome if cliente else f"Cliente {venda.id_cliente}"
            with st.expander(f"Venda #{venda.id} | {nome} | R$ {venda.total:.2f}"):
                for item in Service.venda_itens_listar(venda.id):
                    st.write(item)


def cliente_menu(usuario):
    st.sidebar.title("Área do cliente")
    st.sidebar.write(f"Olá, {usuario['nome']}")
    pagina = st.sidebar.radio("Menu", ["Produtos", "Carrinho", "Minhas compras"])
    if pagina == "Produtos":
        st.title("Produtos disponíveis")
        produtos = Service.produto_listar()
        if not produtos:
            st.info("Nenhum produto cadastrado.")
        for produto in produtos:
            categoria = Service.categoria_listar_id(produto.id_categoria)
            c1, c2, c3 = st.columns([3, 1, 1])
            c1.write(f"**{produto.descricao}**")
            c1.caption(categoria.descricao if categoria else "")
            c2.write(f"R$ {produto.preco:.2f}")
            c2.caption(f"Estoque: {produto.estoque}")
            quantidade = c3.number_input(
                "Quantidade", min_value=1, max_value=max(1, produto.estoque),
                value=1, key=f"qtd_{produto.id}", disabled=produto.estoque == 0
            )
            if c3.button("Adicionar", key=f"add_{produto.id}", disabled=produto.estoque == 0):
                try:
                    Service.carrinho_adicionar(usuario["id"], produto.id, quantidade)
                    st.success("Produto adicionado ao carrinho.")
                    st.rerun()
                except RegraNegocioException as erro:
                    st.error(str(erro))
    elif pagina == "Carrinho":
        st.title("Meu carrinho")
        itens = Service.carrinho_listar(usuario["id"])
        total = 0.0
        if not itens:
            st.info("Seu carrinho está vazio.")
        for item in itens:
            produto = Service.produto_listar_id(item.id_produto)
            if produto is None:
                continue
            subtotal = produto.preco * item.quantidade
            total += subtotal
            c1, c2, c3 = st.columns([3, 1, 1])
            c1.write(produto.descricao)
            c2.write(f"{item.quantidade} un. — R$ {subtotal:.2f}")
            if c3.button("Remover", key=f"remove_{produto.id}"):
                Service.carrinho_remover(usuario["id"], produto.id)
                st.rerun()
        st.subheader(f"Total: R$ {total:.2f}")
        if itens and st.button("Confirmar compra", type="primary"):
            try:
                venda = Service.venda_comprar(usuario["id"])
                st.success(f"Compra realizada! Pedido #{venda.id}.")
                st.rerun()
            except RegraNegocioException as erro:
                st.error(str(erro))
    else:
        st.title("Minhas compras")
        vendas = Service.venda_listar_cliente(usuario["id"])
        if not vendas:
            st.info("Você ainda não realizou compras.")
        for venda in reversed(vendas):
            with st.expander(f"Pedido #{venda.id} — {venda.data} — R$ {venda.total:.2f}"):
                for item in Service.venda_itens_listar(venda.id):
                    st.write(item)


def main():
    st.set_page_config(page_title="Comércio Eletrônico", page_icon="🛒", layout="wide")
    Service.inicializar_admin()
    if "usuario" not in st.session_state:
        st.session_state.usuario = None
    usuario = st.session_state.usuario
    if usuario is None:
        tela_login()
        return
    if st.sidebar.button("Sair do sistema"):
        st.session_state.usuario = None
        st.rerun()
    if usuario["perfil"] == "admin":
        admin_menu(usuario)
    else:
        cliente_menu(usuario)


if __name__ == "__main__":
    main()
