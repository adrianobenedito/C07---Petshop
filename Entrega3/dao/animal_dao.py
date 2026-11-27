# animal_dao.py - SQL da entidade Animal
from conexao import consultar, executar, like, montar_where

SELECT_ANIMAL = """
    SELECT a.idAnimal, a.nome, a.especie, a.raca, a.dataNascimento, a.sexo,
           a.porte, a.pesoKg, a.castrado,
           a.Cliente_Pessoa_idPessoa AS idTutor, p.nome AS tutor
      FROM Animal a
     INNER JOIN Pessoa p ON p.idPessoa = a.Cliente_Pessoa_idPessoa
"""

ESPECIES = ["Cao", "Gato", "Ave", "Roedor", "Reptil"]
SEXOS = ["Macho", "Femea"]
PORTES = ["Pequeno", "Medio", "Grande"]


def listar():
    return consultar(SELECT_ANIMAL + " ORDER BY a.nome")


def buscar(nome=None, especie=None, porte=None, id_tutor=None):
    where, params = montar_where([
        ("a.nome LIKE %s", like(nome)),
        ("a.especie = %s", especie),
        ("a.porte = %s", porte),
        ("a.Cliente_Pessoa_idPessoa = %s", id_tutor),
    ])
    return consultar(SELECT_ANIMAL + where + " ORDER BY a.nome", params)


def buscar_por_id(id_animal):
    linhas = consultar(SELECT_ANIMAL + " WHERE a.idAnimal = %s", (id_animal,))
    return linhas[0] if linhas else None


def inserir(nome, especie, raca, nascimento, sexo, porte, peso, castrado, id_tutor):
    sql = ("INSERT INTO Animal (nome, especie, raca, dataNascimento, sexo, porte, "
           "pesoKg, castrado, Cliente_Pessoa_idPessoa) "
           "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)")
    _, id_gerado = executar(sql, (nome, especie, raca, nascimento, sexo, porte,
                                  peso, castrado, id_tutor))
    return id_gerado


def atualizar(id_animal, nome, especie, raca, nascimento, sexo, porte, peso, castrado, id_tutor):
    sql = ("UPDATE Animal SET nome = %s, especie = %s, raca = %s, dataNascimento = %s, "
           "sexo = %s, porte = %s, pesoKg = %s, castrado = %s, "
           "Cliente_Pessoa_idPessoa = %s WHERE idAnimal = %s")
    return executar(sql, (nome, especie, raca, nascimento, sexo, porte,
                          peso, castrado, id_tutor, id_animal))[0]


def remover(id_animal):
    """O prontuário e os atendimentos do animal saem junto (ON DELETE CASCADE)."""
    return executar("DELETE FROM Animal WHERE idAnimal = %s", (id_animal,))[0]
