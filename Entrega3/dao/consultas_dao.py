# consultas_dao.py - consultas com JOIN, uma para cada tipo de relacionamento
from conexao import consultar, like, montar_where


def ficha_clinica(nome_animal=None):
    """1:1 - Animal x Prontuario. O LEFT JOIN mostra também os animais que
    ainda não têm prontuário (as colunas do prontuário vêm vazias)."""
    where, params = montar_where([("a.nome LIKE %s", like(nome_animal))])
    return consultar("""
        SELECT a.idAnimal, a.nome AS animal, a.especie, a.raca,
               pr.idProntuario, pr.dataAbertura, pr.alergias, pr.observacoes
          FROM Animal a
          LEFT JOIN Prontuario pr ON pr.Animal_idAnimal = a.idAnimal
    """ + where + " ORDER BY a.nome", params)


def tutores_e_animais(nome_tutor=None):
    """1:N - Cliente x Animal (um tutor tem vários animais)."""
    where, params = montar_where([("p.nome LIKE %s", like(nome_tutor))])
    return consultar("""
        SELECT p.idPessoa, p.nome AS tutor, p.telefone,
               a.idAnimal, a.nome AS animal, a.especie, a.porte
          FROM Cliente c
         INNER JOIN Pessoa p ON p.idPessoa = c.Pessoa_idPessoa
         INNER JOIN Animal a ON a.Cliente_Pessoa_idPessoa = c.Pessoa_idPessoa
    """ + where + " ORDER BY p.nome, a.nome", params)


def animais_por_tutor():
    """1:N com GROUP BY - quantidade de animais de cada tutor."""
    return consultar("""
        SELECT p.nome AS tutor, COUNT(a.idAnimal) AS qtdAnimais
          FROM Cliente c
         INNER JOIN Pessoa p ON p.idPessoa = c.Pessoa_idPessoa
          LEFT JOIN Animal a ON a.Cliente_Pessoa_idPessoa = c.Pessoa_idPessoa
         GROUP BY p.idPessoa, p.nome
         ORDER BY qtdAnimais DESC, tutor
    """)


def servicos_por_atendimento(id_atendimento=None):
    """N:M - Atendimento x Servico, pela tabela intermediária ServicoPrestado."""
    where, params = montar_where([("at.idAtendimento = %s", id_atendimento)])
    return consultar("""
        SELECT at.idAtendimento, at.dataAtendimento, a.nome AS animal,
               s.nome AS servico, sp.quantidade, sp.precoCobrado,
               sp.quantidade * sp.precoCobrado AS subtotal
          FROM Atendimento at
         INNER JOIN Animal          a  ON a.idAnimal = at.Animal_idAnimal
         INNER JOIN ServicoPrestado sp ON sp.Atendimento_idAtendimento = at.idAtendimento
         INNER JOIN Servico         s  ON s.idServico = sp.Servico_idServico
    """ + where + " ORDER BY at.idAtendimento, s.nome", params)


def produtos_por_atendimento(id_atendimento=None):
    """N:M - Atendimento x Produto, pela tabela intermediária ProdutoConsumido."""
    where, params = montar_where([("at.idAtendimento = %s", id_atendimento)])
    return consultar("""
        SELECT at.idAtendimento, a.nome AS animal, pr.nome AS produto,
               pc.quantidade, pc.precoCobrado,
               pc.quantidade * pc.precoCobrado AS subtotal
          FROM ProdutoConsumido pc
         INNER JOIN Atendimento at ON at.idAtendimento = pc.Atendimento_idAtendimento
         INNER JOIN Produto     pr ON pr.idProduto = pc.Produto_idProduto
         INNER JOIN Animal      a  ON a.idAnimal = at.Animal_idAnimal
    """ + where + " ORDER BY at.idAtendimento, pr.nome", params)


def faturamento_por_servico():
    """N:M com GROUP BY - quanto cada serviço já faturou."""
    return consultar("""
        SELECT s.nome AS servico, s.categoria,
               SUM(sp.quantidade)                   AS vezesRealizado,
               SUM(sp.quantidade * sp.precoCobrado) AS faturamento
          FROM Servico s
         INNER JOIN ServicoPrestado sp ON sp.Servico_idServico = s.idServico
         GROUP BY s.idServico, s.nome, s.categoria
         ORDER BY faturamento DESC
    """)


def papeis_das_pessoas():
    """Herança - cada pessoa e se ela é cliente, funcionária ou as duas coisas."""
    return consultar("""
        SELECT p.idPessoa, p.nome,
               IF(c.Pessoa_idPessoa IS NULL, 'Nao', 'Sim') AS cliente,
               IF(f.Pessoa_idPessoa IS NULL, 'Nao', 'Sim') AS funcionario,
               f.cargo
          FROM Pessoa p
          LEFT JOIN Cliente     c ON c.Pessoa_idPessoa = p.idPessoa
          LEFT JOIN Funcionario f ON f.Pessoa_idPessoa = p.idPessoa
         ORDER BY p.idPessoa
    """)
