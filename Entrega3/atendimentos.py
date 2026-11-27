# atendimentos.py - CRUD da tabela Atendimento
from banco import consultar, executar, ler, menu, mostrar


def listar():
    """Usa a view vw_agenda_atendimentos da 2ª entrega (já traz animal, tutor e responsável)."""
    mostrar(consultar("SELECT * FROM vw_agenda_atendimentos "
                      "ORDER BY dataAtendimento, horaAtendimento"))


def buscar():
    nome = ler("Nome do animal contém") or ""
    mostrar(consultar("SELECT * FROM vw_agenda_atendimentos WHERE animal LIKE %s "
                      "ORDER BY dataAtendimento, horaAtendimento", (f"%{nome}%",)))


def cadastrar():
    """O atendimento nasce com status 'Agendado' e valor 0 (DEFAULT da tabela)."""
    executar(
        "INSERT INTO Atendimento (dataAtendimento, horaAtendimento, Animal_idAnimal, "
        "Funcionario_Pessoa_idPessoa) VALUES (%s, %s, %s, %s)",
        (ler("Data (AAAA-MM-DD)"),
         ler("Hora (HH:MM)"),
         ler("Id do animal"),
         ler("Id do funcionário responsável")))
    print("\n  Atendimento agendado.")


def atualizar():
    id_atendimento = ler("Id do atendimento")
    linhas = consultar("SELECT * FROM Atendimento WHERE idAtendimento = %s", (id_atendimento,))
    if not linhas:
        print("\n  Atendimento não encontrado.")
        return
    atual = linhas[0]
    print("  Enter mantém o valor atual.")
    executar(
        "UPDATE Atendimento SET dataAtendimento = %s, horaAtendimento = %s, status = %s, "
        "Animal_idAnimal = %s, Funcionario_Pessoa_idPessoa = %s WHERE idAtendimento = %s",
        (ler("Data", atual["dataAtendimento"]),
         ler("Hora", atual["horaAtendimento"]),
         ler("Status (Agendado/Em Andamento/Concluido/Cancelado)", atual["status"]),
         ler("Id do animal", atual["Animal_idAnimal"]),
         ler("Id do funcionário", atual["Funcionario_Pessoa_idPessoa"]),
         id_atendimento))
    print("\n  Atendimento atualizado.")


def remover():
    """Os serviços e produtos do atendimento saem junto (ON DELETE CASCADE)."""
    id_atendimento = ler("Id do atendimento")
    if executar("DELETE FROM Atendimento WHERE idAtendimento = %s", (id_atendimento,)):
        print("\n  Atendimento removido.")
    else:
        print("\n  Atendimento não encontrado.")


def abrir():
    menu("ATENDIMENTOS", [
        ("Listar todos (agenda)", listar),
        ("Buscar por nome do animal", buscar),
        ("Agendar (cadastrar)", cadastrar),
        ("Atualizar (por id)", atualizar),
        ("Remover (por id)", remover),
    ])
