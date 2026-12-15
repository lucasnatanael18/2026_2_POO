from datetime import datetime
from pathlib import Path

from cliente import Cliente
from categoria import Categoria
from produto import Produto
from venda import Venda
from venda_item import VendaItem
from cliente_dao import ClienteDAO
from categoria_dao import CategoriaDAO
from produto_dao import ProdutoDAO
from venda_dao import VendaDAO
from venda_item_dao import VendaItemDAO
from carrinho_dao import CarrinhoDAO, CarrinhoRegistro
from usuario_dao import UsuarioDAO
from entregador import Entregador
from entregador_dao import EntregadorDAO
from avaliacao import Avaliacao
from avaliacao_dao import AvaliacaoDAO
from excecoes import RegraNegocioException


class Service:
    """Camada de negócio integrada: cadastro, autenticação, carrinho e vendas."""

    BASE = Path(__file__).resolve().parent / "dados"
    clientes = ClienteDAO(BASE / "clientes.json")
    categorias = CategoriaDAO(BASE / "categorias.json")
    produtos = ProdutoDAO(BASE / "produtos.json")
    vendas = VendaDAO(BASE / "vendas.json")
    venda_itens = VendaItemDAO(BASE / "venda_itens.json")
    carrinhos = CarrinhoDAO(BASE / "carrinhos.json")
    usuarios = UsuarioDAO(BASE / "usuarios.json")
    entregadores = EntregadorDAO(BASE / "entregadores.json")
    avaliacoes = AvaliacaoDAO(BASE / "avaliacoes.json")

    @staticmethod
    def _texto(valor, campo):
        if not isinstance(valor, str) or not valor.strip():
            raise RegraNegocioException(f"{campo} não pode ficar vazio.")
        return valor.strip()

    # CLIENTES
    @classmethod
    def cliente_inserir(cls, nome, email, fone):
        nome = cls._texto(nome, "Nome do cliente")
        email = cls._texto(email, "E-mail").lower()
        if any(c.email == email for c in cls.clientes.listar()) or any(e.email == email for e in cls.entregadores.listar()):
            raise RegraNegocioException("Já existe uma conta com esse e-mail.")
        return cls.clientes.inserir(Cliente(0, nome, email, fone))

    @classmethod
    def cliente_listar(cls):
        # Oculta cadastros anonimizados, preservando IDs usados no histórico.
        return [
            cliente for cliente in cls.clientes.listar()
            if not (
                cliente.email
                and cliente.email.startswith("conta-excluida-")
                and cliente.email.endswith("@invalido.local")
            )
        ]

    @classmethod
    def cliente_listar_id(cls, id): return cls.clientes.listar_id(id)

    @classmethod
    def cliente_atualizar(cls, id, nome, email, fone):
        nome = cls._texto(nome, "Nome do cliente")
        email = cls._texto(email, "E-mail").lower()
        if any(c.id != int(id) and c.email == email for c in cls.clientes.listar()):
            raise RegraNegocioException("Outro cliente já utiliza esse e-mail.")
        if any(e.email == email for e in cls.entregadores.listar()):
            raise RegraNegocioException("Este e-mail pertence a um entregador.")
        cliente_atual = cls.clientes.listar_id(id)
        if cliente_atual is None:
            raise RegraNegocioException("Cliente não encontrado.")
        email_antigo = cliente_atual.email
        if not cls.clientes.atualizar(Cliente(int(id), nome, email, fone)):
            raise RegraNegocioException("Cliente não encontrado.")
        if email_antigo != email and email_antigo in cls.usuarios.usuarios:
            cls.usuarios.usuarios[email] = cls.usuarios.usuarios.pop(email_antigo)
            cls.usuarios.salvar()
        return True

    @classmethod
    def cliente_excluir(cls, id):
        cliente = cls.clientes.listar_id(id)
        if cliente is None:
            raise RegraNegocioException("Cliente não encontrado.")

        if cls.carrinhos.cliente_tem_carrinho(id):
            raise RegraNegocioException("Cliente possui produtos no carrinho.")

        vendas_cliente = cls.vendas.listar_cliente(id)
        if any(v.situacao != "Pedido entregue" for v in vendas_cliente):
            raise RegraNegocioException(
                "O cliente possui pedidos que ainda não foram entregues."
            )

        # Remove as credenciais para impedir novos logins com a conta excluída.
        cls.usuarios.usuarios.pop(cliente.email, None)
        cls.usuarios.salvar()

        # Anonimiza o cadastro, em vez de apagar seu ID: vendas e avaliações
        # continuam vinculadas corretamente para preservar o histórico da loja.
        cliente_anonimizado = Cliente(
            cliente.id,
            "Conta excluída",
            f"conta-excluida-{cliente.id}@invalido.local",
            "",
        )
        cls.clientes.atualizar(cliente_anonimizado)
        return True

    # CATEGORIAS
    @classmethod
    def categoria_inserir(cls, descricao):
        descricao = cls._texto(descricao, "Descrição da categoria")
        if any(c.descricao.casefold() == descricao.casefold() for c in cls.categorias.listar()):
            raise RegraNegocioException("Já existe categoria com essa descrição.")
        return cls.categorias.inserir(Categoria(0, descricao))

    @classmethod
    def categoria_listar(cls): return cls.categorias.listar()

    @classmethod
    def categoria_listar_id(cls, id): return cls.categorias.listar_id(id)

    @classmethod
    def categoria_atualizar(cls, id, descricao):
        descricao = cls._texto(descricao, "Descrição da categoria")
        if any(c.id != int(id) and c.descricao.casefold() == descricao.casefold()
               for c in cls.categorias.listar()):
            raise RegraNegocioException("Já existe outra categoria com essa descrição.")
        if not cls.categorias.atualizar(Categoria(int(id), descricao)):
            raise RegraNegocioException("Categoria não encontrada.")
        return True

    @classmethod
    def categoria_excluir(cls, id):
        # Só impede a exclusão quando ainda existem produtos ativos vinculados.
        # Produtos arquivados (já removidos do catálogo) não devem bloquear
        # a exclusão da categoria; seus dados históricos permanecem preservados.
        if any(p.id_categoria == int(id) for p in cls.produto_listar()):
            raise RegraNegocioException(
                "Não é possível excluir categoria com produtos ativos vinculados."
            )
        if not cls.categorias.excluir(id):
            raise RegraNegocioException("Categoria não encontrada.")
        return True

    # PRODUTOS
    @classmethod
    def produto_inserir(cls, descricao, preco, estoque, id_categoria, imagem=None):
        descricao = cls._texto(descricao, "Descrição do produto")
        if any(p.descricao.casefold() == descricao.casefold() for p in cls.produto_listar()):
            raise RegraNegocioException("Já existe produto com essa descrição.")
        if cls.categorias.listar_id(id_categoria) is None:
            raise RegraNegocioException("Categoria não encontrada.")
        return cls.produtos.inserir(Produto(0, descricao, preco, estoque, int(id_categoria), imagem))

    @classmethod
    def produto_listar(cls):
        # Produtos removidos do catálogo ficam ocultos, mas seus IDs e dados
        # permanecem salvos para preservar vendas e avaliações antigas.
        return [
            produto for produto in cls.produtos.listar()
            if not produto.descricao.startswith("[produto-excluido]")
        ]

    @classmethod
    def produto_listar_id(cls, id):
        produto = cls.produtos.listar_id(id)
        if produto is not None and produto.descricao.startswith("[produto-excluido]"):
            return None
        return produto

    @classmethod
    def produto_atualizar(cls, id, descricao, preco, estoque, id_categoria, imagem=None):
        descricao = cls._texto(descricao, "Descrição do produto")
        if any(p.id != int(id) and p.descricao.casefold() == descricao.casefold()
               for p in cls.produto_listar()):
            raise RegraNegocioException("Já existe outro produto com essa descrição.")
        if cls.categorias.listar_id(id_categoria) is None:
            raise RegraNegocioException("Categoria não encontrada.")
        produto_atual = cls.produtos.listar_id(id)
        if produto_atual is None:
            raise RegraNegocioException("Produto não encontrado.")
        imagem_final = imagem if imagem is not None else produto_atual.imagem
        if not cls.produtos.atualizar(Produto(int(id), descricao, preco, estoque, int(id_categoria), imagem_final)):
            raise RegraNegocioException("Produto não encontrado.")
        return True

    @classmethod
    def produto_excluir(cls, id):
        produto = cls.produtos.listar_id(id)
        if produto is None or produto.descricao.startswith("[produto-excluido]"):
            raise RegraNegocioException("Produto não encontrado.")

        if cls.carrinhos.produto_em_carrinho(id):
            raise RegraNegocioException("Produto presente em carrinho ativo.")

        possui_historico = any(
            item.id_produto == int(id) for item in cls.venda_itens.listar()
        )

        if possui_historico:
            # Oculta o produto do catálogo sem apagar o registro necessário
            # para manter vendas e avaliações antigas vinculadas ao ID.
            produto_arquivado = Produto(
                produto.id,
                f"[produto-excluido] {produto.descricao}",
                produto.preco,
                produto.estoque,
                produto.id_categoria,
                produto.imagem,
            )
            cls.produtos.atualizar(produto_arquivado)
        else:
            if not cls.produtos.excluir(id):
                raise RegraNegocioException("Produto não encontrado.")
        return True

    @classmethod
    def produto_reajustar(cls, percentual):
        try: percentual = float(percentual)
        except (TypeError, ValueError):
            raise RegraNegocioException("Informe um percentual válido.")
        if percentual == 0:
            raise RegraNegocioException("O percentual de reajuste não pode ser zero.")
        if percentual <= -100:
            raise RegraNegocioException("O percentual não pode ser igual ou inferior a -100%.")
        cls.produtos.reajustar(percentual)

    # CONTAS E SESSÃO
    @classmethod
    def inicializar_admin(cls):
        admin = next((c for c in cls.clientes.listar() if c.email == "admin"), None)
        if admin is None:
            admin = cls.clientes.inserir(Cliente(0, "Administrador", "admin", "0000"))
        if "admin" not in cls.usuarios.usuarios:
            cls.usuarios.cadastrar("admin", "admin", "admin")

    @classmethod
    def abrir_conta(cls, nome, email, fone, senha):
        senha = cls._texto(senha, "Senha")
        email = cls._texto(email, "E-mail").lower()
        if email == "admin":
            raise RegraNegocioException("O e-mail 'admin' é reservado.")
        perfil = "cliente"
        if email in cls.usuarios.usuarios:
            raise RegraNegocioException("Já existe uma conta com esse e-mail.")
        cliente = cls.cliente_inserir(nome, email, fone)
        if not cls.usuarios.cadastrar(email, senha, perfil):
            cls.clientes.excluir(cliente.id)
            raise RegraNegocioException("Já existe uma conta com esse e-mail.")
        return True

    @classmethod
    def abrir_conta_entregador(cls, nome, email, fone, senha):
        nome=cls._texto(nome,"Nome"); email=cls._texto(email,"E-mail").lower(); senha=cls._texto(senha,"Senha")
        if email == "admin" or email in cls.usuarios.usuarios or any(c.email==email for c in cls.clientes.listar()) or any(e.email==email for e in cls.entregadores.listar()):
            raise RegraNegocioException("Este e-mail já está cadastrado.")
        entregador=cls.entregadores.inserir(Entregador(0,nome,email,fone))
        if not cls.usuarios.cadastrar(email,senha,"entregador"):
            cls.entregadores.excluir(entregador.id)
            raise RegraNegocioException("Não foi possível criar a conta.")
        return entregador

    @classmethod
    def entrar(cls, email, senha):
        email = cls._texto(email, "E-mail").lower()
        senha = cls._texto(senha, "Senha")
        perfil = cls.usuarios.autenticar(email, senha)
        if perfil is None: return None
        if perfil == "entregador":
            pessoa=next((e for e in cls.entregadores.listar() if e.email==email),None)
        else:
            pessoa=next((c for c in cls.clientes.listar() if c.email==email),None)
        if pessoa is None: return None
        return {"id":pessoa.id,"nome":pessoa.nome,"email":pessoa.email,"perfil":perfil,"fone":pessoa.fone}

    # CARRINHO E VENDAS
    @classmethod
    def carrinho_listar(cls, id_cliente):
        return cls.carrinhos.listar_cliente(id_cliente)

    @classmethod
    def carrinho_adicionar(cls, id_cliente, id_produto, quantidade):
        produto = cls.produto_listar_id(id_produto)
        quantidade = int(quantidade)
        if produto is None: raise RegraNegocioException("Produto não encontrado.")
        if quantidade <= 0: raise RegraNegocioException("Quantidade deve ser maior que zero.")
        itens = cls.carrinhos.listar_cliente(id_cliente)
        existente = next((i for i in itens if i.id_produto == int(id_produto)), None)
        total = quantidade + (existente.quantidade if existente else 0)
        if total > produto.estoque:
            raise RegraNegocioException("Quantidade solicitada supera o estoque.")
        if existente:
            existente.quantidade = total
            cls.carrinhos.salvar()
        else:
            cls.carrinhos.inserir(
                CarrinhoRegistro(0, id_cliente, id_produto, quantidade)
            )

    @classmethod
    def carrinho_remover(cls, id_cliente, id_produto):
        cls.carrinhos.objetos = [
            i for i in cls.carrinhos.objetos
            if not (i.id_cliente == int(id_cliente) and i.id_produto == int(id_produto))
        ]
        cls.carrinhos.salvar()

    @classmethod
    def venda_comprar(cls, id_cliente):
        itens_carrinho = cls.carrinhos.listar_cliente(id_cliente)
        if not itens_carrinho:
            raise RegraNegocioException("O carrinho está vazio.")
        produtos_e_quantidades = []
        total = 0.0
        for item in itens_carrinho:
            produto = cls.produto_listar_id(item.id_produto)
            if produto is None:
                raise RegraNegocioException("Produto do carrinho não está cadastrado.")
            if produto.estoque < item.quantidade:
                raise RegraNegocioException(f"Estoque insuficiente para {produto.descricao}.")
            produtos_e_quantidades.append((produto, item.quantidade))
            total += produto.preco * item.quantidade

        venda = cls.vendas.inserir(Venda(
            0, int(id_cliente), datetime.now().strftime("%d/%m/%Y %H:%M:%S"), total
        ))
        for produto, quantidade in produtos_e_quantidades:
            cls.venda_itens.inserir(VendaItem(
                0, venda.id, produto.id, produto.descricao, produto.preco, quantidade, produto.imagem
            ))
            produto.estoque -= quantidade
            cls.produtos.salvar()
        cls.carrinhos.remover_cliente(id_cliente)
        return venda

    @classmethod
    def venda_listar(cls): return cls.vendas.listar()

    @classmethod
    def venda_listar_cliente(cls, id_cliente): return cls.vendas.listar_cliente(id_cliente)

    @classmethod
    def venda_itens_listar(cls, id_venda): return cls.venda_itens.listar_venda(id_venda)

    # ENTREGADORES E LOGÍSTICA
    @classmethod
    def entregador_listar(cls):
        # Oculta entregadores excluídos do cadastro, preservando seus IDs
        # para que o histórico de entregas continue íntegro.
        return [
            entregador for entregador in cls.entregadores.listar()
            if not (
                entregador.email
                and entregador.email.startswith("entregador-excluido-")
                and entregador.email.endswith("@invalido.local")
            )
        ]

    @classmethod
    def entregador_inserir(cls,nome,email,fone,senha): return cls.abrir_conta_entregador(nome,email,fone,senha)

    @classmethod
    def entregador_atualizar(cls,id,nome,email,fone):
        atual=cls.entregadores.listar_id(id)
        if atual is None: raise RegraNegocioException("Entregador não encontrado.")
        email=cls._texto(email,"E-mail").lower()
        if any(e.id!=int(id) and e.email==email for e in cls.entregadores.listar()) or any(c.email==email for c in cls.clientes.listar()): raise RegraNegocioException("E-mail já cadastrado.")
        email_antigo=atual.email
        atual.nome=cls._texto(nome,"Nome"); atual.email=email; atual.fone=str(fone or "")
        cls.entregadores.salvar()
        if email_antigo != email and email_antigo in cls.usuarios.usuarios:
            cls.usuarios.usuarios[email]=cls.usuarios.usuarios.pop(email_antigo); cls.usuarios.salvar()
        return True

    @classmethod
    def entregador_excluir(cls, id):
        e = cls.entregadores.listar_id(id)
        if e is None or (
            e.email
            and e.email.startswith("entregador-excluido-")
            and e.email.endswith("@invalido.local")
        ):
            raise RegraNegocioException("Entregador não encontrado.")

        # Remove o acesso à conta, mas mantém o registro e o ID para preservar
        # a identificação do entregador nas vendas e no histórico de entregas.
        email_antigo = e.email
        cls.usuarios.usuarios.pop(email_antigo, None)
        cls.usuarios.salvar()
        e.email = f"entregador-excluido-{e.id}@invalido.local"
        cls.entregadores.salvar()
        return True

    @classmethod
    def perfil_entregador_atualizar(cls,id,nome,email,fone): return cls.entregador_atualizar(id,nome,email,fone)

    @classmethod
    def entrega_distribuir(cls,id_venda,id_entregador):
        venda=cls.vendas.listar_id(id_venda); entregador=cls.entregadores.listar_id(id_entregador)
        if venda is None: raise RegraNegocioException("Pedido não encontrado.")
        if entregador is None: raise RegraNegocioException("Entregador não encontrado.")
        if venda.situacao!="Pedido realizado": raise RegraNegocioException("Somente pedidos realizados podem ser distribuídos.")
        venda.id_entregador=int(id_entregador); venda.situacao="Pedido enviado"; cls.vendas.salvar(); return venda

    @classmethod
    def entregas_listar(cls,id_entregador): return [v for v in cls.vendas.listar() if v.id_entregador==int(id_entregador)]

    @classmethod
    def entrega_confirmar(cls,id_venda,id_entregador):
        venda=cls.vendas.listar_id(id_venda)
        if venda is None or venda.id_entregador!=int(id_entregador): raise RegraNegocioException("Pedido não atribuído a este entregador.")
        if venda.situacao!="Pedido enviado": raise RegraNegocioException("Este pedido não está aguardando entrega.")
        venda.situacao="Pedido entregue"; cls.vendas.salvar(); return True

    # FUNCIONALIDADE EXTRA: avaliação de produtos
    @classmethod
    def avaliacao_inserir(cls,id_cliente,id_produto,nota,comentario=""):
        if cls.produtos.listar_id(id_produto) is None: raise RegraNegocioException("Produto não encontrado.")
        nota=int(nota)
        if nota<1 or nota>5: raise RegraNegocioException("A nota deve ser de 1 a 5.")
        if not cls.vendas.listar_cliente(id_cliente) or not any(i.id_produto==int(id_produto) for v in cls.vendas.listar_cliente(id_cliente) for i in cls.venda_itens.listar_venda(v.id)): raise RegraNegocioException("Somente quem comprou o produto pode avaliá-lo.")
        if any(a.id_cliente==int(id_cliente) and a.id_produto==int(id_produto) for a in cls.avaliacoes.listar()): raise RegraNegocioException("Você já avaliou este produto.")
        return cls.avaliacoes.inserir(Avaliacao(0,id_cliente,id_produto,nota,comentario))

    @classmethod
    def avaliacao_listar_produto(cls,id_produto): return cls.avaliacoes.listar_produto(id_produto)
