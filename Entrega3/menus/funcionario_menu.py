# funcionario_menu.py - telas do CRUD de Funcionario
from dao import funcionario_dao as dao
from tela import (escolher_registro, ler_data, ler_decimal, ler_int, ler_opcao, ler_texto,
                  menu, mostrar_tabela, remover_por_id)


def listar():
    mostrar_tabela(dao.listar())


def buscar():
    print("  Preencha só os filtros que quiser (Enter pula):")
    nome = ler_texto("Nome contém", obrigatorio=False)
    cargo = ler_opcao("Cargo", dao.CARGOS, obrigatorio=False)
    salario = ler_decimal("Salário a partir de", obrigatorio=False)
    supervisor = ler_int("Id do supervisor", obrigatorio=False)
    mostrar_tabela(dao.buscar(nome, cargo, salario, supervisor))


def cadastrar():
    nome = ler_texto("Nome")
    cpf = ler_texto("CPF (000.000.000-00)")
    email = ler_texto("E-mail")
    telefone = ler_texto("Telefone")
    nascimento = ler_data("Data de nascimento")
    cargo = ler_opcao("Cargo", dao.CARGOS)
    salario = ler_decimal("Salário")
    admissao = ler_data("Data de admissão")
    supervisor = ler_int("Id do supervisor (Enter = sem supervisor)", obrigatorio=False)
    id_pessoa = dao.inserir(nome, cpf, email, telefone, nascimento,
                            cargo, salario, admissao, supervisor)
    print(f"\n  Funcionário cadastrado com id {id_pessoa}.")


def atualizar():
    id_pessoa, atual = escolher_registro("funcionário", dao.buscar_por_id)
    if atual is None:
        return
    print("  Enter mantém o valor atual.")
    dao.atualizar(
        id_pessoa,
        ler_texto("Nome", atual["nome"]),
        ler_texto("CPF", atual["cpf"]),
        ler_texto("E-mail", atual["email"]),
        ler_texto("Telefone", atual["telefone"]),
        ler_data("Data de nascimento", atual["dataNascimento"]),
        ler_opcao("Cargo", dao.CARGOS, atual["cargo"]),
        ler_decimal("Salário", atual["salario"]),
        ler_data("Data de admissão", atual["dataAdmissao"]),
        ler_int("Id do supervisor", atual["supervisor_idPessoa"], obrigatorio=False),
    )
    print("\n  Funcionário atualizado.")
    mostrar_tabela([dao.buscar_por_id(id_pessoa)])


def reajustar():
    """Atualização em várias linhas, com ou sem filtro."""
    percentual = ler_decimal("Percentual de reajuste (ex.: 5 para 5%)")
    cargo = ler_opcao("Só do cargo (Enter = todos)", dao.CARGOS, obrigatorio=False)
    linhas = dao.reajustar_salarios(percentual, cargo)
    print(f"\n  {linhas} salário(s) reajustado(s).")


def remover():
    remover_por_id("funcionário", dao.buscar_por_id, dao.remover)


def abrir():
    menu("FUNCIONÁRIOS", [
        ("Listar todos", listar),
        ("Buscar por filtro", buscar),
        ("Cadastrar", cadastrar),
        ("Atualizar (por id)", atualizar),
        ("Reajustar salários (todos ou por cargo)", reajustar),
        ("Remover (por id)", remover),
    ])
