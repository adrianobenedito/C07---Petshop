# servico_dao.py - SQL da entidade Servico
from conexao import consultar, executar, like, montar_where

SELECT_SERVICO = """
    SELECT idServico, nome, categoria, preco, duracaoEstimada, descricao
      FROM Servico
"""

CATEGORIAS = ["Banho", "Tosa", "Consulta", "Vacina", "Exame", "Hospedagem"]


def listar():
    return consultar(SELECT_SERVICO + " ORDER BY categoria, nome")


def buscar(nome=None, categoria=None, preco_maximo=None):
    where, params = montar_where([
        ("nome LIKE %s", like(nome)),
        ("categoria = %s", categoria),
        ("preco <= %s", preco_maximo),
    ])
    return consultar(SELECT_SERVICO + where + " ORDER BY categoria, nome", params)


def buscar_por_id(id_servico):
    linhas = consultar(SELECT_SERVICO + " WHERE idServico = %s", (id_servico,))
    return linhas[0] if linhas else None


def inserir(nome, descricao, preco, duracao, categoria):
    sql = ("INSERT INTO Servico (nome, descricao, preco, duracaoEstimada, categoria) "
           "VALUES (%s, %s, %s, %s, %s)")
    return executar(sql, (nome, descricao, preco, duracao, categoria))[1]


def atualizar(id_servico, nome, descricao, preco, duracao, categoria):
    sql = ("UPDATE Servico SET nome = %s, descricao = %s, preco = %s, "
           "duracaoEstimada = %s, categoria = %s WHERE idServico = %s")
    return executar(sql, (nome, descricao, preco, duracao, categoria, id_servico))[0]


def reajustar_precos(percentual, categoria=None):
    """UPDATE sem filtro (catálogo inteiro) ou com filtro (uma categoria).
    O histórico não muda: os atendimentos guardam o precoCobrado."""
    sql = "UPDATE Servico SET preco = ROUND(preco * (1 + %s / 100), 2)"
    if categoria is None:
        return executar(sql, (percentual,))[0]
    return executar(sql + " WHERE categoria = %s", (percentual, categoria))[0]


def remover(id_servico):
    return executar("DELETE FROM Servico WHERE idServico = %s", (id_servico,))[0]
