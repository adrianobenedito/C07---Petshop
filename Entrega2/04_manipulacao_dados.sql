USE petshop;

INSERT INTO Prontuario (dataAbertura, alergias, observacoes, Animal_idAnimal)
VALUES ('2026-10-26', NULL, 'Primeira consulta. Bico e penas saudaveis.', 6);

INSERT INTO Animal (nome, especie, raca, dataNascimento, sexo, porte, pesoKg, castrado, Cliente_Pessoa_idPessoa)
VALUES ('Nina', 'Cao', 'SRD', NULL, 'Femea', 'Medio', 14.00, FALSE, 2);

UPDATE Servico
   SET preco = preco * 1.08
 WHERE idServico IN (1, 2, 3, 4, 5, 6);

SELECT idServico, nome, preco FROM Servico;

UPDATE Pessoa
   SET telefone = '(35) 99900-1122'
 WHERE idPessoa = 3;

UPDATE Cliente
   SET preferenciaContato = 'Email'
 WHERE Pessoa_idPessoa = 3;

INSERT INTO ProdutoConsumido (Atendimento_idAtendimento, Produto_idProduto, quantidade, precoCobrado)
VALUES (5, 6, 1, 45.00);

CALL sp_concluir_atendimento(5);

SELECT idProduto, nome, estoque FROM Produto WHERE idProduto = 6;
SELECT idAtendimento, status, valorTotal FROM Atendimento WHERE idAtendimento = 5;
SELECT Pessoa_idPessoa, pontosFidelidade FROM Cliente WHERE Pessoa_idPessoa = 4;

DELETE FROM ServicoPrestado
 WHERE Atendimento_idAtendimento = 6
   AND Servico_idServico = 6;

UPDATE Atendimento
   SET valorTotal = fn_valor_atendimento(idAtendimento)
 WHERE idAtendimento = 6;

SELECT idAtendimento, valorTotal FROM Atendimento WHERE idAtendimento = 6;

DELETE FROM Atendimento
 WHERE idAtendimento = 4;

SELECT * FROM Atendimento;
