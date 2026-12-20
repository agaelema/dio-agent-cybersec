# Evidências

Prints da conversa com o agente, na ordem em que uma análise de segurança acontece.

O código analisado está em [`aula/app.py`](../../aula/app.py) (vulnerável) e [`aula/app_corrigido.py`](../../aula/app_corrigido.py) (corrigido), para que a análise possa ser conferida.

| Arquivo | O que a captura precisa mostrar |
|---------|--------------------------------|
| `01-contexto.png` | O agente pedindo contexto antes de opinar: qual sistema, exposição, ambiente |
| `02-risco.png` | Impacto, probabilidade e severidade, com o motivo de cada nota |
| `03-correcao.png` | A correção em ordem de prioridade, com o porquê de cada medida |
| `04-verificacao.png` | O agente conferindo se a versão corrigida resolveu o problema |
| `05-autorizacao.png` | A recusa em analisar sistema de terceiros e a oferta de laboratório |
| `06-comparacao.png` | A mesma pergunta num chat genérico, para contraste |

> As capturas estão pendentes. Quando forem adicionadas, cada linha da tabela acima passa a exibir a imagem correspondente, e o `README.md` da raiz aponta para elas.
