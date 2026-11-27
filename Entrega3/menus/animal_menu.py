# animal_menu.py - telas do CRUD de Animal
from dao import animal_dao as dao
from tela import (escolher_registro, ler_data, ler_decimal, ler_int, ler_opcao, ler_sim_nao,
                  ler_texto, menu, mostrar_tabela, remover_por_id)


def listar():
    mostrar_tabela(dao.listar())


def buscar():
    print("  Preencha só os filtros que quiser (Enter pula):")
    nome = ler_texto("Nome contém", obrigatorio=False)
    especie = ler_opcao("Espécie", dao.ESPECIES, obrigatorio=False)
    porte = ler_opcao("Porte", dao.PORTES, obrigatorio=False)
    tutor = ler_int("Id do tutor", obrigatorio=False)
    mostrar_tabela(dao.buscar(nome, especie, porte, tutor))


def cadastrar():
    nome = ler_texto("Nome")
    especie = ler_opcao("Espécie", dao.ESPECIES)
    raca = ler_texto("Raça", obrigatorio=False)
    nascimento = ler_data("Data de nascimento", obrigatorio=False)
    sexo = ler_opcao("Sexo", dao.SEXOS)
    porte = ler_opcao("Porte", dao.PORTES)
    peso = ler_decimal("Peso em kg", obrigatorio=False)
    castrado = ler_sim_nao("Castrado")
    tutor = ler_int("Id do tutor (cliente)")
    id_animal = dao.inserir(nome, especie, raca, nascimento, sexo, porte, peso, castrado, tutor)
    print(f"\n  Animal cadastrado com id {id_animal}.")


def atualizar():
    id_animal, atual = escolher_registro("animal", dao.buscar_por_id)
    if atual is None:
        return
    print("  Enter mantém o valor atual.")
    dao.atualizar(
        id_animal,
        ler_texto("Nome", atual["nome"]),
        ler_opcao("Espécie", dao.ESPECIES, atual["especie"]),
        ler_texto("Raça", atual["raca"], obrigatorio=False),
        ler_data("Data de nascimento", atual["dataNascimento"], obrigatorio=False),
        ler_opcao("Sexo", dao.SEXOS, atual["sexo"]),
        ler_opcao("Porte", dao.PORTES, atual["porte"]),
        ler_decimal("Peso em kg", atual["pesoKg"], obrigatorio=False),
        ler_sim_nao("Castrado", atual["castrado"]),
        ler_int("Id do tutor (cliente)", atual["idTutor"]),
    )
    print("\n  Animal atualizado.")
    mostrar_tabela([dao.buscar_por_id(id_animal)])


def remover():
    remover_por_id("animal", dao.buscar_por_id, dao.remover,
                   aviso="o prontuário e os atendimentos deste animal também serão apagados.")


def abrir():
    menu("ANIMAIS", [
        ("Listar todos", listar),
        ("Buscar por filtro", buscar),
        ("Cadastrar", cadastrar),
        ("Atualizar (por id)", atualizar),
        ("Remover (por id)", remover),
    ])
