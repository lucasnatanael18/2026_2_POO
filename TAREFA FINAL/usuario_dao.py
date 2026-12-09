import hashlib
import hmac
import json
import os
from pathlib import Path


class UsuarioDAO:
    """Persistência especializada de credenciais, com senha derivada por PBKDF2."""

    def __init__(self, arquivo):
        self.arquivo = Path(arquivo)
        self.arquivo.parent.mkdir(parents=True, exist_ok=True)
        self.usuarios = {}
        self.carregar()

    def carregar(self):
        if self.arquivo.exists():
            try:
                self.usuarios = json.loads(self.arquivo.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError) as erro:
                raise RuntimeError(f"Não foi possível carregar {self.arquivo.name}: {erro}") from erro
            if not isinstance(self.usuarios, dict):
                raise RuntimeError(f"Arquivo {self.arquivo.name} inválido: era esperado um objeto JSON.")

    def salvar(self):
        tmp = self.arquivo.with_suffix(".tmp")
        tmp.write_text(json.dumps(self.usuarios, ensure_ascii=False, indent=4), encoding="utf-8")
        tmp.replace(self.arquivo)

    @staticmethod
    def _hash(senha, salt):
        return hashlib.pbkdf2_hmac(
            "sha256", senha.encode("utf-8"), bytes.fromhex(salt), 120_000
        ).hex()

    def cadastrar(self, email, senha, perfil="cliente"):
        email = email.strip().lower()
        if email in self.usuarios:
            return False
        salt = os.urandom(16).hex()
        self.usuarios[email] = {
            "salt": salt, "senha_hash": self._hash(senha, salt), "perfil": perfil
        }
        self.salvar()
        return True

    def autenticar(self, email, senha):
        usuario = self.usuarios.get(email.strip().lower())
        if not usuario:
            return None
        tentativa = self._hash(senha, usuario["salt"])
        if hmac.compare_digest(tentativa, usuario["senha_hash"]):
            return usuario["perfil"]
        return None
