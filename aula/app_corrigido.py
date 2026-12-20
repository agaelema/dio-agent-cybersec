import hashlib
import hmac
import os
import sqlite3

# Caminho do banco vem de um único lugar, facilitando troca por variável de ambiente.
DB_PATH = os.environ.get("DB_PATH", "banco_de_dados.db")

# Custo do PBKDF2-HMAC-SHA256 (recomendação OWASP atual: >= 600.000 iterações).
ITERACOES_PBKDF2 = 600_000

# Hash "descartável" usado só para gastar o mesmo tempo quando o usuário não existe.
_HASH_FALSO = f"{'0' * 32}${'0' * 64}"


def gerar_hash_senha(senha: str) -> str:
    """Gera o hash da senha no formato 'salt_hex$hash_hex'.

    Use esta função no cadastro/troca de senha para gravar na coluna senha_hash.
    """
    salt = os.urandom(16)
    hash_bytes = hashlib.pbkdf2_hmac(
        "sha256", senha.encode("utf-8"), salt, ITERACOES_PBKDF2
    )
    return f"{salt.hex()}${hash_bytes.hex()}"


def verificar_senha(senha: str, hash_armazenado: str) -> bool:
    """Compara a senha informada com o hash salvo, em tempo constante."""
    try:
        salt_hex, hash_hex = hash_armazenado.split("$", 1)
        salt = bytes.fromhex(salt_hex)
    except (AttributeError, ValueError):
        # Registro corrompido ou em formato antigo: nega o acesso.
        return False

    hash_calculado = hashlib.pbkdf2_hmac(
        "sha256", senha.encode("utf-8"), salt, ITERACOES_PBKDF2
    )
    return hmac.compare_digest(hash_calculado.hex(), hash_hex)


def fazer_login(usuario: str, senha: str) -> str:
    # Validação de tipo e tamanho: entrada inesperada não chega ao banco.
    if not isinstance(usuario, str) or not isinstance(senha, str):
        return "Acesso Negado!"
    if not usuario or len(usuario) > 150 or len(senha) > 1024:
        return "Acesso Negado!"

    conexao = None
    try:
        conexao = sqlite3.connect(DB_PATH)
        cursor = conexao.cursor()

        # CONSULTA PARAMETRIZADA: o "?" faz o driver tratar o valor como dado.
        # Aspas, "--", "OR 1=1" etc. deixam de ter significado SQL.
        # Buscamos apenas o hash, nunca a senha em texto puro.
        cursor.execute(
            "SELECT senha_hash FROM usuarios WHERE username = ? LIMIT 1",
            (usuario,),
        )
        linha = cursor.fetchone()
    finally:
        # Fecha a conexão mesmo se a consulta falhar.
        if conexao is not None:
            conexao.close()

    if linha is None:
        # Executa um hash inútil para o tempo de resposta ser parecido com o caso
        # de usuário existente (evita enumeração de usuários por timing).
        verificar_senha(senha, _HASH_FALSO)
        return "Acesso Negado!"

    if verificar_senha(senha, linha[0]):
        return "Acesso Permitido!"

    return "Acesso Negado!"
