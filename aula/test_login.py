"""Testes de regressão do login — confronta `app_corrigido.py` com `app.py`.

O que esta suíte prova:

1. o login legítimo continua funcionando depois da correção;
2. as tentativas de injeção de SQL que funcionavam em `app.py` agora são
   tratadas como texto comum e resultam em "Acesso Negado!";
3. usuário inexistente e senha errada respondem igual (sem revelar se a
   conta existe);
4. entrada estranha (tipo errado, tamanho absurdo) não chega ao banco.

Rodar (não depende de pytest, só da biblioteca padrão):

    cd aula
    python test_login.py -v

A execução leva uns 40 segundos. Quase todo esse tempo é o PBKDF2 com 600.000
iterações rodando de verdade — é o custo que protege a senha, não um defeito
do teste.

No Windows, se os acentos saírem embaralhados: `chcp 65001` antes de rodar.
"""

from __future__ import annotations

import os
import shutil
import sqlite3
import sys
import tempfile
import time
import unittest
from contextlib import closing

RAIZ = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, RAIZ)

import app_corrigido as login

# --- banco temporário -----------------------------------------------------
# Cada execução usa um diretório novo. O teste nunca toca em banco real.
_TMP = tempfile.mkdtemp(prefix="dio-login-teste-")
CAMINHO_BANCO = os.path.join(_TMP, "teste.db")

USUARIO = "ana"
SENHA = "senha-correta"
PERMITIDO = "Acesso Permitido!"
NEGADO = "Acesso Negado!"


def _conectar() -> sqlite3.Connection:
    return sqlite3.connect(CAMINHO_BANCO)


def setUpModule() -> None:
    # `fazer_login` lê `login.DB_PATH` no momento da chamada, então trocar o
    # atributo aqui basta para apontar tudo para o banco temporário.
    login.DB_PATH = CAMINHO_BANCO
    with closing(_conectar()) as conexao:
        conexao.execute(
            """
            CREATE TABLE usuarios (
                id        INTEGER PRIMARY KEY,
                username  TEXT UNIQUE NOT NULL,
                senha_hash TEXT
            )
            """
        )
        conexao.commit()


def tearDownModule() -> None:
    shutil.rmtree(_TMP, ignore_errors=True)


class BaseLogin(unittest.TestCase):
    """Recria a base a cada teste, sempre com um usuário válido."""

    def setUp(self) -> None:
        with closing(_conectar()) as conexao:
            conexao.execute("DELETE FROM usuarios")
            conexao.execute(
                "INSERT INTO usuarios (username, senha_hash) VALUES (?, ?)",
                (USUARIO, login.gerar_hash_senha(SENHA)),
            )
            conexao.commit()

    def entrar(self, usuario: str, senha: str) -> str:
        return login.fazer_login(usuario, senha)


# --- 1. hash da senha -----------------------------------------------------


class TestHash(BaseLogin):
    def test_hash_nao_contem_a_senha_em_texto_puro(self) -> None:
        """O banco guarda hash, então vazar o arquivo não entrega a senha."""
        gerado = login.gerar_hash_senha(SENHA)
        self.assertNotIn(SENHA, gerado)
        self.assertIn("$", gerado)

    def test_mesma_senha_gera_hashes_diferentes(self) -> None:
        """Salt aleatório: duas contas com a mesma senha não têm o mesmo hash."""
        self.assertNotEqual(
            login.gerar_hash_senha(SENHA),
            login.gerar_hash_senha(SENHA),
        )

    def test_hash_valido_confere(self) -> None:
        self.assertTrue(login.verificar_senha(SENHA, login.gerar_hash_senha(SENHA)))

    def test_senha_errada_nao_confere(self) -> None:
        self.assertFalse(login.verificar_senha("outra-senha", login.gerar_hash_senha(SENHA)))

    def test_hash_corrompido_rejeita_sem_estourar_excecao(self) -> None:
        """Registro em formato antigo ou corrompido nega o acesso, não derruba."""
        for corrompido in ("", "sem-separador", "$", "zz$zz"):
            with self.subTest(hash=corrompido):
                self.assertFalse(login.verificar_senha(SENHA, corrompido))


# --- 2. login legítimo ----------------------------------------------------


class TestLoginLegitimo(BaseLogin):
    def test_aceita_credencial_correta(self) -> None:
        self.assertEqual(self.entrar(USUARIO, SENHA), PERMITIDO)


# --- 3. tentativas de injeção --------------------------------------------
#
# Em `app.py` a query era montada com f-string. Cada entrada abaixo era
# interpretada pelo banco como comando, não como dado — e o login passava
# sem senha. Com a consulta parametrizada, todas viram texto inofensivo.


class TestInjecaoSQL(BaseLogin):
    ENTRADAS_MALICIOSAS = [
        ("aspa simples no usuário", "ana' --", "x"),
        ("aspa simples na senha", USUARIO, "' --"),
        ("comentário de linha", "ana' /*", "x"),
        ("condição sempre verdadeira", "' OR '1'='1", "x"),
        ("condição sempre verdadeira com comentário", "' OR '1'='1' --", "x"),
        ("tentativa de empilhar comando", "'; DROP TABLE usuarios; --", "x"),
        ("aspas misturadas", 'ana" --', "x"),
        ("barra invertida e aspa", "ana\\' --", "x"),
    ]

    def test_entradas_de_injecao_sao_negadas(self) -> None:
        for nome, usuario, senha in self.ENTRADAS_MALICIOSAS:
            with self.subTest(caso=nome):
                self.assertEqual(self.entrar(usuario, senha), NEGADO)

    def test_entrada_quebrada_nao_gera_erro_de_sintaxe(self) -> None:
        """Sem f-string, uma aspa solta nunca quebra o SQL: vira só um caractere."""
        entradas = ["'", '"', "''", "' OR 1=1 --", "%", "_", "'; --"]
        for entrada in entradas:
            with self.subTest(entrada=entrada):
                self.assertEqual(self.entrar(entrada, entrada), NEGADO)

    def test_tentativa_de_drop_nao_apaga_a_tabela(self) -> None:
        """Integridade: se o dado virasse comando, a tabela iria embora."""
        self.entrar("'; DROP TABLE usuarios; --", "x")
        self.entrar("x'); DELETE FROM usuarios; --", "x")
        # A tabela sobreviveu e o login legítimo continua funcionando.
        self.assertEqual(self.entrar(USUARIO, SENHA), PERMITIDO)


# --- 4. não revelar se a conta existe ------------------------------------


class TestNaoRevelaUsuario(BaseLogin):
    def test_mesma_mensagem_para_usuario_inexistente_e_senha_errada(self) -> None:
        senha_errada = self.entrar(USUARIO, "errada")
        usuario_inexistente = self.entrar("ninguem", "errada")
        self.assertEqual(senha_errada, usuario_inexistente)
        self.assertEqual(senha_errada, NEGADO)

    def test_tempo_de_resposta_parecido(self) -> None:
        """Confere a mitigação de enumeração por tempo.

        O teste é grosseiro de propósito: ele detecta o caso em que a
        mitigação foi *removida* (usuário inexistente respondendo na hora),
        não um vazamento fino de microssegundos.
        """
        login.fazer_login(USUARIO, "aquecimento")
        login.fazer_login("aquecimento", "aquecimento")

        def medir(usuario: str) -> float:
            inicio = time.perf_counter()
            for _ in range(2):
                self.entrar(usuario, "senha-errada")
            return (time.perf_counter() - inicio) / 2

        com_conta = medir(USUARIO)
        sem_conta = medir("usuario-que-nao-existe")
        diferenca = abs(com_conta - sem_conta) / max(com_conta, sem_conta, 1e-9)
        self.assertLess(
            diferenca,
            0.5,
            f"tempo muito diferente: {com_conta * 1000:.0f} ms vs "
            f"{sem_conta * 1000:.0f} ms",
        )


# --- 5. entrada inválida ------------------------------------------------


class TestEntradaInvalida(BaseLogin):
    def test_string_vazia_e_negada(self) -> None:
        self.assertEqual(self.entrar("", SENHA), NEGADO)
        self.assertEqual(self.entrar(USUARIO, ""), NEGADO)

    def test_tipo_que_nao_e_string_e_negado(self) -> None:
        for valor in (None, 123, ["ana"], {"u": "ana"}):
            with self.subTest(valor=valor):
                self.assertEqual(login.fazer_login(valor, SENHA), NEGADO)

    def test_tamanho_excessivo_e_negado(self) -> None:
        """Limite de tamanho evita gastar CPU com entrada absurda."""
        self.assertEqual(self.entrar("a" * 151, SENHA), NEGADO)
        self.assertEqual(self.entrar(USUARIO, "a" * 1025), NEGADO)


if __name__ == "__main__":
    unittest.main(verbosity=2)
