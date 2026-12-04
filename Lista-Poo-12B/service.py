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
        if any(c.email == email for c in cls.clientes.listar()):
            raise RegraNegocioException("Já existe cliente com esse e-mail.")
        return cls.clientes.inserir(Cliente(0, nome, email, fone))

    @classmethod
    def cliente_listar(cls): return cls.clientes.listar()

    @classmethod
    def cliente_listar_id(cls, id): return cls.clientes.listar_id(id)

    @classmethod
    def cliente_atualizar(cls, id, nome, email, fone):
        nome = cls._texto(nome, "Nome do cliente")
        email = cls._texto(email, "E-mail").lower()
        if any(c.id != int(id) and c.email == email for c in cls.clientes.listar()):
            raise RegraNegocioException("Outro cliente já utiliza esse e-mail.")
        if not cls.clientes.atualizar(Cliente(int(id), nome, email, fone)):
            raise RegraNegocioException("Cliente não encontrado.")
        return True

    @classmethod
    def cliente_excluir(cls, id):
        if cls.carrinhos.cliente_tem_carrinho(id):
            raise RegraNegocioException("Cliente possui produtos no carrinho.")
        if cls.vendas.listar_cliente(id):
            raise RegraNegocioException("Cliente possui vendas vinculadas.")
        if not cls.clientes.excluir(id):
            raise RegraNegocioException("Cliente não encontrado.")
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
        if any(p.id_categoria == int(id) for p in cls.produtos.listar()):
            raise RegraNegocioException("Não é possível excluir categoria com produtos vinculados.")
        if not cls.categorias.excluir(id):
            raise RegraNegocioException("Categoria não encontrada.")
        return True

    # PRODUTOS
    @classmethod
    def produto_inserir(cls, descricao, preco, estoque, id_categoria):
        descricao = cls._texto(descricao, "Descrição do produto")
        if any(p.descricao.casefold() == descricao.casefold() for p in cls.produtos.listar()):
            raise RegraNegocioException("Já existe produto com essa descrição.")
        if cls.categorias.listar_id(id_categoria) is None:
            raise RegraNegocioException("Categoria não encontrada.")
        return cls.produtos.inserir(Produto(0, descricao, preco, estoque, int(id_categoria)))

    @classmethod
    def produto_listar(cls): return cls.produtos.listar()

    @classmethod
    def produto_listar_id(cls, id): return cls.produtos.listar_id(id)

    @classmethod
    def produto_atualizar(cls, id, descricao, preco, estoque, id_categoria):
        descricao = cls._texto(descricao, "Descrição do produto")
        if any(p.id != int(id) and p.descricao.casefold() == descricao.casefold()
               for p in cls.produtos.listar()):
            raise RegraNegocioException("Já existe outro produto com essa descrição.")
        if cls.categorias.listar_id(id_categoria) is None:
            raise RegraNegocioException("Categoria não encontrada.")
        if not cls.produtos.atualizar(Produto(int(id), descricao, preco, estoque, int(id_categoria))):
            raise RegraNegocioException("Produto não encontrado.")
        return True

    @classmethod
    def produto_excluir(cls, id):
        if cls.carrinhos.produto_em_carrinho(id):
            raise RegraNegocioException("Produto presente em carrinho ativo.")
        if any(i.id_produto == int(id) for i in cls.venda_itens.listar()):
            raise RegraNegocioException("Produto já aparece em uma venda.")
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
        cls.cliente_inserir(nome, email, fone)
        if not cls.usuarios.cadastrar(email, senha, "cliente"):
            raise RegraNegocioException("Já existe uma conta com esse e-mail.")
        return True

    @classmethod
    def entrar(cls, email, senha):
        email = cls._texto(email, "E-mail").lower()
        senha = cls._texto(senha, "Senha")
        cliente = next((c for c in cls.clientes.listar() if c.email == email), None)
        if cliente is None or cls.usuarios.autenticar(email, senha) is None:
            return None
        return {
            "id": cliente.id, "nome": cliente.nome, "email": cliente.email,
            "perfil": "admin" if email == "admin" else "cliente"
        }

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
                0, venda.id, produto.id, produto.descricao, produto.preco, quantidade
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
