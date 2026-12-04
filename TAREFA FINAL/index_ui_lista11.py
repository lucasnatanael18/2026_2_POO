import streamlit as st
from service import Service
from service_lista11 import ServiceLista11
from carrinho_dao import CarrinhoDAO
from excecoes import RegraNegocioException
from manter_cliente_ui import ManterClienteUI
from manter_categoria_ui import ManterCategoriaUI
from manter_produto_ui import ManterProdutoUI
from reajustar_produto_ui import ReajustarProdutoUI

class IndexUILista11:
    @staticmethod
    def Main():
        try: IndexUILista11._Main()
        except RegraNegocioException as erro: st.error(str(erro))

    @staticmethod
    def _Main():
        ServiceLista11.inicializar_admin()
        if "usuario" not in st.session_state: st.session_state.usuario=None
        if "carrinho" not in st.session_state: st.session_state.carrinho=[]
        usuario=st.session_state.usuario
        st.sidebar.title("Comércio Eletrônico")
        if usuario is None:
            pagina=st.sidebar.radio("Acesso",["Entrar","Abrir conta"])
            IndexUILista11.Entrar() if pagina=="Entrar" else IndexUILista11.AbrirConta()
            return
        # Recarrega o carrinho persistido para este cliente.
        st.session_state.carrinho=CarrinhoDAO.listar_cliente(usuario["id"])
        st.sidebar.write(f"Olá, **{usuario['nome']}**")
        st.sidebar.caption(f"Perfil: {usuario['perfil'].capitalize()}")
        paginas=( ["Início","Manter clientes","Manter categorias","Manter produtos","Reajustar preços","Listar vendas"]
                  if usuario["perfil"]=="admin" else ["Listar produtos","Visualizar carrinho","Minhas compras"] )
        pagina=st.sidebar.radio("Menu",paginas)
        if st.sidebar.button("Sair do sistema"):
            st.session_state.usuario=None; st.session_state.carrinho=[]; st.rerun()
        if pagina=="Início": st.title("Painel administrativo"); st.write("Gerencie os cadastros e acompanhe as vendas.")
        elif pagina=="Manter clientes": ManterClienteUI.Main()
        elif pagina=="Manter categorias": ManterCategoriaUI.Main()
        elif pagina=="Manter produtos": ManterProdutoUI.Main()
        elif pagina=="Reajustar preços": ReajustarProdutoUI.Main()
        elif pagina=="Listar vendas": IndexUILista11.ListarVendas()
        elif pagina=="Listar produtos": IndexUILista11.ListarProdutos()
        elif pagina=="Visualizar carrinho": IndexUILista11.VisualizarCarrinho()
        elif pagina=="Minhas compras": IndexUILista11.MinhasCompras()

    @staticmethod
    def Entrar():
        st.title("Entrar no sistema")
        with st.form("form_login_lista11"):
            email=st.text_input("E-mail"); senha=st.text_input("Senha",type="password")
            enviar=st.form_submit_button("Entrar")
        if enviar:
            usuario=ServiceLista11.entrar(email,senha)
            if usuario is None: st.error("E-mail ou senha inválidos.")
            else:
                st.session_state.usuario=usuario
                st.session_state.carrinho=CarrinhoDAO.listar_cliente(usuario["id"])
                st.rerun()
        st.caption("Acesso inicial do administrador: e-mail admin / senha admin.")

    @staticmethod
    def AbrirConta():
        st.title("Abrir conta de cliente")
        with st.form("form_abrir_conta_lista11",clear_on_submit=True):
            nome=st.text_input("Nome"); email=st.text_input("E-mail"); fone=st.text_input("Telefone")
            senha=st.text_input("Senha",type="password"); confirmar=st.text_input("Confirmar senha",type="password")
            enviar=st.form_submit_button("Criar conta")
        if enviar:
            if senha!=confirmar: st.error("As senhas não coincidem."); return
            try: ServiceLista11.abrir_conta(nome,email,fone,senha); st.success("Conta criada com sucesso.")
            except RegraNegocioException as erro: st.error(str(erro))

    @staticmethod
    def ListarProdutos():
        st.title("Produtos disponíveis")
        produtos=Service.produto_listar()
        if not produtos: st.info("Não há produtos cadastrados."); return
        for p in produtos:
            categoria=Service.categoria_listar_id(p.id_categoria)
            with st.container(border=True):
                c1,c2,c3=st.columns([3,1,1]); c1.subheader(p.descricao)
                c1.caption(f"Categoria: {categoria.descricao if categoria else 'Não informada'}")
                c2.write(f"**R$ {p.preco:.2f}**"); c2.caption(f"Estoque: {p.estoque}")
                qtd=c3.number_input("Quantidade",min_value=1,max_value=max(1,p.estoque),value=1,step=1,key=f"qtd_l11_{p.id}",disabled=p.estoque<=0)
                if p.estoque<=0: c3.caption("Sem estoque")
                elif c3.button("Adicionar",key=f"add_l11_{p.id}"):
                    carrinho=st.session_state.carrinho
                    existente=next((i for i in carrinho if int(i["id_produto"])==p.id),None)
                    nova=int(qtd)+(int(existente["quantidade"]) if existente else 0)
                    if nova>p.estoque: st.error("A quantidade no carrinho ultrapassa o estoque.")
                    elif existente: existente["quantidade"]=nova
                    else: carrinho.append({"id_produto":p.id,"quantidade":int(qtd)})
                    CarrinhoDAO.salvar_cliente(st.session_state.usuario["id"],carrinho)
                    st.success("Carrinho atualizado.")

    @staticmethod
    def VisualizarCarrinho():
        st.title("Meu carrinho"); carrinho=st.session_state.carrinho
        if not carrinho: st.info("Seu carrinho está vazio."); return
        total=0.0
        for item in list(carrinho):
            p=Service.produto_listar_id(item["id_produto"])
            if p is None: carrinho.remove(item); continue
            subtotal=p.preco*item["quantidade"]; total+=subtotal
            a,b,c,d=st.columns([3,1,1,1]); a.write(p.descricao); b.write(f"{item['quantidade']} un."); c.write(f"R$ {subtotal:.2f}")
            if d.button("Remover",key=f"remover_l11_{p.id}"):
                carrinho.remove(item); CarrinhoDAO.salvar_cliente(st.session_state.usuario["id"],carrinho); st.rerun()
        CarrinhoDAO.salvar_cliente(st.session_state.usuario["id"],carrinho)
        st.divider(); st.subheader(f"Total: R$ {total:.2f}")
        if st.button("Confirmar compra",type="primary"):
            try:
                ok,msg=ServiceLista11.venda_comprar(st.session_state.usuario["id"],carrinho)
                st.session_state.carrinho=[]; st.success(msg); st.rerun()
            except RegraNegocioException as erro: st.error(str(erro))

    @staticmethod
    def MinhasCompras():
        st.title("Minhas compras")
        vendas=ServiceLista11.venda_listar_cliente(st.session_state.usuario["id"])
        if not vendas: st.info("Você ainda não realizou compras."); return
        for v in reversed(vendas):
            with st.expander(f"Pedido #{v.id} — {v.data} — R$ {v.total:.2f}"):
                for i in ServiceLista11.venda_itens_listar(v.id): st.write(f"{i.descricao} — {i.quantidade} x R$ {i.preco:.2f} = R$ {i.subtotal:.2f}")

    @staticmethod
    def ListarVendas():
        st.title("Vendas realizadas"); vendas=ServiceLista11.venda_listar()
        if not vendas: st.info("Nenhuma venda realizada."); return
        clientes={c.id:c for c in Service.cliente_listar()}
        for v in reversed(vendas):
            cliente=clientes.get(v.id_cliente); nome=cliente.nome if cliente else f"Cliente #{v.id_cliente}"
            with st.expander(f"Pedido #{v.id} — {nome} — {v.data} — R$ {v.total:.2f}"):
                for i in ServiceLista11.venda_itens_listar(v.id): st.write(f"{i.descricao} — {i.quantidade} x R$ {i.preco:.2f} = R$ {i.subtotal:.2f}")
