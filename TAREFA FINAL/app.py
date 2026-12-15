import base64
import streamlit as st
from service import Service
from excecoes import RegraNegocioException
from manter_cliente_ui import ManterClienteUI
from manter_categoria_ui import ManterCategoriaUI
from manter_produto_ui import ManterProdutoUI
from reajustar_produto_ui import ReajustarProdutoUI


def imagem_data_uri(upload):
    if upload is None:
        return None
    conteudo = base64.b64encode(upload.getvalue()).decode("ascii")
    return f"data:{upload.type};base64,{conteudo}"


def mostrar_imagem(valor, largura=150):
    if valor:
        # As imagens são persistidas como data URI nos arquivos JSON.
        # Convertemos para bytes antes de enviar ao Streamlit.
        if isinstance(valor, str) and valor.startswith("data:") and "," in valor:
            try:
                valor = base64.b64decode(valor.split(",", 1)[1], validate=True)
            except (ValueError, TypeError):
                st.warning("Não foi possível carregar a imagem deste produto.")
                return
        st.image(valor, width=largura)
    else:
        st.caption("Sem imagem cadastrada")


def tela_login():
    st.title("🛒 Comércio Eletrônico")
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
        perfil = st.radio("Tipo de conta", ["Cliente", "Entregador"], horizontal=True)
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
                    if perfil == "Entregador":
                        Service.abrir_conta_entregador(nome, email, fone, senha)
                    else:
                        Service.abrir_conta(nome, email, fone, senha)
                    st.success("Conta criada. Faça login para continuar.")
                except RegraNegocioException as erro:
                    st.error(str(erro))


def tela_perfil(usuario):
    st.title("Meu perfil")
    with st.form("perfil"):
        nome = st.text_input("Nome", value=usuario["nome"])
        email = st.text_input("E-mail", value=usuario["email"])
        fone = st.text_input("Telefone", value=usuario.get("fone", ""))
        enviar = st.form_submit_button("Salvar alterações")
    if enviar:
        try:
            if usuario["perfil"] == "entregador":
                Service.perfil_entregador_atualizar(usuario["id"], nome, email, fone)
            else:
                Service.cliente_atualizar(usuario["id"], nome, email, fone)
            usuario.update(nome=nome, email=email, fone=fone)
            st.success("Perfil atualizado.")
        except RegraNegocioException as erro:
            st.error(str(erro))


def tela_produtos_cliente(usuario):
    st.title("Produtos disponíveis")
    produtos = Service.produto_listar()
    if not produtos:
        st.info("Nenhum produto cadastrado.")
    for produto in produtos:
        with st.container(border=True):
            col_img, col_info, col_buy = st.columns([1, 3, 1])
            with col_img:
                mostrar_imagem(produto.imagem)
            with col_info:
                st.subheader(produto.descricao)
                categoria = Service.categoria_listar_id(produto.id_categoria)
                st.caption(categoria.descricao if categoria else "")
                st.write(f"**R$ {produto.preco:.2f}** · Estoque: {produto.estoque}")
                avaliacoes = Service.avaliacao_listar_produto(produto.id)
                if avaliacoes:
                    media = sum(a.nota for a in avaliacoes) / len(avaliacoes)
                    st.caption(f"⭐ {media:.1f}/5 ({len(avaliacoes)} avaliação(ões))")
                    with st.expander("Ver avaliações e comentários"):
                        for avaliacao in avaliacoes:
                            cliente_avaliador = Service.cliente_listar_id(avaliacao.id_cliente)
                            nome_avaliador = (
                                cliente_avaliador.nome
                                if cliente_avaliador
                                else "Cliente não identificado"
                            )
                            if nome_avaliador and nome_avaliador.strip() and nome_avaliador != "Cliente não identificado":
                                st.write(f"**{nome_avaliador}**")
                            st.write(f"⭐ {avaliacao.nota}/5")
                            if avaliacao.comentario and avaliacao.comentario.strip():
                                st.write(avaliacao.comentario)
                            else:
                                st.caption("Esta avaliação não possui comentário.")
                            st.divider()
            with col_buy:
                qtd = st.number_input("Qtd.", min_value=1, max_value=max(1, produto.estoque), key=f"qtd_{produto.id}", disabled=produto.estoque == 0)
                if st.button("Adicionar", key=f"add_{produto.id}", disabled=produto.estoque == 0):
                    try:
                        Service.carrinho_adicionar(usuario["id"], produto.id, qtd)
                        st.success("Adicionado ao carrinho.")
                    except RegraNegocioException as erro:
                        st.error(str(erro))


def tela_carrinho(usuario):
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
        a, b, c = st.columns([1, 4, 1])
        with a: mostrar_imagem(produto.imagem, 100)
        with b:
            st.write(f"**{produto.descricao}**")
            st.write(f"{item.quantidade} × R$ {produto.preco:.2f} = R$ {subtotal:.2f}")
        with c:
            if st.button("Remover", key=f"remove_{produto.id}"):
                Service.carrinho_remover(usuario["id"], produto.id); st.rerun()
    st.subheader(f"Total: R$ {total:.2f}")
    if itens and st.button("Finalizar compra", type="primary"):
        try:
            venda = Service.venda_comprar(usuario["id"])
            st.success(f"Pedido #{venda.id} realizado! Acompanhe em Minhas compras.")
            st.rerun()
        except RegraNegocioException as erro: st.error(str(erro))


def tela_compras(usuario):
    st.title("Minhas compras")
    vendas = Service.venda_listar_cliente(usuario["id"])
    if not vendas: st.info("Você ainda não realizou compras.")
    for venda in reversed(vendas):
        with st.expander(f"Pedido #{venda.id} · {venda.data} · R$ {venda.total:.2f} · {venda.situacao}"):
            st.write(f"**Situação da entrega:** {venda.situacao}")
            for item in Service.venda_itens_listar(venda.id):
                a,b=st.columns([1,5])
                with a: mostrar_imagem(item.imagem,100)
                with b: st.write(f"**{item.descricao}** — {item.quantidade} × R$ {item.preco:.2f} = R$ {item.subtotal:.2f}")
            comprados = {i.id_produto for i in Service.venda_itens_listar(venda.id)}
            for pid in comprados:
                produto=Service.produto_listar_id(pid)
                if produto and not any(a.id_cliente==usuario["id"] and a.id_produto==pid for a in Service.avaliacao_listar_produto(pid)):
                    with st.form(f"avaliar_{venda.id}_{pid}"):
                        st.caption(f"Avaliar: {produto.descricao}")
                        nota=st.select_slider("Nota",options=[1,2,3,4,5],value=5,key=f"nota_{venda.id}_{pid}")
                        comentario=st.text_input("Comentário (opcional)",key=f"coment_{venda.id}_{pid}")
                        if st.form_submit_button("Enviar avaliação"):
                            try: Service.avaliacao_inserir(usuario["id"],pid,nota,comentario); st.success("Avaliação registrada."); st.rerun()
                            except RegraNegocioException as erro: st.error(str(erro))


def admin_menu(usuario):
    st.sidebar.title("Painel administrativo")
    st.sidebar.write(f"Olá, {usuario['nome']}")
    pagina = st.sidebar.radio("Menu", ["Início", "Clientes", "Categorias", "Produtos", "Reajustar preços", "Entregadores", "Distribuir entrega", "Listar vendas"])
    if pagina == "Início":
        st.title("Painel administrativo")
        cols=st.columns(4)
        for c,label,n in zip(cols,["Clientes","Categorias","Produtos","Entregadores"],[len(Service.cliente_listar()),len(Service.categoria_listar()),len(Service.produto_listar()),len(Service.entregador_listar())]): c.metric(label,n)
    elif pagina == "Clientes": ManterClienteUI.Main()
    elif pagina == "Categorias": ManterCategoriaUI.Main()
    elif pagina == "Produtos": ManterProdutoUI.Main()
    elif pagina == "Reajustar preços": ReajustarProdutoUI.Main()
    elif pagina == "Entregadores":
        st.title("Cadastro de entregadores")
        acao=st.radio("Operação",["Listar","Cadastrar","Atualizar","Excluir"],horizontal=True)
        entregadores=Service.entregador_listar()
        if acao=="Listar":
            st.dataframe([{"ID":e.id,"Nome":e.nome,"E-mail":e.email,"Telefone":e.fone} for e in entregadores],use_container_width=True)
        elif acao=="Cadastrar":
            with st.form("novo_entregador"):
                nome=st.text_input("Nome"); email=st.text_input("E-mail"); fone=st.text_input("Telefone"); senha=st.text_input("Senha",type="password")
                ok=st.form_submit_button("Cadastrar")
            if ok:
                try: Service.entregador_inserir(nome,email,fone,senha); st.success("Entregador cadastrado."); st.rerun()
                except RegraNegocioException as erro: st.error(str(erro))
        elif acao in ("Atualizar","Excluir"):
            if not entregadores: st.info("Nenhum entregador cadastrado.")
            else:
                op={f"{e.id} - {e.nome}":e for e in entregadores}; escolhido=st.selectbox("Entregador",list(op)); e=op[escolhido]
                if acao=="Atualizar":
                    with st.form("editar_entregador"):
                        nome=st.text_input("Nome",e.nome); email=st.text_input("E-mail",e.email); fone=st.text_input("Telefone",e.fone); ok=st.form_submit_button("Salvar")
                    if ok:
                        try: Service.entregador_atualizar(e.id,nome,email,fone); st.success("Dados atualizados."); st.rerun()
                        except RegraNegocioException as erro: st.error(str(erro))
                elif st.button("Excluir entregador",type="primary"):
                    try: Service.entregador_excluir(e.id); st.success("Entregador excluído."); st.rerun()
                    except RegraNegocioException as erro: st.error(str(erro))
    elif pagina == "Distribuir entrega":
        st.title("Distribuir entrega")
        pedidos=[v for v in Service.venda_listar() if v.situacao=="Pedido realizado"]
        entregadores=Service.entregador_listar()
        if not pedidos: st.info("Não há pedidos aguardando distribuição.")
        elif not entregadores: st.warning("Cadastre um entregador antes de distribuir pedidos.")
        else:
            vendas={f"Pedido #{v.id} · Cliente {v.id_cliente} · R$ {v.total:.2f}":v.id for v in pedidos}
            pessoas={f"{e.nome} · {e.email}":e.id for e in entregadores}
            with st.form("distribuir"):
                pedido=st.selectbox("Pedido",list(vendas)); entregador=st.selectbox("Entregador",list(pessoas)); ok=st.form_submit_button("Atribuir pedido")
            if ok:
                try: Service.entrega_distribuir(vendas[pedido],pessoas[entregador]); st.success("Pedido atribuído. Situação alterada para Pedido enviado."); st.rerun()
                except RegraNegocioException as erro: st.error(str(erro))
    elif pagina == "Listar vendas":
        st.title("Vendas e situação das entregas")
        for v in reversed(Service.venda_listar()):
            e=next((x for x in Service.entregadores.listar() if x.id==v.id_entregador),None)
            cliente=Service.cliente_listar_id(v.id_cliente)
            nome_cliente = cliente.nome.strip() if cliente and cliente.nome else ""
            identificacao_cliente = f" · {nome_cliente}" if nome_cliente else ""
            with st.expander(f"Pedido #{v.id}{identificacao_cliente} · R$ {v.total:.2f} · {v.situacao}"):
                st.write(f"Data: {v.data} | Entregador: {e.nome if e else 'Ainda não atribuído'}")
                for item in Service.venda_itens_listar(v.id):
                    a,b=st.columns([1,5])
                    with a: mostrar_imagem(item.imagem,90)
                    with b: st.write(item)


def entregador_menu(usuario):
    st.sidebar.title("Área do entregador")
    st.sidebar.write(f"Olá, {usuario['nome']}")
    pagina=st.sidebar.radio("Menu",["Minhas entregas","Meu perfil"])
    if pagina=="Meu perfil": tela_perfil(usuario); return
    st.title("Minhas entregas")
    entregas=Service.entregas_listar(usuario["id"])
    if not entregas: st.info("Você ainda não possui pedidos atribuídos.")
    for v in entregas:
        cliente=Service.cliente_listar_id(v.id_cliente)
        with st.container(border=True):
            st.subheader(f"Pedido #{v.id} · {v.situacao}")
            if cliente and cliente.nome and cliente.nome.strip():
                st.write(f"Cliente: {cliente.nome} · Data: {v.data} · Total: R$ {v.total:.2f}")
            else:
                st.write(f"Data: {v.data} · Total: R$ {v.total:.2f}")
            for item in Service.venda_itens_listar(v.id): st.write(item)
            if v.situacao=="Pedido enviado" and st.button("Confirmar entrega",key=f"entregue_{v.id}",type="primary"):
                try: Service.entrega_confirmar(v.id,usuario["id"]); st.success("Entrega confirmada!"); st.rerun()
                except RegraNegocioException as erro: st.error(str(erro))


def cliente_menu(usuario):
    st.sidebar.title("Área do cliente")
    st.sidebar.write(f"Olá, {usuario['nome']}")
    pagina=st.sidebar.radio("Menu",["Produtos","Carrinho","Minhas compras","Meu perfil"])
    if pagina=="Produtos": tela_produtos_cliente(usuario)
    elif pagina=="Carrinho": tela_carrinho(usuario)
    elif pagina=="Minhas compras": tela_compras(usuario)
    else: tela_perfil(usuario)


def main():
    st.set_page_config(page_title="Comércio Eletrônico",page_icon="🛒",layout="wide")
    Service.inicializar_admin()
    if "usuario" not in st.session_state: st.session_state.usuario=None
    usuario=st.session_state.usuario
    if usuario is None: tela_login(); return
    if st.sidebar.button("Sair do sistema"):
        st.session_state.usuario=None; st.rerun()
    perfil=usuario["perfil"]
    if perfil=="admin": admin_menu(usuario)
    elif perfil=="entregador": entregador_menu(usuario)
    else: cliente_menu(usuario)

if __name__=="__main__": main()
