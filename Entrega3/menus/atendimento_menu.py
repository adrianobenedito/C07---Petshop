# atendimento_menu.py - telas do CRUD de Atendimento e dos itens N:M
from datetime import date

from dao import atendimento_dao as dao
from tela import (escolher_registro, formatar_duracao, ler_data, ler_hora, ler_int,
                  ler_opcao, ler_texto, menu, mostrar_tabela, remover_por_id)


def listar():
    mostrar_tabela(dao.listar())


def buscar():
    print("  Preencha só os filtros que quiser (Enter pula):")
    status = ler_opcao("Status", dao.STATUS, obrigatorio=False)
    data = ler_data("Data", obrigatorio=False)
    animal = ler_texto("Nome do animal contém", obrigatorio=False)
    responsavel = ler_texto("Nome do responsável contém", obrigatorio=False)
    mostrar_tabela(dao.buscar(status, data, animal, responsavel))


def cadastrar():
    data = ler_data("Data", date.today())
    hora = ler_hora("Hora")
    id_animal = ler_int("Id do animal")
    id_funcionario = ler_int("Id do funcionário responsável", obrigatorio=False)
    id_atendimento = dao.inserir(data, hora, id_animal, id_funcionario)
    print(f"\n  Atendimento {id_atendimento} agendado. "
          "Use 'Lançar serviço/produto' para incluir os itens.")


def atualizar():
    id_atendimento, atual = escolher_registro("atendimento", dao.buscar_por_id)
    if atual is None:
        return
    print("  Enter mantém o valor atual.")
    dao.atualizar(
        id_atendimento,
        ler_data("Data", atual["dataAtendimento"]),
        ler_hora("Hora", formatar_duracao(atual["horaAtendimento"])),
        ler_opcao("Status", dao.STATUS, atual["status"]),
        ler_int("Id do animal", atual["Animal_idAnimal"]),
        ler_int("Id do funcionário", atual["Funcionario_Pessoa_idPessoa"], obrigatorio=False),
    )
    print("\n  Atendimento atualizado.")
    mostrar_tabela([dao.buscar_por_id(id_atendimento)])


def cancelar_do_dia():
    """Atualização em várias linhas usando filtro (status + data)."""
    data = ler_data("Cancelar todos os agendamentos da data")
    linhas = dao.cancelar_agendados_do_dia(data)
    print(f"\n  {linhas} atendimento(s) cancelado(s).")


def ver_itens():
    id_atendimento, atual = escolher_registro("atendimento", dao.buscar_por_id)
    if atual is not None:
        mostrar_tabela(dao.listar_itens(id_atendimento))


def lancar_servico():
    id_atendimento = ler_int("Id do atendimento")
    id_servico = ler_int("Id do serviço")
    quantidade = ler_int("Quantidade", 1)
    observacao = ler_texto("Observação", obrigatorio=False)
    if dao.adicionar_servico(id_atendimento, id_servico, quantidade, observacao) == 0:
        print("\n  Serviço não encontrado.")
        return
    print("\n  Serviço lançado e valor total recalculado.")
    mostrar_tabela(dao.listar_itens(id_atendimento))


def lancar_produto():
    id_atendimento = ler_int("Id do atendimento")
    id_produto = ler_int("Id do produto")
    quantidade = ler_int("Quantidade", 1)
    if dao.adicionar_produto(id_atendimento, id_produto, quantidade) == 0:
        print("\n  Produto não encontrado.")
        return
    print("\n  Produto lançado: o trigger baixou o estoque e o valor total foi recalculado.")
    mostrar_tabela(dao.listar_itens(id_atendimento))


def retirar_item():
    id_atendimento = ler_int("Id do atendimento")
    tipo = ler_opcao("Tipo do item", ["Servico", "Produto"])
    id_item = ler_int(f"Id do {tipo.lower()}")
    if tipo == "Servico":
        removidos = dao.remover_servico(id_atendimento, id_item)
    else:
        removidos = dao.remover_produto(id_atendimento, id_item)
    if removidos == 0:
        print("\n  Esse item não está no atendimento.")
        return
    print("\n  Item retirado e valor total recalculado.")
    mostrar_tabela(dao.listar_itens(id_atendimento))


def concluir():
    id_atendimento, atual = escolher_registro("atendimento", dao.buscar_por_id)
    if atual is None:
        return
    dao.concluir(id_atendimento)
    print("\n  Atendimento concluído pela procedure sp_concluir_atendimento.")
    mostrar_tabela([dao.buscar_por_id(id_atendimento)])


def remover():
    remover_por_id("atendimento", dao.buscar_por_id, dao.remover,
                   aviso="os serviços e produtos lançados neste atendimento também serão apagados.")


def abrir():
    menu("ATENDIMENTOS", [
        ("Listar todos (agenda)", listar),
        ("Buscar por filtro", buscar),
        ("Agendar (cadastrar)", cadastrar),
        ("Atualizar (por id)", atualizar),
        ("Cancelar os agendamentos de uma data", cancelar_do_dia),
        ("Ver serviços e produtos de um atendimento", ver_itens),
        ("Lançar serviço", lancar_servico),
        ("Lançar produto", lancar_produto),
        ("Retirar serviço ou produto", retirar_item),
        ("Concluir atendimento (procedure)", concluir),
        ("Remover (por id)", remover),
    ])
