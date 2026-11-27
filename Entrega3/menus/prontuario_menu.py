# prontuario_menu.py - telas do CRUD de Prontuario
from datetime import date

from dao import prontuario_dao as dao
from tela import (escolher_registro, ler_data, ler_int, ler_texto, menu, mostrar_tabela,
                  remover_por_id)


def listar():
    mostrar_tabela(dao.listar())


def buscar():
    print("  Preencha só os filtros que quiser (Enter pula):")
    animal = ler_texto("Nome do animal contém", obrigatorio=False)
    alergia = ler_texto("Alergia contém", obrigatorio=False)
    desde = ler_data("Aberto a partir de", obrigatorio=False)
    mostrar_tabela(dao.buscar(animal, alergia, desde))


def cadastrar():
    id_animal = ler_int("Id do animal")
    abertura = ler_data("Data de abertura", date.today())
    alergias = ler_texto("Alergias", obrigatorio=False)
    observacoes = ler_texto("Observações", obrigatorio=False)
    id_prontuario = dao.inserir(id_animal, abertura, alergias, observacoes)
    print(f"\n  Prontuário cadastrado com id {id_prontuario}.")


def atualizar():
    id_prontuario, atual = escolher_registro("prontuário", dao.buscar_por_id)
    if atual is None:
        return
    print("  Enter mantém o valor atual.")
    dao.atualizar(
        id_prontuario,
        ler_data("Data de abertura", atual["dataAbertura"]),
        ler_texto("Alergias", atual["alergias"], obrigatorio=False),
        ler_texto("Observações", atual["observacoes"], obrigatorio=False),
    )
    print("\n  Prontuário atualizado.")
    mostrar_tabela([dao.buscar_por_id(id_prontuario)])


def remover():
    remover_por_id("prontuário", dao.buscar_por_id, dao.remover)


def abrir():
    menu("PRONTUÁRIOS", [
        ("Listar todos", listar),
        ("Buscar por filtro", buscar),
        ("Cadastrar", cadastrar),
        ("Atualizar (por id)", atualizar),
        ("Remover (por id)", remover),
    ])
