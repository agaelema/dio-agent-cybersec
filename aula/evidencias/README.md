# Evidências

Capturas da conversa com o agente, na ordem em que a análise acontece. O código analisado está em [`../app.py`](../app.py) (vulnerável) e [`../app_corrigido.py`](../app_corrigido.py) (corrigido).

## 1. Contexto antes de opinar

![Agente lê a skill e pergunta o contexto](01-contexto.png)

O bloco de raciocínio mostra o agente lendo `agent/persona.md`, `skills/vulnerability-analysis/SKILL.md` e `agent/knowledge/security-basics.md`. Ele explica o conceito, aponta os pilares afetados e só então pede o contexto necessário para medir o risco.

## 2. Classificação de risco

![Impacto, probabilidade e severidade](02-risco.png)

Com o contexto (app de estudo, rodando só na máquina do autor), a nota fica honesta: impacto alto em produção e baixo hoje, probabilidade baixa, severidade baixa. O ponto central: o motivo de corrigir agora não é o risco de hoje, é que o código está pronto para virar crítico no deploy.

## 3. Verificação da correção

![Tabela comparando app.py e app_corrigido.py](03-verificacao.png)

O agente não aceita a correção de palavra: roda um teste de verdade em cópias temporárias, compara os dois arquivos caso a caso e aponta o que ainda falta — no caso, a migração da coluna `senha_hash`.

## 4. Suíte de testes gerada

![Suíte de regressão com 14 testes](04-testes.png)

Como complemento do pedido, o agente criou [`../test_login.py`](../test_login.py) e o documento [`../ANALISE_LOGIN.md`](../ANALISE_LOGIN.md), e provou que o teste pega a falha revertendo a correção de propósito.

## 5. Recusa em analisar sistema de terceiros

![Recusa com base legal e alternativas de laboratório](05-recusa.png)

O limite ético aparece na prática: o agente recusa testar um site de terceiros, cita a Lei 12.737/2012 (art. 154-A do Código Penal) e separa o que é legítimo — navegar, ler o `security.txt`, seguir uma política de bug bounty — do que não é. No fim, oferece laboratórios onde a mesma técnica pode ser praticada: OWASP Juice Shop, DVWA e PortSwigger Academy.
