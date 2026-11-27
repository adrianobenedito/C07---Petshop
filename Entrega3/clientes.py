# clientes.py - CRUD de Cliente (herança: os dados comuns ficam em Pessoa)
from banco import consultar, executar_juntos, ler, menu, mostrar

# O JOIN pelo id compartilhado junta a Pessoa com o Cliente.
SELECT_CLIENTE = """
    SELECT p.idPessoa, p.nome, p.cpf, p.email, p.telefone, p.dataNascimento,
           c.dataCadastro, c.pontosFidelidade, c.preferenciaContato
      FROM Pessoa p
     INNER JOIN Cliente c ON c.Pessoa_idPessoa = p.idPessoa
"""


def listar():
    mostrar(consultar(SELECT_CLIENTE + " ORDER BY p.nome"))


def buscar():
    nome = ler("Nome contém") or ""
    mostrar(consultar(SELECT_CLIENTE + " WHERE p.nome LIKE %s ORDER BY p.nome",
                      (f"%{nome}%",)))


def cadastrar():
    """Dois INSERTs na mesma transação: primeiro a Pessoa, depois o Cliente com o
    mesmo id (LAST_INSERT_ID() devolve o id que a Pessoa acabou de ganhar)."""
    pessoa = (ler("Nome"), ler("CPF (000.000.000-00)"), ler("E-mail"), ler("Telefone"),
              ler("Data de nascimento (AAAA-MM-DD)"))
    contato = ler("Preferência de contato (Telefone/Email/WhatsApp)")
    executar_juntos([
        ("INSERT INTO Pessoa (nome, cpf, email, telefone, dataNascimento) "
         "VALUES (%s, %s, %s, %s, %s)", pessoa),
        ("INSERT INTO Cliente (Pessoa_idPessoa, dataCadastro, preferenciaContato) "
         "VALUES (LAST_INSERT_ID(), CURDATE(), %s)", (contato,)),
    ])
    print("\n  Cliente cadastrado.")


def atualizar():
    id_pessoa = ler("Id do cliente")
    linhas = consultar(SELECT_CLIENTE + " WHERE p.idPessoa = %s", (id_pessoa,))
    if not linhas:
        print("\n  Cliente não encontrado.")
        return
    atual = linhas[0]
    print("  Enter mantém o valor atual.")
    pessoa = (ler("Nome", atual["nome"]), ler("CPF", atual["cpf"]),
              ler("E-mail", atual["email"]), ler("Telefone", atual["telefone"]),
              ler("Data de nascimento", atual["dataNascimento"]), id_pessoa)
    cliente = (ler("Preferência de contato", atual["preferenciaContato"]),
               ler("Pontos de fidelidade", atual["pontosFidelidade"]), id_pessoa)
    executar_juntos([
        ("UPDATE Pessoa SET nome = %s, cpf = %s, email = %s, telefone = %s, "
         "dataNascimento = %s WHERE idPessoa = %s", pessoa),
        ("UPDATE Cliente SET preferenciaContato = %s, pontosFidelidade = %s "
         "WHERE Pessoa_idPessoa = %s", cliente),
    ])
    print("\n  Cliente atualizado.")


def remover():
    """Apaga o Cliente (e, pelo ON DELETE CASCADE, os animais dele). A Pessoa só é
    apagada se não for também funcionária."""
    id_pessoa = ler("Id do cliente")
    linhas = executar_juntos([
        ("DELETE FROM Cliente WHERE Pessoa_idPessoa = %s", (id_pessoa,)),
        ("DELETE FROM Pessoa WHERE idPessoa = %s "
         "AND idPessoa NOT IN (SELECT Pessoa_idPessoa FROM Funcionario)", (id_pessoa,)),
    ])
    print("\n  Cliente removido." if linhas else "\n  Cliente não encontrado.")


def abrir():
    menu("CLIENTES", [
        ("Listar todos", listar),
        ("Buscar por nome", buscar),
        ("Cadastrar", cadastrar),
        ("Atualizar (por id)", atualizar),
        ("Remover (por id)", remover),
    ])
