from cliente import Cliente
from categoria import Categoria
from produto import Produto
from cliente_dao import ClienteDAO
from categoria_dao import CategoriaDAO
from produto_dao import ProdutoDAO
from venda_dao import VendaDAO
from venda_item_dao import VendaItemDAO
from carrinho_dao import CarrinhoDAO
from excecoes import RegraNegocioException

class Service:
    @staticmethod
    def _texto(valor, campo):
        if not isinstance(valor,str) or not valor.strip():
            raise RegraNegocioException(f"{campo} não pode ficar vazio.")
        return valor.strip()

    @staticmethod
    def cliente_inserir(nome,email,fone):
        nome=Service._texto(nome,"Nome do cliente"); email=Service._texto(email,"E-mail")
        if any(c.email.strip().casefold()==email.casefold() for c in ClienteDAO.listar()):
            raise RegraNegocioException("Já existe um cliente cadastrado com esse e-mail.")
        ClienteDAO.inserir(Cliente(0,nome,email,fone))

    @staticmethod
    def cliente_listar(): return ClienteDAO.listar()
    @staticmethod
    def cliente_listar_id(id): return ClienteDAO.listar_id(id)

    @staticmethod
    def cliente_atualizar(id,nome,email,fone):
        nome=Service._texto(nome,"Nome do cliente"); email=Service._texto(email,"E-mail")
        repetido=next((c for c in ClienteDAO.listar() if c.id!=id and c.email.strip().casefold()==email.casefold()),None)
        if repetido: raise RegraNegocioException("Já existe outro cliente cadastrado com esse e-mail.")
        if ClienteDAO.listar_id(id) is None: raise RegraNegocioException("Cliente não encontrado.")
        return ClienteDAO.atualizar(Cliente(id,nome,email,fone))

    @staticmethod
    def cliente_excluir(id):
        if CarrinhoDAO.cliente_tem_carrinho(id):
            raise RegraNegocioException("Não é possível excluir este cliente: ele possui produtos no carrinho.")
        if VendaDAO.listar_cliente(id):
            raise RegraNegocioException("Não é possível excluir este cliente: existem vendas vinculadas a ele.")
        if not ClienteDAO.excluir(id): raise RegraNegocioException("Cliente não encontrado.")
        return True

    @staticmethod
    def categoria_inserir(descricao):
        descricao=Service._texto(descricao,"Descrição da categoria")
        if any(c.descricao.casefold()==descricao.casefold() for c in CategoriaDAO.listar()):
            raise RegraNegocioException("Já existe uma categoria com essa descrição.")
        CategoriaDAO.inserir(Categoria(0,descricao))

    @staticmethod
    def categoria_listar(): return CategoriaDAO.listar()
    @staticmethod
    def categoria_listar_id(id): return CategoriaDAO.listar_id(id)

    @staticmethod
    def categoria_atualizar(id,descricao):
        descricao=Service._texto(descricao,"Descrição da categoria")
        repetida=next((c for c in CategoriaDAO.listar() if c.id!=id and c.descricao.casefold()==descricao.casefold()),None)
        if repetida: raise RegraNegocioException("Já existe outra categoria com essa descrição.")
        if CategoriaDAO.listar_id(id) is None: raise RegraNegocioException("Categoria não encontrada.")
        return CategoriaDAO.atualizar(Categoria(id,descricao))

    @staticmethod
    def categoria_excluir(id):
        if any(p.id_categoria==id for p in ProdutoDAO.listar()):
            raise RegraNegocioException("Não é possível excluir a categoria: existem produtos vinculados.")
        if not CategoriaDAO.excluir(id): raise RegraNegocioException("Categoria não encontrada.")
        return True

    @staticmethod
    def produto_inserir(descricao,preco,estoque,id_categoria):
        descricao=Service._texto(descricao,"Descrição do produto")
        Service._validar_produto_repetido(descricao)
        if CategoriaDAO.listar_id(id_categoria) is None: raise RegraNegocioException("A categoria selecionada não existe.")
        ProdutoDAO.inserir(Produto(0,descricao,preco,estoque,id_categoria)); return True

    @staticmethod
    def _validar_produto_repetido(descricao,id_ignorado=None):
        if any(p.id!=id_ignorado and p.descricao.casefold()==descricao.casefold() for p in ProdutoDAO.listar()):
            raise RegraNegocioException("Já existe um produto com essa descrição.")

    @staticmethod
    def produto_listar(): return ProdutoDAO.listar()
    @staticmethod
    def produto_listar_id(id): return ProdutoDAO.listar_id(id)

    @staticmethod
    def produto_atualizar(id,descricao,preco,estoque,id_categoria):
        descricao=Service._texto(descricao,"Descrição do produto")
        Service._validar_produto_repetido(descricao,id)
        if CategoriaDAO.listar_id(id_categoria) is None: raise RegraNegocioException("A categoria selecionada não existe.")
        if ProdutoDAO.listar_id(id) is None: raise RegraNegocioException("Produto não encontrado.")
        return ProdutoDAO.atualizar(Produto(id,descricao,preco,estoque,id_categoria))

    @staticmethod
    def produto_excluir(id):
        if CarrinhoDAO.produto_em_carrinho(id):
            raise RegraNegocioException("Não é possível excluir o produto: ele está em um carrinho ativo.")
        if any(i.id_produto==id for i in VendaItemDAO.listar()):
            raise RegraNegocioException("Não é possível excluir o produto: ele já foi vendido.")
        if not ProdutoDAO.excluir(id): raise RegraNegocioException("Produto não encontrado.")
        return True

    @staticmethod
    def produto_reajustar(percentual):
        try: percentual=float(percentual)
        except (TypeError,ValueError): raise RegraNegocioException("Informe um percentual válido.")
        if percentual==0: raise RegraNegocioException("O percentual de reajuste não pode ser zero.")
        if percentual<=-100: raise RegraNegocioException("O percentual não pode ser igual ou inferior a -100%.")
        ProdutoDAO.reajustar(percentual)
