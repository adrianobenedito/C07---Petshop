# servicos.py - CRUD da tabela Servico
from banco import consultar, executar, ler, menu, mostrar


def listar():
    mostrar(consultar("SELECT * FROM Servico ORDER BY nome"))


def buscar():
    nome = ler("Nome contém") or ""
    mostrar(consultar("SELECT * FROM Servico WHERE nome LIKE %s ORDER BY nome",
                      (f"%{nome}%",)))


def cadastrar():
    executar(
        "INSERT INTO Servico (nome, descricao, preco, duracaoEstimada, categoria) "
        "VALUES (%s, %s, %s, %s, %s)",
        (ler("Nome"),
         ler("Descrição"),
         ler("Preço (ex.: 49.90)"),
         ler("Duração estimada (HH:MM)"),
         ler("Categoria (Banho/Tosa/Consulta/Vacina/Exame/Hospedagem)")))
    print("\n  Serviço cadastrado.")


def atualizar():
    id_servico = ler("Id do serviço")
    linhas = consultar("SELECT * FROM Servico WHERE idServico = %s", (id_servico,))
    if not linhas:
        print("\n  Serviço não encontrado.")
        return
    atual = linhas[0]
    print("  Enter mantém o valor atual.")
    executar(
        "UPDATE Servico SET nome = %s, descricao = %s, preco = %s, duracaoEstimada = %s, "
        "categoria = %s WHERE idServico = %s",
        (ler("Nome", atual["nome"]),
         ler("Descrição", atual["descricao"]),
         ler("Preço", atual["preco"]),
         ler("Duração estimada", atual["duracaoEstimada"]),
         ler("Categoria", atual["categoria"]),
         id_servico))
    print("\n  Serviço atualizado.")


def reajustar():
    """UPDATE em várias linhas: sem filtro (catálogo todo) ou com filtro (uma categoria)."""
    percentual = ler("Percentual de reajuste (ex.: 8)")
    categoria = ler("Só da categoria (Enter = catálogo todo)")
    sql = "UPDATE Servico SET preco = ROUND(preco * (1 + %s / 100), 2)"
    if categoria is None:
        linhas = executar(sql, (percentual,))
    else:
        linhas = executar(sql + " WHERE categoria = %s", (percentual, categoria))
    print(f"\n  {linhas} preço(s) reajustado(s).")


def remover():
    id_servico = ler("Id do serviço")
    if executar("DELETE FROM Servico WHERE idServico = %s", (id_servico,)):
        print("\n  Serviço removido.")
    else:
        print("\n  Serviço não encontrado.")


def abrir():
    menu("SERVIÇOS", [
        ("Listar todos", listar),
        ("Buscar por nome", buscar),
        ("Cadastrar", cadastrar),
        ("Atualizar (por id)", atualizar),
        ("Reajustar preços (todos ou de uma categoria)", reajustar),
        ("Remover (por id)", remover),
    ])
