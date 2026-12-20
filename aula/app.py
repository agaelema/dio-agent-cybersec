import sqlite3

def fazer_login(usuario, senha):
    # Abre (ou cria, se ainda não existir) o arquivo do banco de dados SQLite.
    conexao = sqlite3.connect('banco_de_dados.db')
    # Cria um cursor, usado para executar comandos SQL na conexão.
    cursor = conexao.cursor()

    # Monta a consulta para localizar um usuário com essas credenciais.
    # Atenção: inserir os valores diretamente na string permite injeção de SQL.
    query = f"SELECT * FROM usuarios WHERE username = '{usuario}' AND password = '{senha}'"

    # Executa a consulta e busca a primeira linha correspondente, se houver.
    cursor.execute(query)
    resultado = cursor.fetchone()
    # Fecha a conexão com o banco após a consulta.
    conexao.close()

    # Uma linha encontrada significa que as credenciais foram aceitas.
    if resultado:
        return "Acesso Permitido!"
    else:
        # Nenhuma linha encontrada: não há correspondência para as credenciais.
        return "Acesso Negado!"
