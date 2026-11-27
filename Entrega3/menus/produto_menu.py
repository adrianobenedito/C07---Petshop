# produto_menu.py - telas do CRUD de Produto
from dao import produto_dao as dao
from tela import (escolher_registro, ler_data, ler_decimal, ler_int, ler_opcao, ler_texto,
                  menu, mostrar_tabela, remover_por_id)


def listar():
    mostrar_tabela(dao.listar())


def buscar():
    print("  Preencha só os filtros que quiser (Enter pula):")
    nome = ler_texto("Nome contém", obrigatorio=False)
    categoria = ler_opcao("Categoria", dao.CATEGORIAS, obrigatorio=False)
    estoque = ler_int("Estoque até (estoque baixo)", obrigatorio=False)
    validade = ler_data("Vence até", obrigatorio=False)
    mostrar_tabela(dao.buscar(nome, categoria, estoque, validade))


def cadastrar():
    nome = ler_texto("Nome")
    categoria = ler_opcao("Categoria", dao.CATEGORIAS)
    preco = ler_decimal("Preço")
    estoque = ler_int("Estoque")
    validade = ler_data("Validade", obrigatorio=False)
    id_produto = dao.inserir(nome, categoria, preco, estoque, validade)
    print(f"\n  Produto cadastrado com id {id_produto}.")


def atualizar():
    id_produto, atual = escolher_registro("produto", dao.buscar_por_id)
    if atual is None:
        return
    print("  Enter mantém o valor atual.")
    dao.atualizar(
        id_produto,
        ler_texto("Nome", atual["nome"]),
        ler_opcao("Categoria", dao.CATEGORIAS, atual["categoria"]),
        ler_decimal("Preço", atual["preco"]),
        ler_int("Estoque", atual["estoque"]),
        ler_data("Validade", atual["validade"], obrigatorio=False),
    )
    print("\n  Produto atualizado.")
    mostrar_tabela([dao.buscar_por_id(id_produto)])


def reajustar():
    """Atualização em várias linhas, com ou sem filtro."""
    percentual = ler_decimal("Percentual de reajuste (ex.: 5 para 5%)")
    categoria = ler_opcao("Só da categoria (Enter = todos)", dao.CATEGORIAS,
                          obrigatorio=False)
    linhas = dao.reajustar_precos(percentual, categoria)
    print(f"\n  {linhas} preço(s) reajustado(s).")


def remover():
    remover_por_id("produto", dao.buscar_por_id, dao.remover,
                   aviso="o produto também sai dos atendimentos em que foi consumido.")


def abrir():
    menu("PRODUTOS", [
        ("Listar todos", listar),
        ("Buscar por filtro", buscar),
        ("Cadastrar", cadastrar),
        ("Atualizar (por id)", atualizar),
        ("Reajustar preços (todos ou por categoria)", reajustar),
        ("Remover (por id)", remover),
    ])
