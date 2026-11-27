# produtos.py - CRUD da tabela Produto
from banco import consultar, executar, ler, menu, mostrar


def listar():
    mostrar(consultar("SELECT * FROM Produto ORDER BY nome"))


def buscar():
    nome = ler("Nome contém") or ""
    mostrar(consultar("SELECT * FROM Produto WHERE nome LIKE %s ORDER BY nome",
                      (f"%{nome}%",)))


def cadastrar():
    executar(
        "INSERT INTO Produto (nome, categoria, preco, estoque, validade) "
        "VALUES (%s, %s, %s, %s, %s)",
        (ler("Nome"),
         ler("Categoria (Racao/Brinquedo/Higiene/Medicamento/Acessorio)"),
         ler("Preço (ex.: 49.90)"),
         ler("Estoque"),
         ler("Validade (AAAA-MM-DD, Enter = sem validade)")))
    print("\n  Produto cadastrado.")


def atualizar():
    id_produto = ler("Id do produto")
    linhas = consultar("SELECT * FROM Produto WHERE idProduto = %s", (id_produto,))
    if not linhas:
        print("\n  Produto não encontrado.")
        return
    atual = linhas[0]
    print("  Enter mantém o valor atual.")
    executar(
        "UPDATE Produto SET nome = %s, categoria = %s, preco = %s, estoque = %s, "
        "validade = %s WHERE idProduto = %s",
        (ler("Nome", atual["nome"]),
         ler("Categoria", atual["categoria"]),
         ler("Preço", atual["preco"]),
         ler("Estoque", atual["estoque"]),
         ler("Validade", atual["validade"]),
         id_produto))
    print("\n  Produto atualizado.")


def remover():
    id_produto = ler("Id do produto")
    if executar("DELETE FROM Produto WHERE idProduto = %s", (id_produto,)):
        print("\n  Produto removido.")
    else:
        print("\n  Produto não encontrado.")


def abrir():
    menu("PRODUTOS", [
        ("Listar todos", listar),
        ("Buscar por nome", buscar),
        ("Cadastrar", cadastrar),
        ("Atualizar (por id)", atualizar),
        ("Remover (por id)", remover),
    ])
