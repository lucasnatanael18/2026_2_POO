import hashlib
import hmac
import json
import os
from pathlib import Path


class UsuarioDAO:
    """Armazena credenciais separadamente dos dados da Lista 07."""

    arquivo = Path(__file__).with_name("usuarios.json")
    usuarios = {}

    @classmethod
    def _carregar(cls):
        if not cls.arquivo.exists():
            cls.usuarios = {}
            return
        try:
            cls.usuarios = json.loads(cls.arquivo.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            cls.usuarios = {}

    @classmethod
    def _salvar(cls):
        temporario = cls.arquivo.with_suffix(".tmp")
        temporario.write_text(
            json.dumps(cls.usuarios, ensure_ascii=False, indent=4), encoding="utf-8"
        )
        temporario.replace(cls.arquivo)

    @staticmethod
    def _gerar_hash(senha, salt=None):
        salt = salt or os.urandom(16).hex()
        resultado = hashlib.pbkdf2_hmac(
            "sha256", senha.encode("utf-8"), bytes.fromhex(salt), 120_000
        ).hex()
        return salt, resultado

    @classmethod
    def cadastrar(cls, email, senha, perfil="cliente"):
        email = email.strip().lower()
        if email in cls.usuarios:
            return False
        salt, senha_hash = cls._gerar_hash(senha)
        cls.usuarios[email] = {
            "salt": salt,
            "senha_hash": senha_hash,
            "perfil": perfil,
        }
        cls._salvar()
        return True

    @classmethod
    def autenticar(cls, email, senha):
        email = email.strip().lower()
        usuario = cls.usuarios.get(email)
        if not usuario:
            return None
        _, tentativa = cls._gerar_hash(senha, usuario["salt"])
        if hmac.compare_digest(tentativa, usuario["senha_hash"]):
            return usuario["perfil"]
        return None


UsuarioDAO._carregar()
