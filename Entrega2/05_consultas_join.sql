USE petshop;

SELECT p.idPessoa, p.nome, p.cpf, p.email,
       c.dataCadastro, c.pontosFidelidade, c.preferenciaContato
  FROM Pessoa p
  INNER JOIN Cliente c ON c.Pessoa_idPessoa = p.idPessoa
 ORDER BY p.nome;

SELECT p.idPessoa, p.nome, p.email, f.cargo, f.salario, f.dataAdmissao
  FROM Pessoa p
  INNER JOIN Funcionario f ON f.Pessoa_idPessoa = p.idPessoa
 ORDER BY f.cargo, p.nome;

SELECT a.nome AS animal, a.especie, a.raca,
       pr.dataAbertura, pr.alergias, pr.observacoes
  FROM Animal a
  INNER JOIN Prontuario pr ON pr.Animal_idAnimal = a.idAnimal
 ORDER BY a.nome;

SELECT a.idAnimal, a.nome
  FROM Animal a
  LEFT JOIN Prontuario pr ON pr.Animal_idAnimal = a.idAnimal
 WHERE pr.idProntuario IS NULL;

SELECT p.nome AS tutor, a.nome AS animal, a.especie, a.porte
  FROM Cliente c
  INNER JOIN Pessoa p ON p.idPessoa = c.Pessoa_idPessoa
  INNER JOIN Animal a ON a.Cliente_Pessoa_idPessoa = c.Pessoa_idPessoa
 ORDER BY p.nome, a.nome;

SELECT p.nome AS tutor,
       COUNT(a.idAnimal) AS qtdAnimais
  FROM Cliente c
  INNER JOIN Pessoa p ON p.idPessoa = c.Pessoa_idPessoa
  LEFT JOIN Animal a  ON a.Cliente_Pessoa_idPessoa = c.Pessoa_idPessoa
 GROUP BY p.idPessoa, p.nome
 ORDER BY qtdAnimais DESC, tutor;

SELECT at.idAtendimento, at.dataAtendimento, a.nome AS animal,
       s.nome AS servico, sp.quantidade, sp.precoCobrado,
       sp.quantidade * sp.precoCobrado AS subtotal
  FROM Atendimento at
  INNER JOIN Animal          a  ON a.idAnimal = at.Animal_idAnimal
  INNER JOIN ServicoPrestado sp ON sp.Atendimento_idAtendimento = at.idAtendimento
  INNER JOIN Servico         s  ON s.idServico = sp.Servico_idServico
 ORDER BY at.idAtendimento, s.nome;

SELECT s.nome AS servico, s.categoria,
       SUM(sp.quantidade)                   AS vezesRealizado,
       SUM(sp.quantidade * sp.precoCobrado) AS faturamento
  FROM Servico s
  INNER JOIN ServicoPrestado sp ON sp.Servico_idServico = s.idServico
 GROUP BY s.idServico, s.nome, s.categoria
 ORDER BY faturamento DESC;

SELECT at.idAtendimento, a.nome AS animal, pr.nome AS produto,
       pc.quantidade, pc.precoCobrado
  FROM ProdutoConsumido pc
  INNER JOIN Atendimento at ON at.idAtendimento = pc.Atendimento_idAtendimento
  INNER JOIN Produto     pr ON pr.idProduto = pc.Produto_idProduto
  INNER JOIN Animal      a  ON a.idAnimal = at.Animal_idAnimal
 ORDER BY at.idAtendimento;

SELECT p.nome AS tutor,
       a.nome AS animal,
       pr.alergias,
       SUM(sp.quantidade * sp.precoCobrado) AS gastoEmServicos
  FROM Cliente c
  INNER JOIN Pessoa          p  ON p.idPessoa = c.Pessoa_idPessoa
  INNER JOIN Animal          a  ON a.Cliente_Pessoa_idPessoa = c.Pessoa_idPessoa
  LEFT JOIN Prontuario       pr ON pr.Animal_idAnimal = a.idAnimal
  INNER JOIN Atendimento     at ON at.Animal_idAnimal = a.idAnimal
  INNER JOIN ServicoPrestado sp ON sp.Atendimento_idAtendimento = at.idAtendimento
 WHERE at.status = 'Concluido'
 GROUP BY p.nome, a.idAnimal, a.nome, pr.alergias
 ORDER BY gastoEmServicos DESC;
