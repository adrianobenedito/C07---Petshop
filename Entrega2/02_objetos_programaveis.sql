USE petshop;

DELIMITER $$

DROP FUNCTION IF EXISTS fn_valor_atendimento$$
CREATE FUNCTION fn_valor_atendimento (pIdAtendimento INT)
RETURNS DECIMAL(10,2)
DETERMINISTIC
BEGIN
    DECLARE vServicos DECIMAL(10,2);
    DECLARE vProdutos DECIMAL(10,2);

    SET vServicos = (SELECT SUM(quantidade * precoCobrado)
                       FROM ServicoPrestado
                      WHERE Atendimento_idAtendimento = pIdAtendimento);

    SET vProdutos = (SELECT SUM(quantidade * precoCobrado)
                       FROM ProdutoConsumido
                      WHERE Atendimento_idAtendimento = pIdAtendimento);

    IF vServicos IS NULL THEN
        SET vServicos = 0;
    END IF;
    IF vProdutos IS NULL THEN
        SET vProdutos = 0;
    END IF;

    RETURN vServicos + vProdutos;
END$$

DROP TRIGGER IF EXISTS trg_produtoconsumido_ai$$
CREATE TRIGGER trg_produtoconsumido_ai
AFTER INSERT ON ProdutoConsumido
FOR EACH ROW
BEGIN
    UPDATE Produto
       SET estoque = estoque - NEW.quantidade
     WHERE idProduto = NEW.Produto_idProduto;
END$$

DROP PROCEDURE IF EXISTS sp_concluir_atendimento$$
CREATE PROCEDURE sp_concluir_atendimento (IN pIdAtendimento INT)
BEGIN
    DECLARE vCliente INT;

    SET vCliente = (SELECT an.Cliente_Pessoa_idPessoa
                      FROM Atendimento a
                      INNER JOIN Animal an ON an.idAnimal = a.Animal_idAnimal
                     WHERE a.idAtendimento = pIdAtendimento);

    UPDATE Atendimento
       SET status = 'Concluido',
           valorTotal = fn_valor_atendimento(pIdAtendimento)
     WHERE idAtendimento = pIdAtendimento;

    UPDATE Cliente
       SET pontosFidelidade = pontosFidelidade + 1
     WHERE Pessoa_idPessoa = vCliente;
END$$

DELIMITER ;

CREATE OR REPLACE VIEW vw_agenda_atendimentos AS (
SELECT a.idAtendimento,
       a.dataAtendimento,
       a.horaAtendimento,
       a.status,
       an.nome          AS animal,
       an.especie,
       tutor.nome       AS tutor,
       tutor.telefone   AS telefoneTutor,
       resp.nome        AS responsavel,
       a.valorTotal
  FROM Atendimento a
  INNER JOIN Animal an    ON an.idAnimal = a.Animal_idAnimal
  INNER JOIN Pessoa tutor ON tutor.idPessoa = an.Cliente_Pessoa_idPessoa
  LEFT JOIN Pessoa resp   ON resp.idPessoa = a.Funcionario_Pessoa_idPessoa
);

SHOW TRIGGERS;
SELECT * FROM vw_agenda_atendimentos;
