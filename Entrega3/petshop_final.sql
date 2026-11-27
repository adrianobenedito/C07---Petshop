-- petshop_final.sql - script SQL final e consolidado do projeto Petshop "Patas & Cia"
-- Junta os scripts da 2a entrega na ordem de execucao: banco e tabelas (01),
-- function, trigger, procedure e view (02), carga dos dados (03) e usuarios/role (06).
-- Os comandos DML de demonstracao (04) e as consultas (05) ficam fora: na 3a entrega
-- essas operacoes sao feitas pela aplicacao Python.
-- Executar como root no MySQL 8.0+ antes de rodar o main.py.

-- =============================================================
-- 01_criacao_banco.sql
-- =============================================================

DROP DATABASE IF EXISTS petshop;
CREATE DATABASE IF NOT EXISTS petshop;
USE petshop;

CREATE TABLE IF NOT EXISTS Pessoa (
    idPessoa        INT NOT NULL AUTO_INCREMENT,
    nome            VARCHAR(100) NOT NULL,
    cpf             CHAR(14)     NOT NULL,
    email           VARCHAR(100) NOT NULL,
    telefone        VARCHAR(20)  NOT NULL,
    dataNascimento  DATE         NOT NULL,
    PRIMARY KEY (idPessoa),
    UNIQUE (cpf),
    UNIQUE (email)
);

CREATE TABLE IF NOT EXISTS Cliente (
    Pessoa_idPessoa     INT NOT NULL,
    dataCadastro        DATE NOT NULL,
    pontosFidelidade    INT  NOT NULL DEFAULT 0,
    preferenciaContato  ENUM('Telefone', 'Email', 'WhatsApp') NOT NULL DEFAULT 'WhatsApp',
    PRIMARY KEY (Pessoa_idPessoa),
    FOREIGN KEY (Pessoa_idPessoa)
        REFERENCES Pessoa (idPessoa)
        ON DELETE CASCADE,
    CHECK (pontosFidelidade >= 0)
);

CREATE TABLE IF NOT EXISTS Funcionario (
    Pessoa_idPessoa      INT NOT NULL,
    cargo                ENUM('Veterinario', 'Tosador', 'Atendente', 'Gerente') NOT NULL,
    salario              DECIMAL(10,2) NOT NULL,
    dataAdmissao         DATE NOT NULL,
    supervisor_idPessoa  INT NULL,
    PRIMARY KEY (Pessoa_idPessoa),
    FOREIGN KEY (Pessoa_idPessoa)
        REFERENCES Pessoa (idPessoa)
        ON DELETE CASCADE,
    FOREIGN KEY (supervisor_idPessoa)
        REFERENCES Funcionario (Pessoa_idPessoa),
    CHECK (salario > 0)
);

CREATE TABLE IF NOT EXISTS Animal (
    idAnimal                 INT NOT NULL AUTO_INCREMENT,
    nome                     VARCHAR(60) NOT NULL,
    especie                  ENUM('Cao', 'Gato', 'Ave', 'Roedor', 'Reptil') NOT NULL,
    raca                     VARCHAR(60) NULL,
    dataNascimento           DATE NULL,
    sexo                     ENUM('Macho', 'Femea') NOT NULL,
    porte                    ENUM('Pequeno', 'Medio', 'Grande') NOT NULL,
    pesoKg                   DECIMAL(5,2) NULL,
    castrado                 BOOLEAN NOT NULL DEFAULT FALSE,
    Cliente_Pessoa_idPessoa  INT NOT NULL,
    PRIMARY KEY (idAnimal),
    FOREIGN KEY (Cliente_Pessoa_idPessoa)
        REFERENCES Cliente (Pessoa_idPessoa)
        ON DELETE CASCADE,
    CHECK (pesoKg > 0)
);

CREATE TABLE IF NOT EXISTS Prontuario (
    idProntuario     INT NOT NULL AUTO_INCREMENT,
    dataAbertura     DATE NOT NULL,
    alergias         TEXT NULL,
    observacoes      TEXT NULL,
    Animal_idAnimal  INT NOT NULL,
    PRIMARY KEY (idProntuario),
    UNIQUE (Animal_idAnimal),
    FOREIGN KEY (Animal_idAnimal)
        REFERENCES Animal (idAnimal)
        ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS Servico (
    idServico        INT NOT NULL AUTO_INCREMENT,
    nome             VARCHAR(80) NOT NULL,
    descricao        TEXT NULL,
    preco            DECIMAL(10,2) NOT NULL,
    duracaoEstimada  TIME NOT NULL,
    categoria        ENUM('Banho', 'Tosa', 'Consulta', 'Vacina', 'Exame', 'Hospedagem') NOT NULL,
    PRIMARY KEY (idServico),
    UNIQUE (nome),
    CHECK (preco > 0)
);

CREATE TABLE IF NOT EXISTS Atendimento (
    idAtendimento                INT NOT NULL AUTO_INCREMENT,
    dataAtendimento              DATE NOT NULL,
    horaAtendimento              TIME NOT NULL,
    status                       ENUM('Agendado', 'Em Andamento', 'Concluido', 'Cancelado')
                                 NOT NULL DEFAULT 'Agendado',
    valorTotal                   DECIMAL(10,2) NOT NULL DEFAULT 0.00,
    Animal_idAnimal              INT NOT NULL,
    Funcionario_Pessoa_idPessoa  INT NULL,
    PRIMARY KEY (idAtendimento),
    FOREIGN KEY (Animal_idAnimal)
        REFERENCES Animal (idAnimal)
        ON DELETE CASCADE,
    FOREIGN KEY (Funcionario_Pessoa_idPessoa)
        REFERENCES Funcionario (Pessoa_idPessoa),
    CHECK (valorTotal >= 0)
);

CREATE TABLE IF NOT EXISTS ServicoPrestado (
    Atendimento_idAtendimento  INT NOT NULL,
    Servico_idServico          INT NOT NULL,
    quantidade                 INT NOT NULL DEFAULT 1,
    precoCobrado               DECIMAL(10,2) NOT NULL,
    observacao                 VARCHAR(200) NULL,
    PRIMARY KEY (Atendimento_idAtendimento, Servico_idServico),
    FOREIGN KEY (Atendimento_idAtendimento)
        REFERENCES Atendimento (idAtendimento)
        ON DELETE CASCADE,
    FOREIGN KEY (Servico_idServico)
        REFERENCES Servico (idServico)
        ON DELETE CASCADE,
    CHECK (quantidade > 0),
    CHECK (precoCobrado >= 0)
);

CREATE TABLE IF NOT EXISTS Produto (
    idProduto   INT NOT NULL AUTO_INCREMENT,
    nome        VARCHAR(100) NOT NULL,
    categoria   ENUM('Racao', 'Brinquedo', 'Higiene', 'Medicamento', 'Acessorio') NOT NULL,
    preco       DECIMAL(10,2) NOT NULL,
    estoque     INT NOT NULL DEFAULT 0,
    validade    DATE NULL,
    PRIMARY KEY (idProduto),
    CHECK (preco > 0),
    CHECK (estoque >= 0)
);

CREATE TABLE IF NOT EXISTS ProdutoConsumido (
    Atendimento_idAtendimento  INT NOT NULL,
    Produto_idProduto          INT NOT NULL,
    quantidade                 INT NOT NULL DEFAULT 1,
    precoCobrado               DECIMAL(10,2) NOT NULL,
    PRIMARY KEY (Atendimento_idAtendimento, Produto_idProduto),
    FOREIGN KEY (Atendimento_idAtendimento)
        REFERENCES Atendimento (idAtendimento)
        ON DELETE CASCADE,
    FOREIGN KEY (Produto_idProduto)
        REFERENCES Produto (idProduto)
        ON DELETE CASCADE,
    CHECK (quantidade > 0),
    CHECK (precoCobrado >= 0)
);

CREATE INDEX idx_pessoa_nome      ON Pessoa (nome);
CREATE INDEX idx_animal_nome      ON Animal (nome);
CREATE INDEX idx_atendimento_data ON Atendimento (dataAtendimento);

SHOW TABLES;


-- =============================================================
-- 02_objetos_programaveis.sql
-- =============================================================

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


-- =============================================================
-- 03_insercao_dados.sql
-- =============================================================

USE petshop;

INSERT INTO Pessoa (idPessoa, nome, cpf, email, telefone, dataNascimento) VALUES
    (1,  'Mariana Souza',    '123.456.789-01', 'mariana.souza@email.com',   '(35) 99811-2233', '1990-03-14'),
    (2,  'Carlos Pereira',   '234.567.890-12', 'carlos.pereira@email.com',  '(35) 99722-3344', '1985-07-22'),
    (3,  'Juliana Alves',    '345.678.901-23', 'juliana.alves@email.com',   '(35) 99633-4455', '1998-11-02'),
    (4,  'Rafael Lima',      '456.789.012-34', 'rafael.lima@email.com',     '(35) 99544-5566', '2001-01-30'),
    (5,  'Fernanda Costa',   '567.890.123-45', 'fernanda.costa@email.com',  '(35) 99455-6677', '1979-05-18'),
    (6,  'Roberto Mendes',   '678.901.234-56', 'roberto.mendes@patas.com',  '(35) 3471-1001',  '1975-09-09'),
    (7,  'Patricia Rocha',   '789.012.345-67', 'patricia.rocha@patas.com',  '(35) 3471-1002',  '1983-04-25'),
    (8,  'Lucas Martins',    '890.123.456-78', 'lucas.martins@patas.com',   '(35) 3471-1003',  '1994-12-12'),
    (9,  'Thiago Ribeiro',   '901.234.567-89', 'thiago.ribeiro@patas.com',  '(35) 3471-1004',  '1996-06-06'),
    (10, 'Camila Duarte',    '012.345.678-90', 'camila.duarte@patas.com',   '(35) 3471-1005',  '2000-08-19');

INSERT INTO Cliente (Pessoa_idPessoa, dataCadastro, pontosFidelidade, preferenciaContato) VALUES
    (1,  '2024-02-10', 12, 'WhatsApp'),
    (2,  '2024-06-03',  5, 'Telefone'),
    (3,  '2025-01-15',  0, 'Email'),
    (4,  '2025-08-20',  3, 'WhatsApp'),
    (5,  '2026-03-01',  0, 'WhatsApp'),
    (10, '2025-02-01',  0, 'WhatsApp');

INSERT INTO Funcionario (Pessoa_idPessoa, cargo, salario, dataAdmissao, supervisor_idPessoa) VALUES
    (6,  'Gerente',     9500.00, '2018-01-08', NULL),
    (7,  'Veterinario', 7800.00, '2019-03-11', 6),
    (8,  'Veterinario', 6500.00, '2023-07-03', 7),
    (9,  'Tosador',     2900.00, '2021-05-17', 6),
    (10, 'Atendente',   2300.00, '2024-09-02', 6);

INSERT INTO Animal (idAnimal, nome, especie, raca, dataNascimento, sexo, porte, pesoKg, castrado, Cliente_Pessoa_idPessoa) VALUES
    (1, 'Thor',    'Cao',    'Golden Retriever', '2020-05-10', 'Macho', 'Grande',  32.50, TRUE,  1),
    (2, 'Mia',     'Gato',   'Siames',           '2022-02-01', 'Femea', 'Pequeno',  4.20, TRUE,  1),
    (3, 'Bob',     'Cao',    'Shih Tzu',         '2019-09-15', 'Macho', 'Pequeno',  6.80, FALSE, 2),
    (4, 'Luna',    'Gato',   NULL,               NULL,         'Femea', 'Pequeno',  3.90, TRUE,  3),
    (5, 'Pipoca',  'Roedor', 'Hamster Sirio',    '2025-11-20', 'Femea', 'Pequeno',  0.15, FALSE, 4),
    (6, 'Kiwi',    'Ave',    'Calopsita',        '2023-04-08', 'Macho', 'Pequeno',  0.09, FALSE, 5);

INSERT INTO Prontuario (dataAbertura, alergias, observacoes, Animal_idAnimal) VALUES
    ('2024-02-10', 'Frango',   'Displasia leve no quadril. Controlar peso.',        1),
    ('2024-02-10', NULL,       'Castrada em 2023. Vacinas em dia.',                 2),
    ('2024-06-03', 'Dipirona', 'Dermatite atopica - usar shampoo hipoalergenico.',  3),
    ('2025-01-15', NULL,       'Resgatada da rua, idade estimada de 3 anos.',       4),
    ('2025-08-20', NULL,       'Trocar maravalha semanalmente.',                    5);

INSERT INTO Servico (idServico, nome, descricao, preco, duracaoEstimada, categoria) VALUES
    (1, 'Banho Porte Pequeno', 'Banho com secagem para caes e gatos ate 10 kg', 50.00,  '00:45:00', 'Banho'),
    (2, 'Banho Porte Grande',  'Banho com secagem para caes acima de 25 kg',    80.00,  '01:15:00', 'Banho'),
    (3, 'Tosa Higienica',      'Tosa de patas, barriga e regiao intima',        60.00,  '00:40:00', 'Tosa'),
    (4, 'Consulta Clinica',    'Consulta veterinaria geral',                     150.00, '00:30:00', 'Consulta'),
    (5, 'Vacina V10',          'Aplicacao da vacina polivalente V10',            120.00, '00:15:00', 'Vacina'),
    (6, 'Hospedagem Diaria',   'Diaria de hotelzinho com alimentacao',           90.00,  '24:00:00', 'Hospedagem');

INSERT INTO Produto (idProduto, nome, categoria, preco, estoque, validade) VALUES
    (1, 'Racao Premium Caes Adultos 15kg', 'Racao',       289.90, 20, '2027-05-30'),
    (2, 'Shampoo Hipoalergenico 500ml',    'Higiene',      35.00, 30, '2027-01-15'),
    (3, 'Dose Vacina V10',                 'Medicamento',  65.00, 12, '2026-12-10'),
    (4, 'Antipulgas Pipeta 10-25kg',       'Medicamento',  89.90,  9, '2027-03-31'),
    (5, 'Bolinha de Borracha',             'Brinquedo',    19.90, 40, NULL),
    (6, 'Coleira Ajustavel M',             'Acessorio',    45.00,  6, NULL),
    (7, 'Arranhador para Gatos',           'Brinquedo',    79.90, 15, NULL);

INSERT INTO Atendimento (idAtendimento, dataAtendimento, horaAtendimento, status, valorTotal, Animal_idAnimal, Funcionario_Pessoa_idPessoa) VALUES
    (1, '2026-10-01', '09:00:00', 'Concluido',    464.90, 1, 9),
    (2, '2026-10-05', '14:00:00', 'Concluido',    335.00, 2, 7),
    (3, '2026-10-10', '10:30:00', 'Concluido',    169.90, 3, 9),
    (4, '2026-10-15', '16:00:00', 'Cancelado',    150.00, 4, 8),
    (5, '2026-10-24', '11:00:00', 'Em Andamento', 189.80, 5, 8),
    (6, '2026-11-03', '08:30:00', 'Agendado',     420.00, 6, 7);

INSERT INTO ServicoPrestado (Atendimento_idAtendimento, Servico_idServico, quantidade, precoCobrado, observacao) VALUES
    (1, 2, 1,  80.00, NULL),
    (1, 3, 1,  60.00, 'Tosa com maquina 10'),
    (2, 4, 1, 150.00, NULL),
    (2, 5, 1, 120.00, 'Reforco anual'),
    (3, 1, 1,  45.00, 'Desconto de cliente fiel'),
    (4, 4, 1, 150.00, 'Cliente cancelou'),
    (5, 4, 1, 150.00, NULL),
    (6, 4, 1, 150.00, NULL),
    (6, 6, 3,  90.00, 'Tutora viaja por 3 dias');

INSERT INTO ProdutoConsumido (Atendimento_idAtendimento, Produto_idProduto, quantidade, precoCobrado) VALUES
    (1, 2, 1,  35.00),
    (1, 1, 1, 289.90),
    (2, 3, 1,  65.00),
    (3, 4, 1,  89.90),
    (3, 2, 1,  35.00),
    (5, 5, 2,  19.90);

SELECT COUNT(*) FROM Pessoa;
SELECT COUNT(*) FROM Cliente;
SELECT COUNT(*) FROM Funcionario;
SELECT COUNT(*) FROM Animal;
SELECT COUNT(*) FROM Prontuario;
SELECT COUNT(*) FROM Servico;
SELECT COUNT(*) FROM Produto;
SELECT COUNT(*) FROM Atendimento;
SELECT COUNT(*) FROM ServicoPrestado;
SELECT COUNT(*) FROM ProdutoConsumido;


-- =============================================================
-- 06_usuarios_roles.sql
-- =============================================================

USE petshop;

DROP USER IF EXISTS 'ana_recepcao'@'localhost', 'bruno_recepcao'@'localhost';
DROP ROLE IF EXISTS 'role_atendimento';

CREATE ROLE 'role_atendimento';

GRANT SELECT                 ON petshop.vw_agenda_atendimentos TO 'role_atendimento';
GRANT SELECT, INSERT, UPDATE ON petshop.Pessoa                 TO 'role_atendimento';
GRANT SELECT, INSERT, UPDATE ON petshop.Cliente                TO 'role_atendimento';
GRANT SELECT, INSERT, UPDATE ON petshop.Animal                 TO 'role_atendimento';
GRANT SELECT                 ON petshop.Servico                TO 'role_atendimento';
GRANT SELECT                 ON petshop.Produto                TO 'role_atendimento';

CREATE USER 'ana_recepcao'@'localhost'   IDENTIFIED BY 'Recepcao@2026';
CREATE USER 'bruno_recepcao'@'localhost' IDENTIFIED BY 'Recepcao@2026';

GRANT 'role_atendimento' TO 'ana_recepcao'@'localhost', 'bruno_recepcao'@'localhost';

SET DEFAULT ROLE 'role_atendimento' TO 'ana_recepcao'@'localhost', 'bruno_recepcao'@'localhost';

FLUSH PRIVILEGES;

SELECT user, host FROM mysql.user;
SHOW GRANTS FOR 'role_atendimento';
SHOW GRANTS FOR 'ana_recepcao'@'localhost';
SHOW GRANTS FOR 'bruno_recepcao'@'localhost';


