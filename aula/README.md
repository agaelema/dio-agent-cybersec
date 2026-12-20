# Laboratório: análise do login

Código usado como objeto da análise de segurança do agente. É um app de login com SQLite, feito para estudo, rodando apenas na máquina do autor.

Nenhum sistema de terceiros foi testado. O servidor é local e o banco é temporário.

## Arquivos

| Arquivo | O que é |
|---|---|
| [`app.py`](app.py) | Versão vulnerável, mantida para comparação: a query SQL é montada com f-string |
| [`app_corrigido.py`](app_corrigido.py) | Versão corrigida: consulta parametrizada, hash com salt e comparação em tempo constante |
| [`test_login.py`](test_login.py) | Suíte de regressão com 14 testes que valida a correção |
| [`ANALISE_LOGIN.md`](ANALISE_LOGIN.md) | O registro completo da análise: contexto, falha, correção, validação e limites conhecidos |

## Como rodar

```bash
cd aula
python test_login.py -v
```

A suíte cria um banco temporário próprio e o apaga no fim; nunca toca em banco real. São cerca de 40 segundos, porque o hashing é executado de verdade.

## O que a suíte cobre

- hash: salt diferente por conta, senha certa e errada, hash corrompido não derruba o app;
- login legítimo continua funcionando;
- injeção: 8 entradas maliciosas negadas, aspas não quebram o SQL;
- mensagem e tempo iguais para senha errada e usuário inexistente;
- entradas inválidas: vazio, tipo errado e tamanho acima do limite.

## Limites conhecidos

O que ainda não está corrigido está documentado na seção 5 do [`ANALISE_LOGIN.md`](ANALISE_LOGIN.md). O principal: o código corrigido espera a coluna `senha_hash`, que a tabela atual não tem. Falta a migração.

## Evidências

As capturas da conversa com o agente estão em [`evidencias/`](evidencias/), com o índice do que cada uma mostra.

## Aviso

O `app.py` é **intencionalmente vulnerável**. Ele existe para ser analisado, não para ser reutilizado. Se for aproveitar este código em algum projeto, use o `app_corrigido.py` como ponto de partida.
