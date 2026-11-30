import json
from pathlib import Path
from venda_item import VendaItem


class VendaItemDAO:
    arquivo = Path(__file__).with_name("venda_itens.json")
    itens = []
    proximo_id = 1

    @classmethod
    def _carregar(cls):
        if not cls.arquivo.exists():
            cls.itens, cls.proximo_id = [], 1
            return
        try:
            dados = json.loads(cls.arquivo.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            dados = []
        cls.itens = [
            VendaItem(
                item["id"], item["id_venda"], item["id_produto"],
                item["descricao"], item["preco"], item["quantidade"]
            )
            for item in dados
        ]
        cls.proximo_id = max((i.id for i in cls.itens), default=0) + 1

    @classmethod
    def _salvar(cls):
        dados = [
            {
                "id": i.id, "id_venda": i.id_venda, "id_produto": i.id_produto,
                "descricao": i.descricao, "preco": i.preco,
                "quantidade": i.quantidade, "subtotal": i.subtotal
            }
            for i in cls.itens
        ]
        temporario = cls.arquivo.with_suffix(".tmp")
        temporario.write_text(
            json.dumps(dados, ensure_ascii=False, indent=4), encoding="utf-8"
        )
        temporario.replace(cls.arquivo)

    @classmethod
    def inserir(cls, item):
        item.id = cls.proximo_id
        cls.proximo_id += 1
        cls.itens.append(item)
        cls._salvar()

    @classmethod
    def listar(cls):
        return list(cls.itens)

    @classmethod
    def listar_venda(cls, id_venda):
        return [i for i in cls.itens if i.id_venda == id_venda]


VendaItemDAO._carregar()
