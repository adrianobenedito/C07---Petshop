# cliente_menu.py - telas do CRUD de Cliente
from dao import cliente_dao as dao
from tela import (escolher_registro, ler_data, ler_int, ler_opcao, ler_texto, menu,
                  mostrar_tabela, remover_por_id)


def listar():
    mostrar_tabela(dao.listar())


def buscar():
    print("  Preencha só os filtros que quiser (Enter pula):")
    nome = ler_texto("Nome contém", obrigatorio=False)
    cpf = ler_texto("CPF", obrigatorio=False)
    preferencia = ler_opcao("Preferência de contato", dao.PREFERENCIAS, obrigatorio=False)
    pontos = ler_int("Pontos de fidelidade a partir de", obrigatorio=False)
    mostrar_tabela(dao.buscar(nome, cpf, preferencia, pontos))


def cadastrar():
    nome = ler_texto("Nome")
    cpf = ler_texto("CPF (000.000.000-00)")
    email = ler_texto("E-mail")
    telefone = ler_texto("Telefone")
    nascimento = ler_data("Data de nascimento")
    preferencia = ler_opcao("Preferência de contato", dao.PREFERENCIAS)
    id_pessoa = dao.inserir(nome, cpf, email, telefone, nascimento, preferencia)
    print(f"\n  Cliente cadastrado com id {id_pessoa}.")


def atualizar():
    id_pessoa, atual = escolher_registro("cliente", dao.buscar_por_id)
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
        ler_opcao("Preferência de contato", dao.PREFERENCIAS, atual["preferenciaContato"]),
        ler_int("Pontos de fidelidade", atual["pontosFidelidade"]),
    )
    print("\n  Cliente atualizado.")
    mostrar_tabela([dao.buscar_por_id(id_pessoa)])


def remover():
    remover_por_id("cliente", dao.buscar_por_id, dao.remover,
                   aviso="os animais e atendimentos deste cliente também serão apagados.")


def abrir():
    menu("CLIENTES", [
        ("Listar todos", listar),
        ("Buscar por filtro", buscar),
        ("Cadastrar", cadastrar),
        ("Atualizar (por id)", atualizar),
        ("Remover (por id)", remover),
    ])
