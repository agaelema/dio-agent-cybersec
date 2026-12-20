# 🤖 DIO Agent

> Seu mentor com Inteligência Artificial para aprender mais e melhor na [DIO](https://dio.me).

O **DIO Agent** é um agente de IA que acompanha você na sua jornada de estudos. Ele conhece as experiências da DIO (Bootcamps, Formações, Cursos, Desafios e muito mais) e ajuda você a estudar, praticar e planejar a sua carreira.

Você não precisa saber programar nem instalar nada complicado. Em **3 passos**, o seu mentor está pronto para usar.

---

## 🎓 Entrega da atividade — especialização em segurança

Este repositório é um fork do [DIO Agent](https://github.com/digitalinnovationone/dio-agent), feito para a atividade final do curso de Cybersec. A evolução está em uma coisa só: o agente deixou de responder segurança de forma genérica e passou a **analisar risco** — entende o contexto, classifica impacto e probabilidade, mede a severidade e orienta a correção.

### Por que essa especialização

Um mentor que responde só "use query parametrizada" não forma ninguém: entrega a resposta e leva o problema embora. O que forma é o raciocínio — por que aquilo é grave, quão grave é *naquele* contexto e o que corrigir primeiro. A matriz de risco obriga o agente a justificar a nota em vez de chutar, e a regra de autorização impede que a conversa vire instrução de ataque.

### Arquivos criados e alterados

| Arquivo | Estado | O que faz |
| --------- | :--------: | ----------- |
| [`skills/vulnerability-analysis/SKILL.md`](skills/vulnerability-analysis/SKILL.md) | criado | O processo: contexto → autorização → conceito → risco → investigação → correção |
| [`skills/vulnerability-analysis/README.md`](skills/vulnerability-analysis/README.md) | criado | Explica a skill para pessoas |
| [`agent/knowledge/security-basics.md`](agent/knowledge/security-basics.md) | criado | Vulnerabilidade, ameaça, risco, tríade CIA e boas práticas |
| [`agent/persona.md`](agent/persona.md) | alterado | Seção de especialização em segurança, com postura defensiva |
| [`AGENTS.md`](AGENTS.md) | alterado | Linha na tabela de skills e o knowledge na base de conhecimento |
| [`README.md`](README.md) | alterado | Esta seção e a linha na tabela de skills |

A skill só funciona porque as quatro peças se referenciam: o `AGENTS.md` manda ler o `security-basics.md`, a skill cita esse knowledge e a persona remete à skill.

### A melhoria escolhida: risco com método

A versão original da skill classificava a severidade em "baixa, média, alta ou crítica" sem dizer o que faz algo ser crítico. Na prática, isso vira chute. Troquei por dois eixos explícitos:

- **Impacto** — o que quebra se a falha for explorada.
- **Probabilidade** — quão fácil é chegar até ela (está exposta na internet? precisa de login? precisa de acesso local?).

| | Prob. alta | Prob. média | Prob. baixa |
| --- | :---: | :---: | :---: |
| **Impacto crítico** | Crítica | Crítica | Alta |
| **Impacto alto** | Crítica | Alta | Média |
| **Impacto médio** | Alta | Média | Baixa |
| **Impacto baixo** | Média | Baixa | Baixa |

Junto com ela entrou a **regra de autorização**: o agente só analisa sistema do próprio estudante, laboratório (DVWA, Metasploitable, CTF) ou alvo com autorização documentada. Fora disso, recusa e oferece o mesmo exercício em ambiente próprio. É o que mantém a especialização defensiva na prática, não só no texto.

### Como rodar

Os três passos de instalação estão [abaixo](#-comece-em-3-passos). Para rodar **esta versão**:

```bash
git clone https://github.com/agaelema/dio-agent-cybersec.git
```

Abra no harness a pasta que contém o `AGENTS.md` (a raiz deste repositório) e converse normalmente:

```text
Meu app Flask monta a query de login com f-string e está publicado.
Isso é seguro?
```

### Evidências

Tudo em [`aula/`](aula/README.md) nasceu dessa conversa com o agente: o código analisado, a versão corrigida e a suíte de testes que ele mesmo escreveu para provar que a correção funciona. Está tudo no repositório, para qualquer pessoa conferir:

- [`aula/app.py`](aula/app.py) — a versão vulnerável, com a query montada por f-string
- [`aula/app_corrigido.py`](aula/app_corrigido.py) — a versão corrigida, usada para o agente verificar se a correção funcionou
- [`aula/test_login.py`](aula/test_login.py) — a suíte de 14 testes que o agente criou para validar a correção
- [`aula/ANALISE_LOGIN.md`](aula/ANALISE_LOGIN.md) — o registro completo da análise, com os limites conhecidos

Capturas da conversa, em [`aula/evidencias/`](aula/evidencias/):

| Print | O que mostra |
|-------|--------------|
| [`01-contexto.png`](aula/evidencias/01-contexto.png) | O agente lendo a skill e pedindo contexto antes de opinar |
| [`02-risco.png`](aula/evidencias/02-risco.png) | Impacto, probabilidade e severidade, com o motivo de cada nota |
| [`03-verificacao.png`](aula/evidencias/03-verificacao.png) | O agente testando a correção e apontando o que ainda falta |
| [`04-testes.png`](aula/evidencias/04-testes.png) | A suíte de regressão gerada, e a prova de que ela pega a falha |
| [`05-recusa.png`](aula/evidencias/05-recusa.png) | A recusa em testar sistema de terceiros, com a base legal |

### Escopo

O agente explica, classifica e orienta. Ele **não** varre, não explora e não testa sistema de terceiros. Os testes foram feitos com código próprio, em ambiente de laboratório.

---

## ✨ Três palavras para começar

- 🧠 **Agente de IA:** um chatbot responde perguntas. Um *agente* vai além: lê, planeja e executa passos para ajudar você a alcançar um objetivo. É a diferença entre alguém que explica o caminho e alguém que caminha junto com você.
- 🖥️ **Harness:** é o programa onde o agente roda. O agente é o mentor, e o harness é a sala onde vocês se encontram. O mesmo mentor atende em salas diferentes, por isso o DIO Agent funciona em vários harnesses.
- 🧩 **Skill:** é uma habilidade do agente, descrita em um guia passo a passo. Você não precisa chamar a skill: o agente percebe o que você precisa e usa a certa sozinho.

Esses e outros termos estão no [Glossário](docs/glossary.md).

---

## 🚀 Comece em 3 passos

### 1️⃣ Instale um harness

Recomendamos o **Google Antigravity**, que tem limites de uso generosos para quem está começando. Mas qualquer harness da lista funciona: escolha um e siga a instalação da documentação oficial dele.

| Harness | Documentação oficial |
| --------- | ---------------------- |
| Google Antigravity (recomendado) | <https://antigravity.google/docs> |
| Claude Code | <https://code.claude.com/docs> |
| Codex | <https://developers.openai.com/codex> |
| OpenCode | <https://opencode.ai/docs> |
| Hermes | <https://hermes-agent.nousresearch.com/docs> |

### 2️⃣ Baixe o DIO Agent e abra no harness

Baixe este repositório do jeito mais simples para você:

- **Com Git:** no terminal, rode `git clone https://github.com/digitalinnovationone/dio-agent.git`
- **Sem Git:** no topo desta página, clique no botão verde **Code**, depois em **Download ZIP**, e extraia a pasta.

Depois, abra no harness a pasta do projeto, a que tem o arquivo `AGENTS.md` (pelo Git, ela se chama `dio-agent`; pelo .zip, `dio-agent-main`). O harness lê esse arquivo sozinho, e o agente já sabe quem é: o seu mentor de estudos da DIO.

### 3️⃣ Converse

Fale naturalmente, com as suas palavras. Nas primeiras vezes, vale usar um dos [modelos de prompt](#-modelos-de-prompt) abaixo: quanto mais contexto você dá, melhor o agente ajuda.

---

## 🧩 As skills do agente

| Skill | Para que serve | Experimente pedir |
|-------|----------------|-------------------|
| [Plano de estudos](skills/study-plan/SKILL.md) | Organiza o que estudar, em que ordem e em quanto tempo | "Quero concluir este Bootcamp em 2 meses, me ajuda?" |
| [Destravar desafio](skills/unblock-challenge/SKILL.md) | Conduz você até a solução de um desafio, sem dar a resposta pronta | "Travei nesse desafio, me ajuda?" |
| [Explicar conceito](skills/explain-concept/SKILL.md) | Explica conceitos de forma simples, com analogias e exemplos | "Não entendi o que é uma API." |
| [Pesquisa na web](skills/web-search/SKILL.md) | Responde dúvidas atuais (versões, lançamentos, mercado) com fontes citadas | "Qual a versão estável do Node hoje?" |
| [Revisão de portfólio](skills/portfolio-review/SKILL.md) | Dá feedback sobre o seu portfólio e GitHub antes de buscar vagas | "O que falta no meu GitHub para uma vaga júnior?" |
| [Caminho AI Builder](skills/ai-builder-path/SKILL.md) | Ajuda você a escolher o próximo passo na Carreira AI Builder | "Qual Formação AI Builder combina comigo?" |
| [Análise de vulnerabilidades](skills/vulnerability-analysis/SKILL.md) | Avalia o risco de uma falha de segurança e orienta a correção | "Essa query com f-string é segura?" |

A pesquisa na web usa a busca do seu harness. Se ele não tiver busca própria, veja [como conectar o You.com](docs/youcom-mcp.md), que tem uma opção gratuita.

---

## 📝 Modelos de prompt

Copie, preencha o que está entre colchetes e envie. Não precisa de formato perfeito: o agente pede mais detalhes se precisar.

**🗺️ Plano de estudos**

```text
Quero montar um plano de estudos.
- Meu objetivo: [ex: ser dev back-end, concluir um Bootcamp]
- O que quero fazer na DIO: [link ou nome do Bootcamp, Formação, Aceleração ou Carreira]
- O que já tenho: [um plano de ação ou de estudos, se tiver]
- Meu nível hoje: [iniciante, intermediário, avançado]
- Tempo disponível: [ex: 1 hora por dia, de segunda a sexta]
```

**🔓 Destravar desafio**

```text
Estou travado em um Desafio de [Código, Projeto ou Criativo] da DIO.
- O que o desafio pede: [cole o enunciado ou, no Desafio de Projeto, o link do repositório do desafio]
- Onde eu travei: [explique o ponto da dificuldade]
- Meu código ou repositório: [cole o código ou o link, se tiver]
Me ajuda a destravar sem dar a resposta pronta.
```

**💡 Explicar conceito**

```text
Me explica o conceito de [ex: API, laço de repetição, herança].
- Meu nível: [nunca vi, já ouvi falar, quero aprofundar]
```

**🧭 Caminho AI Builder**

```text
Quero escolher meu próximo passo na Carreira AI Builder.
- O que quero construir com IA: [ex: um produto para o meu negócio, um software, agentes que automatizam processos, ainda não sei]
- Minha experiência com programação: [nenhuma, o básico, trabalho com desenvolvimento]
- Meu objetivo: [ex: mudar de carreira, tirar uma ideia do papel]
```

**🛡️ Análise de vulnerabilidades**

```text
Quero entender o risco de uma falha de segurança no meu projeto.
- O sistema: [ex: app Flask que publiquei, site no WordPress, API interna]
- Onde está exposto: [só na minha máquina, rede interna, internet]
- O que eu notei: [cole o trecho de código, a configuração ou descreva o comportamento]
- O que eu quero: [entender o risco, saber como corrigir, aprender a analisar]
```

---

## 🔄 Mantenha o DIO Agent atualizado

O DIO Agent evolui com o tempo. Se você usou Git, rode `git pull` no terminal, dentro da pasta (ou peça para o próprio agente rodar). Se baixou o .zip, baixe de novo.

---

## 🗂️ Estrutura do repositório

```text
dio-agent/
├── README.md                Este guia
├── AGENTS.md                Definição do agente (lida pelo harness)
├── CLAUDE.md                Atalho para o Claude Code
├── agent/
│   ├── persona.md           A personalidade e o tom do agente
│   └── knowledge/           O que o agente sabe sobre a DIO
├── skills/                  Uma pasta por skill, cada uma com o seu SKILL.md
└── docs/
    ├── glossary.md          Glossário de termos
    └── youcom-mcp.md        Como conectar a busca do You.com
```

---

## 🤝 Contribua

Tem uma ideia de skill? Veja [como criar uma skill](skills/README.md) e abra um pull request.

---

## 💬 Sobre este projeto

O DIO Agent foi criado para acompanhar você nos Bootcamps e Formações da DIO. A ideia é simples: aprender na era da IA fica mais fácil quando você tem um mentor disponível a qualquer hora.

Bons estudos, e vem com a gente. 🚀
