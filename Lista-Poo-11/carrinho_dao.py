import json
from pathlib import Path

class CarrinhoDAO:
    """Registra carrinhos ativos para permitir validar exclusões no Service."""
    arquivo=Path(__file__).with_name("carrinhos.json")
    carrinhos={}

    @classmethod
    def _carregar(cls):
        try:
            dados=json.loads(cls.arquivo.read_text(encoding="utf-8")) if cls.arquivo.exists() else {}
            cls.carrinhos={str(k):v for k,v in dados.items()}
        except (OSError,json.JSONDecodeError,AttributeError): cls.carrinhos={}

    @classmethod
    def _salvar(cls):
        tmp=cls.arquivo.with_suffix('.tmp')
        tmp.write_text(json.dumps(cls.carrinhos,ensure_ascii=False,indent=4),encoding='utf-8')
        tmp.replace(cls.arquivo)

    @classmethod
    def listar_cliente(cls,id_cliente): return list(cls.carrinhos.get(str(id_cliente),[]))

    @classmethod
    def salvar_cliente(cls,id_cliente,itens):
        if itens: cls.carrinhos[str(id_cliente)]=[dict(i) for i in itens]
        else: cls.carrinhos.pop(str(id_cliente),None)
        cls._salvar()

    @classmethod
    def remover_cliente(cls,id_cliente):
        cls.carrinhos.pop(str(id_cliente),None); cls._salvar()

    @classmethod
    def cliente_tem_carrinho(cls,id_cliente): return bool(cls.listar_cliente(id_cliente))

    @classmethod
    def produto_em_carrinho(cls,id_produto):
        return any(int(i.get('id_produto',-1))==int(id_produto)
                   for itens in cls.carrinhos.values() for i in itens)

CarrinhoDAO._carregar()
