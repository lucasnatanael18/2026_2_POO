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
        from entregador_dao import EntregadorDAO
        from avaliacao_dao import AvaliacaoDAO
        for classe in (
            ClienteDAO, CategoriaDAO, ProdutoDAO, VendaDAO, VendaItemDAO,
            CarrinhoDAO, EntregadorDAO, AvaliacaoDAO
        ):
            self.assertTrue(issubclass(classe, DAO), classe.__name__)
        # UsuarioDAO é especializado para armazenar credenciais e hashes,
        # portanto não representa uma entidade persistida pelo DAO genérico.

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

    def test_tarefa_final_entrega_imagem_e_avaliacao(self):
        from entregador_dao import EntregadorDAO
        from avaliacao_dao import AvaliacaoDAO
        with tempfile.TemporaryDirectory() as pasta:
            base = Path(pasta)
            Service.clientes = ClienteDAO(base / "clientes.json")
            Service.categorias = CategoriaDAO(base / "categorias.json")
            Service.produtos = ProdutoDAO(base / "produtos.json")
            Service.vendas = VendaDAO(base / "vendas.json")
            Service.venda_itens = VendaItemDAO(base / "venda_itens.json")
            Service.carrinhos = CarrinhoDAO(base / "carrinhos.json")
            Service.usuarios = UsuarioDAO(base / "usuarios.json")
            Service.entregadores = EntregadorDAO(base / "entregadores.json")
            Service.avaliacoes = AvaliacaoDAO(base / "avaliacoes.json")
            Service.inicializar_admin()
            Service.abrir_conta("Cliente", "cliente@teste.com", "111", "senha")
            cliente = Service.entrar("cliente@teste.com", "senha")
            categoria = Service.categoria_inserir("Livros")
            produto = Service.produto_inserir("POO", 30, 3, categoria.id, "data:image/png;base64,abc")
            Service.carrinho_adicionar(cliente["id"], produto.id, 1)
            venda = Service.venda_comprar(cliente["id"])
            self.assertEqual(Service.venda_itens_listar(venda.id)[0].imagem, produto.imagem)
            entregador = Service.abrir_conta_entregador("Entregador", "entrega@teste.com", "222", "senha")
            sessao_entregador = Service.entrar("entrega@teste.com", "senha")
            self.assertEqual(sessao_entregador["perfil"], "entregador")
            Service.entrega_distribuir(venda.id, entregador.id)
            self.assertEqual(Service.vendas.listar_id(venda.id).situacao, "Pedido enviado")
            self.assertEqual(len(Service.entregas_listar(entregador.id)), 1)
            Service.entrega_confirmar(venda.id, entregador.id)
            self.assertEqual(Service.vendas.listar_id(venda.id).situacao, "Pedido entregue")
            Service.avaliacao_inserir(cliente["id"], produto.id, 5, "Ótimo")
            self.assertEqual(Service.avaliacao_listar_produto(produto.id)[0].nota, 5)


    def test_perfil_entregador_e_integridade_dos_pedidos(self):
        from entregador_dao import EntregadorDAO
        from avaliacao_dao import AvaliacaoDAO
        with tempfile.TemporaryDirectory() as pasta:
            base = Path(pasta)
            Service.clientes = ClienteDAO(base / "clientes.json")
            Service.categorias = CategoriaDAO(base / "categorias.json")
            Service.produtos = ProdutoDAO(base / "produtos.json")
            Service.vendas = VendaDAO(base / "vendas.json")
            Service.venda_itens = VendaItemDAO(base / "venda_itens.json")
            Service.carrinhos = CarrinhoDAO(base / "carrinhos.json")
            Service.usuarios = UsuarioDAO(base / "usuarios.json")
            Service.entregadores = EntregadorDAO(base / "entregadores.json")
            Service.avaliacoes = AvaliacaoDAO(base / "avaliacoes.json")

            Service.abrir_conta_entregador("Rui", "rui@teste.com", "333", "senha")
            sessao = Service.entrar("rui@teste.com", "senha")
            self.assertEqual(sessao["perfil"], "entregador")
            Service.perfil_entregador_atualizar(sessao["id"], "Rui Silva", "rui.silva@teste.com", "444")
            sessao_atualizada = Service.entrar("rui.silva@teste.com", "senha")
            self.assertEqual(sessao_atualizada["nome"], "Rui Silva")

            Service.abrir_conta("Cliente", "cliente@teste.com", "111", "senha")
            cliente = Service.entrar("cliente@teste.com", "senha")
            categoria = Service.categoria_inserir("Acessórios")
            produto = Service.produto_inserir("Mouse", 80, 2, categoria.id, "data:image/png;base64,imagem")
            Service.carrinho_adicionar(cliente["id"], produto.id, 1)
            venda = Service.venda_comprar(cliente["id"])
            Service.entrega_distribuir(venda.id, sessao_atualizada["id"])
            with self.assertRaises(RegraNegocioException):
                Service.entregador_excluir(sessao_atualizada["id"])
            with self.assertRaises(RegraNegocioException):
                Service.entrega_confirmar(venda.id, 9999)
            Service.entrega_confirmar(venda.id, sessao_atualizada["id"])
            self.assertEqual(Service.vendas.listar_id(venda.id).situacao, "Pedido entregue")

    def test_atualizacao_produto_preserva_imagem_e_id_inexistente(self):
        from entregador_dao import EntregadorDAO
        from avaliacao_dao import AvaliacaoDAO
        with tempfile.TemporaryDirectory() as pasta:
            base = Path(pasta)
            Service.clientes = ClienteDAO(base / "clientes.json")
            Service.categorias = CategoriaDAO(base / "categorias.json")
            Service.produtos = ProdutoDAO(base / "produtos.json")
            Service.vendas = VendaDAO(base / "vendas.json")
            Service.venda_itens = VendaItemDAO(base / "venda_itens.json")
            Service.carrinhos = CarrinhoDAO(base / "carrinhos.json")
            Service.usuarios = UsuarioDAO(base / "usuarios.json")
            Service.entregadores = EntregadorDAO(base / "entregadores.json")
            Service.avaliacoes = AvaliacaoDAO(base / "avaliacoes.json")
            categoria = Service.categoria_inserir("Periféricos")
            produto = Service.produto_inserir("Teclado", 100, 4, categoria.id, "data:image/png;base64,abc")
            Service.produto_atualizar(produto.id, "Teclado mecânico", 120, 3, categoria.id)
            self.assertEqual(Service.produto_listar_id(produto.id).imagem, "data:image/png;base64,abc")
            with self.assertRaises(RegraNegocioException):
                Service.produto_atualizar(9999, "Inexistente", 10, 1, categoria.id)


if __name__ == "__main__":
    unittest.main()
