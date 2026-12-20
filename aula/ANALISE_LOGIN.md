# Análise do login: da query com f-string ao login parametrizado

Registro da análise de segurança do login deste laboratório: o que estava
errado em `app.py`, o que a versão corrigida mudou e como isso foi conferido
por `test_login.py`.

- **Alvos:** [`app.py`](app.py) (vulnerável) e [`app_corrigido.py`](app_corrigido.py) (corrigido)
- **Prova automatizada:** [`test_login.py`](test_login.py)
- **Contexto:** projeto de estudo, banco SQLite local, sem exposição de rede
- **Data da análise:** 20/12/2026

---

## 1. Contexto e escopo

Antes de dar nota, o cenário:

| Pergunta | Resposta |
|---|---|
| Que sistema é | App de login de estudo, SQLite |
| Onde roda | Só na máquina do autor |
| Quem alcança | Apenas o próprio autor |
| O que chamou atenção | Query SQL montada com f-string |

É o próprio código do autor, então a análise é legítima. Nenhum sistema de
terceiros foi tocado.

---

## 2. O problema em `app.py`

```python
query = f"SELECT * FROM usuarios WHERE username = '{usuario}' AND password = '{senha}'"
cursor.execute(query)
```

### Conceito

O Python monta a string da query **antes** de entregá-la ao banco. O banco
recebe um texto único, sem saber o que veio do código e o que veio do
formulário. Isso é **injeção de SQL (SQLi)**: o dado digitado passa a ser
interpretado como comando.

### O que realmente acontece

Testado na pasta temporária, com um usuário `ana` / `senha-correta`:

| Entrada | Resultado em `app.py` |
|---|---|
| `ana` / `senha-correta` | Acesso Permitido! *(correto)* |
| `ana` / `errada` | Acesso Negado! *(correto)* |
| `ana' --` / qualquer coisa | **Acesso Permitido!** |

Ou seja: qualquer pessoa entrava na conta `ana` sem saber a senha. E o mesmo
raciocínio daria acesso a outras contas, leitura de dados alheios e, conforme
a query, alteração de registros.

### Tríade afetada

- **Confidencialidade** — quebrada: a autenticação deixa de ser barreira.
- **Integridade** — em risco: o mesmo padrão permite alterar dados.
- **Disponibilidade** — não afetada nesta query em particular.

Problemas secundários no mesmo trecho: a senha é comparada **dentro** do SQL
(logo, está gravada em texto puro) e a conexão é fechada sem `try/finally`
(um erro na query deixa a conexão aberta).

### Classificação de risco

| Eixo | Nível | Por quê |
|---|---|---|
| Impacto | Baixo **hoje** / Alto em produção | Sem dados reais no lab; em produção, quebra de autenticação |
| Probabilidade | Baixa | Só o autor alcança a máquina |
| **Severidade hoje** | **Baixa** | Lab isolado, dados fictícios |

A nota baixa não é tranquilidade: é prazo. O código já está pronto para virar
**crítico** (impacto alto + probabilidade alta) no dia do deploy. SQLi custa
pouco para corrigir enquanto é uma query.

---

## 3. O que `app_corrigido.py` mudou

| Medida | Como está implementada | Por quê |
|---|---|---|
| Consulta parametrizada | `WHERE username = ?` com tupla de valores | O banco separa comando de dado; aspa volta a ser só aspa |
| Senha com hash | PBKDF2-HMAC-SHA256, 600.000 iterações, salt de 16 bytes por usuário | Vazar o banco não entrega a senha; salt impede tabela pré-computada |
| Comparação em tempo constante | `hmac.compare_digest` | `==` sai no primeiro byte diferente e vaza informação pelo tempo |
| Senha nunca vai ao SQL | A query busca só `senha_hash`; a comparação é em Python | Não aparece em log de query e não exige senha em texto puro no banco |
| Mensagem única | "Acesso Negado!" para senha errada e usuário inexistente | Não revela quais contas existem |
| Tempo equalizado | Hash descartável processado quando o usuário não existe | Fecha a enumeração por tempo de resposta |
| Validação de entrada | Tipo `str`, usuário até 150 e senha até 1024 caracteres | Entrada absurda não chega ao banco nem queima CPU |
| Fechamento garantido | Conexão fechada em `finally` | Erro na consulta não deixa conexão pendurada |

Medição do tempo de resposta (3 execuções cada):

```
senha errada (usuário existe):  679 ms
usuário inexistente:            663 ms
```

A diferença de ~2% está dentro do ruído do PBKDF2, então a enumeração por
tempo está fechada na prática.

---

## 4. Como a correção foi validada com `test_login.py`

### Como rodar

```bash
cd aula
python test_login.py -v
```

Não precisa de `pytest`: usa só a biblioteca padrão (`unittest`). Roda em
~40 segundos — quase tudo gasto no PBKDF2 rodando de verdade. Cada execução
cria um banco temporário próprio e apaga no fim, então **nunca encosta em
banco real**.

### O que o script faz, por grupo

| Classe | O que verifica |
|---|---|
| `TestHash` | O hash não contém a senha; a mesma senha gera hashes diferentes (salt); senha certa confere, errada não; hash corrompido ou vazio é rejeitado **sem** derrubar o programa |
| `TestLoginLegitimo` | A credencial correta continua entrando (a correção não quebrou o login) |
| `TestInjecaoSQL` | 8 entradas de injeção (`'`, `--`, `OR '1'='1`, tentativa de `DROP TABLE`, aspas misturadas, barra invertida) resultam em "Acesso Negado!"; entrada quebrada não gera erro de sintaxe; a tabela sobrevive a tentativa de exclusão |
| `TestNaoRevelaUsuario` | Senha errada e usuário inexistente devolvem a mesma mensagem e levam tempo parecido |
| `TestEntradaInvalida` | String vazia, tipo que não é `str` (`None`, `123`, lista) e tamanho acima do limite são negados |

Detalhe de implementação: `setUpModule` aponta `login.DB_PATH` para o banco
temporário. O módulo lê essa configuração a cada chamada, então a troca vale
para toda a suíte sem tocar no código de produção.

### Resultado

```
Ran 14 tests in 40.735s

OK
```

### O teste realmente pega a falha? (prova por mutação)

Teste que sempre passa não prova nada. Para conferir, a query parametrizada
foi trocada de volta por f-string numa **cópia** do código, em pasta
temporária, e a suíte rodou contra ela:

```
ERROR: test_entrada_quebrada_nao_gera_erro_de_sintaxe  (entrada="'")
ERROR: test_entradas_de_injecao_sao_negadas  (caso='tentativa de empilhar comando')
ERROR: test_tentativa_de_drop_nao_apaga_a_tabela

sqlite3.ProgrammingError: You can only execute one statement at a time.
Ran 14 tests in 38.172s
FAILED (errors=3)
```

Ou seja: se alguém reintroduzir a f-string, a suíte fica vermelha na hora.

Observação que vale registrar: nessa mutação, `ana' --` **não** derrubou o
teste, porque a senha é verificada em Python contra o hash, fora do SQL. O
banco devolveu o registro da `ana`, e a checagem do hash negou o acesso. É
defesa em profundidade funcionando — mas a query continuava injetável, e por
isso as outras três entradas falharam. Duas camadas: uma falhou, a outra
segurou.

---

## 5. Limites conhecidos (o que ainda não está corrigido)

Nada aqui invalida a correção do SQLi. São os próximos passos, em ordem.

1. **Migração de schema não incluída.** A tabela antiga tem `password`;
   o código corrigido busca `senha_hash`. Rodando contra o banco antigo:

   ```
   sqlite3.OperationalError: no such column: senha_hash
   ```

   Como as senhas atuais estão em texto puro, dá para gerar os hashes agora
   (`UPDATE ... SET senha_hash = gerar_hash_senha(...)`) e só depois remover
   a coluna `password`. Depois disso, a janela fecha.

2. **Erro de banco vaza para quem chamou.** O `finally` fecha a conexão, mas
   não trata `sqlite3.Error`. Num site, isso vira 500 com stack trace
   (nome de tabela, caminho de arquivo). Falta capturar, registrar no log e
   devolver resposta genérica.

3. **Iterações não estão gravadas no hash.** `ITERACOES_PBKDF2` é constante
   global: subir para 1 milhão invalida todos os hashes antigos. O padrão
   maduro é gravar tudo no próprio hash —
   `pbkdf2_sha256$600000$<salt>$<hash>` — e re-hashear no próximo login.

4. **Sem limite de tentativas.** Os ~660 ms por tentativa já freiam força
   bruta, mas falta limite por conta e por IP.

5. **Sem log de tentativa falha.** Sem registro, ataque em andamento passa
   invisível.

6. **`*.db` fora do `.gitignore`.** O banco (agora com hashes) não deveria ser
   versionado.

---

## 6. Arquivos

| Arquivo | Papel |
|---|---|
| `app.py` | Versão vulnerável, mantida para comparação |
| `app_corrigido.py` | Versão corrigida analisada aqui |
| `test_login.py` | Suíte de regressão que valida a correção |
| `ANALISE_LOGIN.md` | Este documento |

O hábito que fecha o ciclo: cada falha encontrada vira teste. Assim a mesma
falha não volta em silêncio, nem neste projeto nem no próximo.
