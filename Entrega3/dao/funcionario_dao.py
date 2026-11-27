# funcionario_dao.py - SQL da entidade Funcionario (subtipo de Pessoa)
from mysql.connector import Error

from conexao import consultar, executar, get_conexao, like, montar_where

# O LEFT JOIN com "sup" traz o nome do supervisor (auto-relacionamento).
SELECT_FUNCIONARIO = """
    SELECT p.idPessoa, p.nome, p.cpf, p.email, p.telefone, p.dataNascimento,
           f.cargo, f.salario, f.dataAdmissao,
           f.supervisor_idPessoa, sup.nome AS supervisor
      FROM Pessoa p
     INNER JOIN Funcionario f ON f.Pessoa_idPessoa = p.idPessoa
      LEFT JOIN Pessoa sup    ON sup.idPessoa = f.supervisor_idPessoa
"""

CARGOS = ["Veterinario", "Tosador", "Atendente", "Gerente"]


def listar():
    return consultar(SELECT_FUNCIONARIO + " ORDER BY f.cargo, p.nome")


def buscar(nome=None, cargo=None, salario_minimo=None, id_supervisor=None):
    where, params = montar_where([
        ("p.nome LIKE %s", like(nome)),
        ("f.cargo = %s", cargo),
        ("f.salario >= %s", salario_minimo),
        ("f.supervisor_idPessoa = %s", id_supervisor),
    ])
    return consultar(SELECT_FUNCIONARIO + where + " ORDER BY f.cargo, p.nome", params)


def buscar_por_id(id_pessoa):
    linhas = consultar(SELECT_FUNCIONARIO + " WHERE p.idPessoa = %s", (id_pessoa,))
    return linhas[0] if linhas else None


def inserir(nome, cpf, email, telefone, nascimento, cargo, salario, admissao, id_supervisor):
    """Mesma ideia do cliente: Pessoa primeiro, depois Funcionario, na mesma transação."""
    conexao = get_conexao()
    cursor = conexao.cursor()
    try:
        cursor.execute(
            "INSERT INTO Pessoa (nome, cpf, email, telefone, dataNascimento) "
            "VALUES (%s, %s, %s, %s, %s)",
            (nome, cpf, email, telefone, nascimento))
        id_pessoa = cursor.lastrowid

        cursor.execute(
            "INSERT INTO Funcionario (Pessoa_idPessoa, cargo, salario, dataAdmissao, "
            "supervisor_idPessoa) VALUES (%s, %s, %s, %s, %s)",
            (id_pessoa, cargo, salario, admissao, id_supervisor))

        conexao.commit()
        return id_pessoa
    except Error:
        conexao.rollback()
        raise
    finally:
        cursor.close()
        conexao.close()


def atualizar(id_pessoa, nome, cpf, email, telefone, nascimento,
              cargo, salario, admissao, id_supervisor):
    conexao = get_conexao()
    cursor = conexao.cursor()
    try:
        cursor.execute(
            "UPDATE Pessoa SET nome = %s, cpf = %s, email = %s, telefone = %s, "
            "dataNascimento = %s WHERE idPessoa = %s",
            (nome, cpf, email, telefone, nascimento, id_pessoa))
        cursor.execute(
            "UPDATE Funcionario SET cargo = %s, salario = %s, dataAdmissao = %s, "
            "supervisor_idPessoa = %s WHERE Pessoa_idPessoa = %s",
            (cargo, salario, admissao, id_supervisor, id_pessoa))
        conexao.commit()
    except Error:
        conexao.rollback()
        raise
    finally:
        cursor.close()
        conexao.close()


def reajustar_salarios(percentual, cargo=None):
    """UPDATE em várias linhas: sem filtro (todos) ou filtrando pelo cargo."""
    sql = "UPDATE Funcionario SET salario = ROUND(salario * (1 + %s / 100), 2)"
    if cargo is None:
        return executar(sql, (percentual,))[0]
    return executar(sql + " WHERE cargo = %s", (percentual, cargo))[0]


def remover(id_pessoa):
    """Se o funcionário tiver atendimentos ou subordinados, a FOREIGN KEY
    impede a exclusão e o MySQL devolve o erro 1451."""
    conexao = get_conexao()
    cursor = conexao.cursor()
    try:
        cursor.execute("DELETE FROM Funcionario WHERE Pessoa_idPessoa = %s", (id_pessoa,))
        removidos = cursor.rowcount
        cursor.execute(
            "DELETE FROM Pessoa WHERE idPessoa = %s "
            "AND idPessoa NOT IN (SELECT Pessoa_idPessoa FROM Cliente)",
            (id_pessoa,))
        conexao.commit()
        return removidos
    except Error:
        conexao.rollback()
        raise
    finally:
        cursor.close()
        conexao.close()
