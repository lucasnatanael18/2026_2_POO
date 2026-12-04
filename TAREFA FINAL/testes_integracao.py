import tempfile
import unittest
from pathlib import Path

from service import Service
from cliente_dao import ClienteDAO
from categoria_dao import CategoriaDAO
from produto_dao import ProdutoDAO
from venda_dao import VendaDAO
from venda_item_dao import VendaItemDAO
from carrinho_dao import CarrinhoDAO
from usuario_dao import UsuarioDAO
from dao import DAO
from excecoes import RegraNegocioException


class TesteDAOGenerico(unittest.TestCase):
    def test_heranca_dos_daos_de_entidade(self):
        for classe in (ClienteDAO, CategoriaDAO, ProdutoDAO, VendaDAO, VendaItemDAO, CarrinhoDAO):
            self.assertTrue(issubclass(classe, DAO), classe.__name__)

    def test_crud_e_persistencia_cliente(self):
        with tempfile.TemporaryDirectory() as pasta:
            dao = ClienteDAO(Path(pasta) / "clientes.json")
            cliente = dao.inserir(__import__("cliente").Cliente(0, "Ana", "ana@email.com", "9999"))
            self.assertEqual(cliente.id, 1)
            self.assertEqual(dao.listar_id(1).nome, "Ana")
            self.assertTrue(dao.atualizar(__import__("cliente").Cliente(1, "Ana Maria", "ana@email.com", "8888")))
            self.assertTrue(dao.excluir(1))
            self.assertEqual(dao.listar(), [])

    def test_fluxo_compra_integrado(self):
        with tempfile.TemporaryDirectory() as pasta:
            base = Path(pasta)
            Service.clientes = ClienteDAO(base / "clientes.json")
            Service.categorias = CategoriaDAO(base / "categorias.json")
            Service.produtos = ProdutoDAO(base / "produtos.json")
            Service.vendas = VendaDAO(base / "vendas.json")
            Service.venda_itens = VendaItemDAO(base / "venda_itens.json")
            Service.carrinhos = CarrinhoDAO(base / "carrinhos.json")
            Service.usuarios = UsuarioDAO(base / "usuarios.json")

            Service.inicializar_admin()
            Service.abrir_conta("Maria", "maria@example.com", "123", "senha123")
            usuario = Service.entrar("maria@example.com", "senha123")
            self.assertEqual(usuario["perfil"], "cliente")

            categoria = Service.categoria_inserir("Livros")
            produto = Service.produto_inserir("Python", 50, 5, categoria.id)
            Service.carrinho_adicionar(usuario["id"], produto.id, 2)
            venda = Service.venda_comprar(usuario["id"])

            self.assertEqual(venda.total, 100)
            self.assertEqual(Service.produto_listar_id(produto.id).estoque, 3)
            self.assertEqual(len(Service.venda_listar_cliente(usuario["id"])), 1)
            self.assertEqual(len(Service.venda_itens_listar(venda.id)), 1)
            self.assertEqual(Service.carrinho_listar(usuario["id"]), [])

    def test_regras_de_exclusao_e_reajuste(self):
        with tempfile.TemporaryDirectory() as pasta:
            base = Path(pasta)
            Service.clientes = ClienteDAO(base / "clientes.json")
            Service.categorias = CategoriaDAO(base / "categorias.json")
            Service.produtos = ProdutoDAO(base / "produtos.json")
            Service.vendas = VendaDAO(base / "vendas.json")
            Service.venda_itens = VendaItemDAO(base / "venda_itens.json")
            Service.carrinhos = CarrinhoDAO(base / "carrinhos.json")
            Service.usuarios = UsuarioDAO(base / "usuarios.json")

            cliente = Service.cliente_inserir("João", "joao@example.com", "123")
            categoria = Service.categoria_inserir("Games")
            produto = Service.produto_inserir("Jogo", 20, 2, categoria.id)
            Service.carrinho_adicionar(cliente.id, produto.id, 1)
            with self.assertRaises(RegraNegocioException):
                Service.produto_excluir(produto.id)
            with self.assertRaises(RegraNegocioException):
                Service.categoria_excluir(categoria.id)
            with self.assertRaises(RegraNegocioException):
                Service.cliente_excluir(cliente.id)
            with self.assertRaises(RegraNegocioException):
                Service.produto_reajustar(0)


if __name__ == "__main__":
    unittest.main()
