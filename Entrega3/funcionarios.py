# funcionarios.py - CRUD de Funcionario (herança: os dados comuns ficam em Pessoa)
from banco import consultar, executar_juntos, ler, menu, mostrar

SELECT_FUNCIONARIO = """
    SELECT p.idPessoa, p.nome, p.cpf, p.email, p.telefone, p.dataNascimento,
           f.cargo, f.salario, f.dataAdmissao, f.supervisor_idPessoa
      FROM Pessoa p
     INNER JOIN Funcionario f ON f.Pessoa_idPessoa = p.idPessoa
"""


def listar():
    mostrar(consultar(SELECT_FUNCIONARIO + " ORDER BY p.nome"))


def buscar():
    nome = ler("Nome contém") or ""
    mostrar(consultar(SELECT_FUNCIONARIO + " WHERE p.nome LIKE %s ORDER BY p.nome",
                      (f"%{nome}%",)))


def cadastrar():
    """Mesma ideia do cliente: Pessoa primeiro, depois Funcionario, na mesma transação."""
    pessoa = (ler("Nome"), ler("CPF (000.000.000-00)"), ler("E-mail"), ler("Telefone"),
              ler("Data de nascimento (AAAA-MM-DD)"))
    funcionario = (ler("Cargo (Veterinario/Tosador/Atendente/Gerente)"),
                   ler("Salário"),
                   ler("Data de admissão (AAAA-MM-DD)"),
                   ler("Id do supervisor (Enter = sem supervisor)"))
    executar_juntos([
        ("INSERT INTO Pessoa (nome, cpf, email, telefone, dataNascimento) "
         "VALUES (%s, %s, %s, %s, %s)", pessoa),
        ("INSERT INTO Funcionario (Pessoa_idPessoa, cargo, salario, dataAdmissao, "
         "supervisor_idPessoa) VALUES (LAST_INSERT_ID(), %s, %s, %s, %s)", funcionario),
    ])
    print("\n  Funcionário cadastrado.")


def atualizar():
    id_pessoa = ler("Id do funcionário")
    linhas = consultar(SELECT_FUNCIONARIO + " WHERE p.idPessoa = %s", (id_pessoa,))
    if not linhas:
        print("\n  Funcionário não encontrado.")
        return
    atual = linhas[0]
    print("  Enter mantém o valor atual.")
    pessoa = (ler("Nome", atual["nome"]), ler("CPF", atual["cpf"]),
              ler("E-mail", atual["email"]), ler("Telefone", atual["telefone"]),
              ler("Data de nascimento", atual["dataNascimento"]), id_pessoa)
    funcionario = (ler("Cargo", atual["cargo"]), ler("Salário", atual["salario"]),
                   ler("Data de admissão", atual["dataAdmissao"]),
                   ler("Id do supervisor", atual["supervisor_idPessoa"]), id_pessoa)
    executar_juntos([
        ("UPDATE Pessoa SET nome = %s, cpf = %s, email = %s, telefone = %s, "
         "dataNascimento = %s WHERE idPessoa = %s", pessoa),
        ("UPDATE Funcionario SET cargo = %s, salario = %s, dataAdmissao = %s, "
         "supervisor_idPessoa = %s WHERE Pessoa_idPessoa = %s", funcionario),
    ])
    print("\n  Funcionário atualizado.")


def remover():
    """Funcionário com atendimentos não pode ser removido: a FOREIGN KEY recusa (erro 1451).
    A Pessoa só é apagada se não for também cliente."""
    id_pessoa = ler("Id do funcionário")
    linhas = executar_juntos([
        ("DELETE FROM Funcionario WHERE Pessoa_idPessoa = %s", (id_pessoa,)),
        ("DELETE FROM Pessoa WHERE idPessoa = %s "
         "AND idPessoa NOT IN (SELECT Pessoa_idPessoa FROM Cliente)", (id_pessoa,)),
    ])
    print("\n  Funcionário removido." if linhas else "\n  Funcionário não encontrado.")


def abrir():
    menu("FUNCIONÁRIOS", [
        ("Listar todos", listar),
        ("Buscar por nome", buscar),
        ("Cadastrar", cadastrar),
        ("Atualizar (por id)", atualizar),
        ("Remover (por id)", remover),
    ])
