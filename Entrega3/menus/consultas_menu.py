# consultas_menu.py - tela das consultas com JOIN
from dao import consultas_dao as dao
from tela import ler_int, ler_texto, menu, mostrar_tabela


def ficha_clinica():
    nome = ler_texto("Nome do animal contém (Enter = todos)", obrigatorio=False)
    mostrar_tabela(dao.ficha_clinica(nome))


def tutores_e_animais():
    nome = ler_texto("Nome do tutor contém (Enter = todos)", obrigatorio=False)
    mostrar_tabela(dao.tutores_e_animais(nome))


def animais_por_tutor():
    mostrar_tabela(dao.animais_por_tutor())


def servicos_por_atendimento():
    id_atendimento = ler_int("Id do atendimento (Enter = todos)", obrigatorio=False)
    mostrar_tabela(dao.servicos_por_atendimento(id_atendimento))


def produtos_por_atendimento():
    id_atendimento = ler_int("Id do atendimento (Enter = todos)", obrigatorio=False)
    mostrar_tabela(dao.produtos_por_atendimento(id_atendimento))


def faturamento_por_servico():
    mostrar_tabela(dao.faturamento_por_servico())


def papeis_das_pessoas():
    mostrar_tabela(dao.papeis_das_pessoas())


def abrir():
    menu("CONSULTAS COM JOIN", [
        ("[1:1] Ficha clínica: animal + prontuário", ficha_clinica),
        ("[1:N] Tutores e os seus animais", tutores_e_animais),
        ("[1:N] Quantidade de animais por tutor", animais_por_tutor),
        ("[N:M] Serviços de cada atendimento", servicos_por_atendimento),
        ("[N:M] Produtos de cada atendimento", produtos_por_atendimento),
        ("[N:M] Faturamento por serviço", faturamento_por_servico),
        ("[Herança] Papel de cada pessoa (cliente / funcionário)", papeis_das_pessoas),
    ])
