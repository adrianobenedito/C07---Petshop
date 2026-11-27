# cliente_dao.py - SQL da entidade Cliente (subtipo de Pessoa)
from mysql.connector import Error

from conexao import consultar, get_conexao, like, montar_where

# Herança: os dados comuns ficam em Pessoa e os próprios do cliente em Cliente.
# O JOIN pela chave compartilhada (idPessoa) junta as duas tabelas.
SELECT_CLIENTE = """
    SELECT p.idPessoa, p.nome, p.cpf, p.email, p.telefone, p.dataNascimento,
           c.dataCadastro, c.pontosFidelidade, c.preferenciaContato
      FROM Pessoa p
     INNER JOIN Cliente c ON c.Pessoa_idPessoa = p.idPessoa
"""

PREFERENCIAS = ["Telefone", "Email", "WhatsApp"]


def listar():
    return consultar(SELECT_CLIENTE + " ORDER BY p.nome")


def buscar(nome=None, cpf=None, preferencia=None, pontos_minimos=None):
    where, params = montar_where([
        ("p.nome LIKE %s", like(nome)),
        ("p.cpf = %s", cpf),
        ("c.preferenciaContato = %s", preferencia),
        ("c.pontosFidelidade >= %s", pontos_minimos),
    ])
    return consultar(SELECT_CLIENTE + where + " ORDER BY p.nome", params)


def buscar_por_id(id_pessoa):
    linhas = consultar(SELECT_CLIENTE + " WHERE p.idPessoa = %s", (id_pessoa,))
    return linhas[0] if linhas else None


def inserir(nome, cpf, email, telefone, nascimento, preferencia):
    """Grava a Pessoa e depois o Cliente com o mesmo id, numa única transação:
    se o segundo INSERT falhar, o rollback desfaz o primeiro."""
    conexao = get_conexao()
    cursor = conexao.cursor()
    try:
        cursor.execute(
            "INSERT INTO Pessoa (nome, cpf, email, telefone, dataNascimento) "
            "VALUES (%s, %s, %s, %s, %s)",
            (nome, cpf, email, telefone, nascimento))
        id_pessoa = cursor.lastrowid

        cursor.execute(
            "INSERT INTO Cliente (Pessoa_idPessoa, dataCadastro, preferenciaContato) "
            "VALUES (%s, CURDATE(), %s)",
            (id_pessoa, preferencia))

        conexao.commit()
        return id_pessoa
    except Error:
        conexao.rollback()
        raise
    finally:
        cursor.close()
        conexao.close()


def atualizar(id_pessoa, nome, cpf, email, telefone, nascimento, preferencia, pontos):
    """Por causa da herança, são dois UPDATEs (Pessoa e Cliente) na mesma transação."""
    conexao = get_conexao()
    cursor = conexao.cursor()
    try:
        cursor.execute(
            "UPDATE Pessoa SET nome = %s, cpf = %s, email = %s, telefone = %s, "
            "dataNascimento = %s WHERE idPessoa = %s",
            (nome, cpf, email, telefone, nascimento, id_pessoa))
        cursor.execute(
            "UPDATE Cliente SET preferenciaContato = %s, pontosFidelidade = %s "
            "WHERE Pessoa_idPessoa = %s",
            (preferencia, pontos, id_pessoa))
        conexao.commit()
    except Error:
        conexao.rollback()
        raise
    finally:
        cursor.close()
        conexao.close()


def remover(id_pessoa):
    """Remove o cliente pelo id. A Pessoa só é apagada se não for também
    funcionária (a Camila, por exemplo, é as duas coisas).
    Os animais do cliente são apagados pelo ON DELETE CASCADE."""
    conexao = get_conexao()
    cursor = conexao.cursor()
    try:
        cursor.execute("DELETE FROM Cliente WHERE Pessoa_idPessoa = %s", (id_pessoa,))
        removidos = cursor.rowcount
        cursor.execute(
            "DELETE FROM Pessoa WHERE idPessoa = %s "
            "AND idPessoa NOT IN (SELECT Pessoa_idPessoa FROM Funcionario)",
            (id_pessoa,))
        conexao.commit()
        return removidos
    except Error:
        conexao.rollback()
        raise
    finally:
        cursor.close()
        conexao.close()
