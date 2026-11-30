import json
from pathlib import Path
from venda import Venda


class VendaDAO:
    arquivo = Path(__file__).with_name("vendas.json")
    vendas = []
    proximo_id = 1

    @classmethod
    def _carregar(cls):
        if not cls.arquivo.exists():
            cls.vendas, cls.proximo_id = [], 1
            return
        try:
            dados = json.loads(cls.arquivo.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            dados = []
        cls.vendas = [
            Venda(item["id"], item["id_cliente"], item["data"], item["total"])
            for item in dados
        ]
        cls.proximo_id = max((v.id for v in cls.vendas), default=0) + 1

    @classmethod
    def _salvar(cls):
        dados = [
            {"id": v.id, "id_cliente": v.id_cliente, "data": v.data, "total": v.total}
            for v in cls.vendas
        ]
        temporario = cls.arquivo.with_suffix(".tmp")
        temporario.write_text(
            json.dumps(dados, ensure_ascii=False, indent=4), encoding="utf-8"
        )
        temporario.replace(cls.arquivo)

    @classmethod
    def inserir(cls, venda):
        venda.id = cls.proximo_id
        cls.proximo_id += 1
        cls.vendas.append(venda)
        cls._salvar()
        return venda

    @classmethod
    def listar(cls):
        return list(cls.vendas)

    @classmethod
    def listar_id(cls, id):
        return next((v for v in cls.vendas if v.id == id), None)

    @classmethod
    def listar_cliente(cls, id_cliente):
        return [v for v in cls.vendas if v.id_cliente == id_cliente]


VendaDAO._carregar()
