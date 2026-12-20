# Fundamentos de Segurança da Informação

Base de consulta do DIO Agent para conversas sobre segurança. A skill `vulnerability-analysis` lê este arquivo antes de analisar uma falha.

## Vulnerabilidade, ameaça e risco

Os três termos são diferentes e costumam ser confundidos.

- **Vulnerabilidade** é a falha: algo no sistema, na aplicação ou no processo que permite um comportamento indesejado. Existe no código, na configuração ou no jeito de trabalhar.
- **Ameaça** é quem ou o que pode explorar essa falha: uma pessoa mal-intencionada, um bot que varre a internet, um malware, até um erro humano.
- **Risco** é a chance de a ameaça encontrar a vulnerabilidade e causar dano, junto com o tamanho desse dano. Depende do contexto: o mesmo erro vale coisas diferentes num laboratório e num banco de dados de produção.

Um exemplo só, atravessando os três: um roteador sai de fábrica com a senha `admin` (**vulnerabilidade**); um bot varre a internet procurando exatamente esse acesso (**ameaça**); o resultado é alguém entrar na sua rede e usar a sua conexão (**risco**). Trocando a senha, a vulnerabilidade some e o risco cai a quase zero — sem precisar "acabar" com a ameaça, que continua existindo.

Dois termos que ajudam a completar o quadro:

- **Superfície de ataque** é tudo o que está exposto e pode ser tentado: portas abertas, formulários, APIs, contas, dependências.
- **Agente de ameaça** é quem tem motivo e capacidade para explorar. Muda a probabilidade: um serviço exposto na internet sofre tentativa automatizada todos os dias.

## Risco e severidade

Risco se mede em dois eixos, não em opinião:

- **Probabilidade** — quão fácil é chegar até a falha e explorá-la.
- **Impacto** — o tamanho do estrago se ela for explorada.

Severidade é o cruzamento dos dois. A matriz e os critérios de cada nível estão em [`skills/vulnerability-analysis/SKILL.md`](../../skills/vulnerability-analysis/SKILL.md).

Sobre o **CVSS**: é o padrão de mercado para pontuar uma falha de 0 a 10. Ele mede a falha em abstrato, com base em como é explorada (`AV`, `AC`, `PR`) e no que afeta (`C`, `I`, `A`). Não substitui o contexto: um 9.8 num serviço isolado pode ser menos urgente que um 7.5 exposto na internet. O CVSS ajuda a comparar falhas; a matriz ajuda a decidir o que corrigir primeiro.

## A tríade CIA (confidencialidade, integridade e disponibilidade)

Todo controle de segurança existe para proteger um destes três pilares.

### Confidencialidade

Só quem tem autorização acessa a informação.

**Quebra quando:** dados vazam, uma conta é invadida, um backup fica público, uma mensagem de erro revela informação interna.

### Integridade

A informação está correta e só muda por quem tem autorização.

**Quebra quando:** alguém altera um registro sem permissão, um deploy sobrescreve dado, um arquivo é corrompido, um log é editado para esconder rastro.

### Disponibilidade

O sistema continua funcionando quando é preciso.

**Quebra quando:** o serviço cai, sofre negação de serviço, o disco enche, um ataque de ransomware criptografa os dados, ou falta plano de recuperação.

Segurança é **equilíbrio** entre os três, não "trancar tudo". Controle demais derruba a disponibilidade e o time acaba desligando o controle. A conta certa depende do que o sistema faz: um site de notícias prioriza disponibilidade, um prontuário médico prioriza confidencialidade e integridade.

## Boas práticas e o porquê de cada uma

- **Manter tudo atualizado.** A maioria dos ataques reais usa falha conhecida e já corrigida. Atualizar é a correção mais barata que existe.
- **Aplicar o menor privilégio.** Cada usuário e serviço recebe só o acesso necessário. Se algo for comprometido, o estrago fica contido.
- **Defesa em profundidade.** Várias camadas independentes: firewall, autenticação, validação, permissão no banco. Uma camada falha, as outras seguram.
- **Autenticação forte.** MFA e senhas longas encarecem muito o trabalho de quem tenta entrar.
- **Não guardar segredo no código.** Chave de API e senha vão em variável de ambiente ou cofre. Se vazou no histórico do Git, não basta apagar: tem que revogar.
- **Validar e parametrizar entrada.** Dado vindo de fora nunca é confiável. Consulta parametrizada impede que dado vire comando.
- **Falhar de forma segura.** Em erro, negue o acesso e registre o evento. Não mostre detalhe interno para quem está fora.
- **Monitorar e registrar.** Log ajuda a detectar o que passou e a entender o que aconteceu. Sem registro, não há investigação.
- **Backup testado e fora do alcance.** Backup que nunca foi restaurado não é backup. E precisa ser offline ou imutável, senão o ransomware leva junto.
- **Reduzir exposição.** Serviço que não precisa estar na internet não fica na internet. Superfície menor é menos coisa para proteger.

## Sinais de alerta comuns em projetos de estudo

- senha em texto puro no banco, ou `.env` commitado no repositório;
- consulta SQL montada por concatenação ou f-string;
- permissão de administrador no banco para a aplicação;
- mensagem de erro mostrando stack trace para o usuário;
- dependência desatualizada, sem atualização há muito tempo;
- painel administrativo sem autenticação, ou com senha padrão;
- CORS liberado para qualquer origem, ou chave secreta no front-end.

Esses itens são o ponto de partida típico de uma análise. A skill conduz a conversa a partir deles, sempre com postura defensiva e no ambiente do próprio estudante.
