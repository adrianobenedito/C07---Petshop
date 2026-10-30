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
