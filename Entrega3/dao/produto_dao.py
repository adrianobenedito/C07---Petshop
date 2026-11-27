# produto_dao.py - SQL da entidade Produto
from conexao import consultar, executar, like, montar_where

SELECT_PRODUTO = """
    SELECT idProduto, nome, categoria, preco, estoque, validade
      FROM Produto
"""

CATEGORIAS = ["Racao", "Brinquedo", "Higiene", "Medicamento", "Acessorio"]


def listar():
    return consultar(SELECT_PRODUTO + " ORDER BY categoria, nome")


def buscar(nome=None, categoria=None, estoque_ate=None, vence_ate=None):
    where, params = montar_where([
        ("nome LIKE %s", like(nome)),
        ("categoria = %s", categoria),
        ("estoque <= %s", estoque_ate),
        ("validade <= %s", vence_ate),
    ])
    return consultar(SELECT_PRODUTO + where + " ORDER BY categoria, nome", params)


def buscar_por_id(id_produto):
    linhas = consultar(SELECT_PRODUTO + " WHERE idProduto = %s", (id_produto,))
    return linhas[0] if linhas else None


def inserir(nome, categoria, preco, estoque, validade):
    sql = ("INSERT INTO Produto (nome, categoria, preco, estoque, validade) "
           "VALUES (%s, %s, %s, %s, %s)")
    return executar(sql, (nome, categoria, preco, estoque, validade))[1]


def atualizar(id_produto, nome, categoria, preco, estoque, validade):
    sql = ("UPDATE Produto SET nome = %s, categoria = %s, preco = %s, estoque = %s, "
           "validade = %s WHERE idProduto = %s")
    return executar(sql, (nome, categoria, preco, estoque, validade, id_produto))[0]


def reajustar_precos(percentual, categoria=None):
    sql = "UPDATE Produto SET preco = ROUND(preco * (1 + %s / 100), 2)"
    if categoria is None:
        return executar(sql, (percentual,))[0]
    return executar(sql + " WHERE categoria = %s", (percentual, categoria))[0]


def remover(id_produto):
    return executar("DELETE FROM Produto WHERE idProduto = %s", (id_produto,))[0]
