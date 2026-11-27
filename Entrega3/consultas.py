# consultas.py - as 3 consultas com JOIN, uma de cada tipo de relacionamento
from banco import consultar, menu, mostrar


def ficha_clinica():
    """1:1 - Animal x Prontuario. O LEFT JOIN mostra também quem ainda não tem prontuário."""
    mostrar(consultar("""
        SELECT a.idAnimal, a.nome AS animal, a.especie,
               pr.idProntuario, pr.alergias, pr.observacoes
          FROM Animal a
          LEFT JOIN Prontuario pr ON pr.Animal_idAnimal = a.idAnimal
         ORDER BY a.nome
    """))


def tutores_e_animais():
    """1:N - Cliente x Animal: um tutor tem vários animais."""
    mostrar(consultar("""
        SELECT p.nome AS tutor, p.telefone, a.nome AS animal, a.especie
          FROM Cliente c
         INNER JOIN Pessoa p ON p.idPessoa = c.Pessoa_idPessoa
         INNER JOIN Animal a ON a.Cliente_Pessoa_idPessoa = c.Pessoa_idPessoa
         ORDER BY p.nome, a.nome
    """))


def servicos_por_atendimento():
    """N:M - Atendimento x Servico, pela tabela intermediária ServicoPrestado."""
    mostrar(consultar("""
        SELECT at.idAtendimento, at.dataAtendimento, a.nome AS animal,
               s.nome AS servico, sp.quantidade, sp.precoCobrado
          FROM Atendimento at
         INNER JOIN Animal          a  ON a.idAnimal = at.Animal_idAnimal
         INNER JOIN ServicoPrestado sp ON sp.Atendimento_idAtendimento = at.idAtendimento
         INNER JOIN Servico         s  ON s.idServico = sp.Servico_idServico
         ORDER BY at.idAtendimento, s.nome
    """))


def abrir():
    menu("CONSULTAS COM JOIN", [
        ("[1:1] Ficha clínica: animal + prontuário", ficha_clinica),
        ("[1:N] Tutores e os seus animais", tutores_e_animais),
        ("[N:M] Serviços de cada atendimento", servicos_por_atendimento),
    ])
