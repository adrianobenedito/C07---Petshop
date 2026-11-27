# servico_menu.py - telas do CRUD de Servico
from dao import servico_dao as dao
from tela import (escolher_registro, formatar_duracao, ler_decimal, ler_hora, ler_opcao,
                  ler_texto, menu, mostrar_tabela, remover_por_id)


def listar():
    mostrar_tabela(dao.listar())


def buscar():
    print("  Preencha só os filtros que quiser (Enter pula):")
    nome = ler_texto("Nome contém", obrigatorio=False)
    categoria = ler_opcao("Categoria", dao.CATEGORIAS, obrigatorio=False)
    preco = ler_decimal("Preço até", obrigatorio=False)
    mostrar_tabela(dao.buscar(nome, categoria, preco))


def cadastrar():
    nome = ler_texto("Nome")
    descricao = ler_texto("Descrição", obrigatorio=False)
    preco = ler_decimal("Preço")
    duracao = ler_hora("Duração estimada")
    categoria = ler_opcao("Categoria", dao.CATEGORIAS)
    id_servico = dao.inserir(nome, descricao, preco, duracao, categoria)
    print(f"\n  Serviço cadastrado com id {id_servico}.")


def atualizar():
    id_servico, atual = escolher_registro("serviço", dao.buscar_por_id)
    if atual is None:
        return
    print("  Enter mantém o valor atual.")
    dao.atualizar(
        id_servico,
        ler_texto("Nome", atual["nome"]),
        ler_texto("Descrição", atual["descricao"], obrigatorio=False),
        ler_decimal("Preço", atual["preco"]),
        ler_hora("Duração estimada", formatar_duracao(atual["duracaoEstimada"])),
        ler_opcao("Categoria", dao.CATEGORIAS, atual["categoria"]),
    )
    print("\n  Serviço atualizado.")
    mostrar_tabela([dao.buscar_por_id(id_servico)])


def reajustar():
    """Atualização em várias linhas, com ou sem filtro."""
    percentual = ler_decimal("Percentual de reajuste (ex.: 8 para 8%)")
    categoria = ler_opcao("Só da categoria (Enter = catálogo todo)", dao.CATEGORIAS,
                          obrigatorio=False)
    linhas = dao.reajustar_precos(percentual, categoria)
    print(f"\n  {linhas} preço(s) reajustado(s).")


def remover():
    remover_por_id("serviço", dao.buscar_por_id, dao.remover,
                   aviso="o serviço também sai dos atendimentos em que foi prestado.")


def abrir():
    menu("SERVIÇOS", [
        ("Listar todos", listar),
        ("Buscar por filtro", buscar),
        ("Cadastrar", cadastrar),
        ("Atualizar (por id)", atualizar),
        ("Reajustar preços (todos ou por categoria)", reajustar),
        ("Remover (por id)", remover),
    ])
