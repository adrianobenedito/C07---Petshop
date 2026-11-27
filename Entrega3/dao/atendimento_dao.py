# atendimento_dao.py - SQL da entidade Atendimento e dos itens N:M
# (ServicoPrestado e ProdutoConsumido)
from mysql.connector import Error

from conexao import consultar, executar, get_conexao, like, montar_where

# A listagem reaproveita a view vw_agenda_atendimentos criada na 2ª entrega.
SELECT_AGENDA = "SELECT * FROM vw_agenda_atendimentos"

STATUS = ["Agendado", "Em Andamento", "Concluido", "Cancelado"]


def listar():
    return consultar(SELECT_AGENDA + " ORDER BY dataAtendimento, horaAtendimento")


def buscar(status=None, data=None, nome_animal=None, nome_responsavel=None):
    where, params = montar_where([
        ("status = %s", status),
        ("dataAtendimento = %s", data),
        ("animal LIKE %s", like(nome_animal)),
        ("responsavel LIKE %s", like(nome_responsavel)),
    ])
    return consultar(SELECT_AGENDA + where + " ORDER BY dataAtendimento, horaAtendimento",
                     params)


def buscar_por_id(id_atendimento):
    """Linha da própria tabela (com os ids), usada antes do UPDATE."""
    linhas = consultar(
        "SELECT idAtendimento, dataAtendimento, horaAtendimento, status, valorTotal, "
        "Animal_idAnimal, Funcionario_Pessoa_idPessoa "
        "FROM Atendimento WHERE idAtendimento = %s",
        (id_atendimento,))
    return linhas[0] if linhas else None


def inserir(data, hora, id_animal, id_funcionario):
    """O atendimento nasce 'Agendado' e com valor 0 (DEFAULT da tabela).
    O valor é calculado quando os itens são lançados."""
    sql = ("INSERT INTO Atendimento (dataAtendimento, horaAtendimento, Animal_idAnimal, "
           "Funcionario_Pessoa_idPessoa) VALUES (%s, %s, %s, %s)")
    return executar(sql, (data, hora, id_animal, id_funcionario))[1]


def atualizar(id_atendimento, data, hora, status, id_animal, id_funcionario):
    sql = ("UPDATE Atendimento SET dataAtendimento = %s, horaAtendimento = %s, status = %s, "
           "Animal_idAnimal = %s, Funcionario_Pessoa_idPessoa = %s "
           "WHERE idAtendimento = %s")
    return executar(sql, (data, hora, status, id_animal, id_funcionario, id_atendimento))[0]


def cancelar_agendados_do_dia(data):
    """UPDATE com filtro em várias linhas: cancela os agendamentos de uma data
    (ex.: o petshop vai fechar naquele dia)."""
    sql = ("UPDATE Atendimento SET status = 'Cancelado' "
           "WHERE status = 'Agendado' AND dataAtendimento = %s")
    return executar(sql, (data,))[0]


def concluir(id_atendimento):
    """Chama a procedure da 2ª entrega: muda o status para Concluido, grava o
    total (function fn_valor_atendimento) e dá 1 ponto de fidelidade ao tutor."""
    with get_conexao() as conexao:
        with conexao.cursor() as cursor:
            cursor.callproc("sp_concluir_atendimento", (id_atendimento,))
            conexao.commit()


def remover(id_atendimento):
    """Os itens N:M do atendimento saem junto (ON DELETE CASCADE)."""
    return executar("DELETE FROM Atendimento WHERE idAtendimento = %s", (id_atendimento,))[0]


# ------------------------------------------------------------ itens (N:M)

def listar_itens(id_atendimento):
    """Serviços e produtos do atendimento: JOIN com as tabelas intermediárias."""
    return consultar("""
        SELECT 'Servico' AS tipo, s.idServico AS id, s.nome, sp.quantidade,
               sp.precoCobrado, sp.quantidade * sp.precoCobrado AS subtotal
          FROM ServicoPrestado sp
         INNER JOIN Servico s ON s.idServico = sp.Servico_idServico
         WHERE sp.Atendimento_idAtendimento = %s
        UNION ALL
        SELECT 'Produto', p.idProduto, p.nome, pc.quantidade,
               pc.precoCobrado, pc.quantidade * pc.precoCobrado
          FROM ProdutoConsumido pc
         INNER JOIN Produto p ON p.idProduto = pc.Produto_idProduto
         WHERE pc.Atendimento_idAtendimento = %s
    """, (id_atendimento, id_atendimento))


def _executar_e_recalcular(comandos, id_atendimento):
    """Executa os comandos e recalcula o valorTotal com a function, tudo na
    mesma transação. Se algo falhar (ex.: estoque insuficiente viola o CHECK),
    o rollback desfaz tudo. Devolve as linhas afetadas pelo primeiro comando."""
    conexao = get_conexao()
    cursor = conexao.cursor()
    try:
        afetadas = None
        for sql, params in comandos:
            cursor.execute(sql, params)
            if afetadas is None:
                afetadas = cursor.rowcount
        cursor.execute(
            "UPDATE Atendimento SET valorTotal = fn_valor_atendimento(idAtendimento) "
            "WHERE idAtendimento = %s",
            (id_atendimento,))
        conexao.commit()
        return afetadas
    except Error:
        conexao.rollback()
        raise
    finally:
        cursor.close()
        conexao.close()


def _preco_atual(tabela, coluna_id, id_item):
    """Preço de hoje do serviço ou produto (vira o precoCobrado do item).
    Devolve None se o id não existir."""
    linhas = consultar(f"SELECT preco FROM {tabela} WHERE {coluna_id} = %s", (id_item,))
    return linhas[0]["preco"] if linhas else None


def adicionar_servico(id_atendimento, id_servico, quantidade, observacao):
    """Devolve 0 se o serviço não existir."""
    preco = _preco_atual("Servico", "idServico", id_servico)
    if preco is None:
        return 0
    sql = ("INSERT INTO ServicoPrestado (Atendimento_idAtendimento, Servico_idServico, "
           "quantidade, precoCobrado, observacao) VALUES (%s, %s, %s, %s, %s)")
    return _executar_e_recalcular(
        [(sql, (id_atendimento, id_servico, quantidade, preco, observacao))], id_atendimento)


def adicionar_produto(id_atendimento, id_produto, quantidade):
    """O trigger trg_produtoconsumido_ai baixa o estoque sozinho.
    Se não houver estoque, o CHECK (estoque >= 0) recusa e tudo é desfeito.
    Devolve 0 se o produto não existir."""
    preco = _preco_atual("Produto", "idProduto", id_produto)
    if preco is None:
        return 0
    sql = ("INSERT INTO ProdutoConsumido (Atendimento_idAtendimento, Produto_idProduto, "
           "quantidade, precoCobrado) VALUES (%s, %s, %s, %s)")
    return _executar_e_recalcular(
        [(sql, (id_atendimento, id_produto, quantidade, preco))], id_atendimento)


def remover_servico(id_atendimento, id_servico):
    sql = ("DELETE FROM ServicoPrestado "
           "WHERE Atendimento_idAtendimento = %s AND Servico_idServico = %s")
    return _executar_e_recalcular([(sql, (id_atendimento, id_servico))], id_atendimento)


def remover_produto(id_atendimento, id_produto):
    """Antes de apagar o item, devolve a quantidade ao estoque."""
    devolve = ("UPDATE Produto p "
               "INNER JOIN ProdutoConsumido pc ON pc.Produto_idProduto = p.idProduto "
               "SET p.estoque = p.estoque + pc.quantidade "
               "WHERE pc.Atendimento_idAtendimento = %s AND pc.Produto_idProduto = %s")
    apaga = ("DELETE FROM ProdutoConsumido "
             "WHERE Atendimento_idAtendimento = %s AND Produto_idProduto = %s")
    params = (id_atendimento, id_produto)
    return _executar_e_recalcular([(devolve, params), (apaga, params)], id_atendimento)
