# prontuarios.py - CRUD da tabela Prontuario (1:1 com Animal)
from banco import consultar, executar, ler, menu, mostrar

SELECT_PRONTUARIO = """
    SELECT pr.*, a.nome AS animal
      FROM Prontuario pr
     INNER JOIN Animal a ON a.idAnimal = pr.Animal_idAnimal
"""


def listar():
    mostrar(consultar(SELECT_PRONTUARIO + " ORDER BY pr.idProntuario"))


def buscar():
    nome = ler("Nome do animal contém") or ""
    mostrar(consultar(SELECT_PRONTUARIO + " WHERE a.nome LIKE %s", (f"%{nome}%",)))


def cadastrar():
    """O UNIQUE em Animal_idAnimal garante o 1:1: um 2º prontuário do mesmo animal é recusado."""
    executar(
        "INSERT INTO Prontuario (Animal_idAnimal, dataAbertura, alergias, observacoes) "
        "VALUES (%s, CURDATE(), %s, %s)",
        (ler("Id do animal"), ler("Alergias"), ler("Observações")))
    print("\n  Prontuário cadastrado.")


def atualizar():
    id_prontuario = ler("Id do prontuário")
    linhas = consultar("SELECT * FROM Prontuario WHERE idProntuario = %s", (id_prontuario,))
    if not linhas:
        print("\n  Prontuário não encontrado.")
        return
    atual = linhas[0]
    print("  Enter mantém o valor atual.")
    executar(
        "UPDATE Prontuario SET alergias = %s, observacoes = %s WHERE idProntuario = %s",
        (ler("Alergias", atual["alergias"]),
         ler("Observações", atual["observacoes"]),
         id_prontuario))
    print("\n  Prontuário atualizado.")


def remover():
    id_prontuario = ler("Id do prontuário")
    if executar("DELETE FROM Prontuario WHERE idProntuario = %s", (id_prontuario,)):
        print("\n  Prontuário removido.")
    else:
        print("\n  Prontuário não encontrado.")


def abrir():
    menu("PRONTUÁRIOS", [
        ("Listar todos", listar),
        ("Buscar por nome do animal", buscar),
        ("Cadastrar", cadastrar),
        ("Atualizar (por id)", atualizar),
        ("Remover (por id)", remover),
    ])
