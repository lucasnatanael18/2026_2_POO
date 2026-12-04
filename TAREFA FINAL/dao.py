import json
from pathlib import Path


class DAO:
    """
    DAO genérico para persistência JSON.

    As subclasses definem:
      - arquivo: caminho do JSON;
      - para_dict(objeto): converte objeto para dicionário;
      - de_dict(dados): reconstrói o objeto.
    """

    def __init__(self, arquivo):
        self.arquivo = Path(arquivo)
        self.arquivo.parent.mkdir(parents=True, exist_ok=True)
        self.objetos = []
        self.proximo_id = 1
        self.carregar()

    def para_dict(self, objeto):
        raise NotImplementedError

    def de_dict(self, dados):
        raise NotImplementedError

    def carregar(self):
        if not self.arquivo.exists():
            self.objetos = []
            self.proximo_id = 1
            return
        try:
            dados = json.loads(self.arquivo.read_text(encoding="utf-8"))
            if not isinstance(dados, list):
                raise ValueError("O arquivo JSON deve conter uma lista.")
            self.objetos = [self.de_dict(item) for item in dados]
        except (json.JSONDecodeError, OSError, KeyError, TypeError, ValueError) as erro:
            raise RuntimeError(f"Não foi possível carregar {self.arquivo.name}: {erro}") from erro
        self.proximo_id = max((obj.id for obj in self.objetos), default=0) + 1

    def salvar(self):
        temporario = self.arquivo.with_suffix(self.arquivo.suffix + ".tmp")
        conteudo = [self.para_dict(obj) for obj in self.objetos]
        temporario.write_text(
            json.dumps(conteudo, ensure_ascii=False, indent=4),
            encoding="utf-8",
        )
        temporario.replace(self.arquivo)

    def inserir(self, objeto):
        objeto.id = self.proximo_id
        self.proximo_id += 1
        self.objetos.append(objeto)
        self.salvar()
        return objeto

    def listar(self):
        return list(self.objetos)

    def listar_id(self, id):
        return next((obj for obj in self.objetos if obj.id == int(id)), None)

    def atualizar(self, objeto_atualizado):
        atual = self.listar_id(objeto_atualizado.id)
        if atual is None:
            return False
        indice = self.objetos.index(atual)
        self.objetos[indice] = objeto_atualizado
        self.salvar()
        return True

    def excluir(self, id):
        objeto = self.listar_id(id)
        if objeto is None:
            return False
        self.objetos.remove(objeto)
        self.salvar()
        return True
