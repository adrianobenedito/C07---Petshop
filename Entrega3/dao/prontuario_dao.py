# prontuario_dao.py - SQL da entidade Prontuario (1:1 com Animal)
from conexao import consultar, executar, like, montar_where

SELECT_PRONTUARIO = """
    SELECT pr.idProntuario, pr.Animal_idAnimal AS idAnimal, a.nome AS animal,
           pr.dataAbertura, pr.alergias, pr.observacoes
      FROM Prontuario pr
     INNER JOIN Animal a ON a.idAnimal = pr.Animal_idAnimal
"""


def listar():
    return consultar(SELECT_PRONTUARIO + " ORDER BY pr.idProntuario")


def buscar(nome_animal=None, alergia=None, aberto_desde=None):
    where, params = montar_where([
        ("a.nome LIKE %s", like(nome_animal)),
        ("pr.alergias LIKE %s", like(alergia)),
        ("pr.dataAbertura >= %s", aberto_desde),
    ])
    return consultar(SELECT_PRONTUARIO + where + " ORDER BY pr.idProntuario", params)


def buscar_por_id(id_prontuario):
    linhas = consultar(SELECT_PRONTUARIO + " WHERE pr.idProntuario = %s", (id_prontuario,))
    return linhas[0] if linhas else None


def inserir(id_animal, data_abertura, alergias, observacoes):
    """O UNIQUE em Animal_idAnimal garante o 1:1: um segundo prontuário para o
    mesmo animal é recusado pelo MySQL (erro 1062)."""
    sql = ("INSERT INTO Prontuario (dataAbertura, alergias, observacoes, Animal_idAnimal) "
           "VALUES (%s, %s, %s, %s)")
    return executar(sql, (data_abertura, alergias, observacoes, id_animal))[1]


def atualizar(id_prontuario, data_abertura, alergias, observacoes):
    sql = ("UPDATE Prontuario SET dataAbertura = %s, alergias = %s, observacoes = %s "
           "WHERE idProntuario = %s")
    return executar(sql, (data_abertura, alergias, observacoes, id_prontuario))[0]


def remover(id_prontuario):
    return executar("DELETE FROM Prontuario WHERE idProntuario = %s", (id_prontuario,))[0]
