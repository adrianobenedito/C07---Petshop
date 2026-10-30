-- =====================================================================
--  PETSHOP "PATAS & CIA" - MODELO DE DADOS
--  C07 - Banco de Dados | Inatel
--  Primeira Entrega do Projeto Pratico
-- =====================================================================
--  Este script cria a estrutura completa do banco.
--  Ele existe para permitir a importacao do modelo no MySQL Workbench
--  (Reverse Engineer), gerando o diagrama EER usado na entrega.
--
--  RELACIONAMENTOS PRESENTES (exigencia da entrega):
--    1:1        Animal ......... Prontuario
--    1:N        Cliente ........ Animal
--    N:M        Atendimento .... Servico   (via ServicoPrestado)
--    N:M        Atendimento .... Produto   (via ProdutoConsumido)
--    HERANCA    Pessoa ......... Cliente / Funcionario
--    RECURSIVO  Funcionario .... Funcionario (supervisao)
-- =====================================================================

DROP DATABASE IF EXISTS petshop;
CREATE DATABASE IF NOT EXISTS petshop;
USE petshop;


-- =====================================================================
--  LAYER 1 - PESSOAS
--  Concentra o supertipo Pessoa e seus dois subtipos.
-- =====================================================================

-- ---------------------------------------------------------------------
--  Pessoa | SUPERTIPO da generalizacao.
--  Guarda o que Cliente e Funcionario tem em comum, evitando repetir
--  nome/cpf/email nas duas tabelas.
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS Pessoa (
    idPessoa        INT NOT NULL AUTO_INCREMENT,
    nome            VARCHAR(100) NOT NULL,
    cpf             CHAR(14)     NOT NULL,   -- CHAR: o CPF formatado tem tamanho FIXO
    email           VARCHAR(100) NOT NULL,
    telefone        VARCHAR(20)  NOT NULL,
    dataNascimento  DATE         NOT NULL,
    PRIMARY KEY (idPessoa),
    UNIQUE (cpf),                            -- CPF nao pode se repetir
    UNIQUE (email)                           -- e-mail nao pode se repetir
) ENGINE = InnoDB;


-- ---------------------------------------------------------------------
--  Cliente | SUBTIPO de Pessoa (heranca).
--  A PK e' tambem FK para Pessoa: um Cliente NAO existe sem a Pessoa.
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS Cliente (
    Pessoa_idPessoa     INT NOT NULL,
    dataCadastro        DATE NOT NULL,
    pontosFidelidade    INT  NOT NULL DEFAULT 0,
    preferenciaContato  ENUM('Telefone', 'Email', 'WhatsApp') NOT NULL DEFAULT 'WhatsApp',
    PRIMARY KEY (Pessoa_idPessoa),
    CONSTRAINT fk_Cliente_Pessoa
        FOREIGN KEY (Pessoa_idPessoa)
        REFERENCES Pessoa (idPessoa)
        ON UPDATE CASCADE
        ON DELETE CASCADE,                   -- apagou a Pessoa, apaga o Cliente
    CHECK (pontosFidelidade >= 0)
) ENGINE = InnoDB;


-- ---------------------------------------------------------------------
--  Funcionario | SUBTIPO de Pessoa (heranca)
--                + RELACIONAMENTO RECURSIVO (supervisao).
--  supervisor_idPessoa aponta para a PROPRIA tabela: um funcionario
--  supervisiona varios outros (1:N recursivo). Fica NULL no topo da
--  hierarquia (o gerente nao tem supervisor).
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS Funcionario (
    Pessoa_idPessoa      INT NOT NULL,
    cargo                ENUM('Veterinario', 'Tosador', 'Atendente', 'Gerente') NOT NULL,
    salario              DECIMAL(10,2) NOT NULL,
    dataAdmissao         DATE NOT NULL,
    supervisor_idPessoa  INT NULL,           -- NULL = nao tem supervisor
    PRIMARY KEY (Pessoa_idPessoa),
    CONSTRAINT fk_Funcionario_Pessoa
        FOREIGN KEY (Pessoa_idPessoa)
        REFERENCES Pessoa (idPessoa)
        ON UPDATE CASCADE
        ON DELETE CASCADE,
    CONSTRAINT fk_Funcionario_supervisor
        FOREIGN KEY (supervisor_idPessoa)
        REFERENCES Funcionario (Pessoa_idPessoa)
        ON UPDATE CASCADE
        ON DELETE SET NULL,                  -- supervisor saiu: subordinado fica sem
    CHECK (salario > 0)
) ENGINE = InnoDB;


-- =====================================================================
--  LAYER 2 - ANIMAIS
-- =====================================================================

-- ---------------------------------------------------------------------
--  Animal | Lado N do relacionamento 1:N com Cliente.
--  A FK fica AQUI porque este e' o lado N (um tutor tem varios pets,
--  mas cada pet pertence a um unico tutor).
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS Animal (
    idAnimal                 INT NOT NULL AUTO_INCREMENT,
    nome                     VARCHAR(60) NOT NULL,
    especie                  ENUM('Cao', 'Gato', 'Ave', 'Roedor', 'Reptil') NOT NULL,
    raca                     VARCHAR(60) NULL,
    dataNascimento           DATE NULL,      -- NULL: animal resgatado, idade desconhecida
    sexo                     ENUM('Macho', 'Femea') NOT NULL,
    porte                    ENUM('Pequeno', 'Medio', 'Grande') NOT NULL,
    pesoKg                   DECIMAL(5,2) NULL,
    castrado                 BOOLEAN NOT NULL DEFAULT FALSE,
    Cliente_Pessoa_idPessoa  INT NOT NULL,   -- FK do 1:N (tutor)
    PRIMARY KEY (idAnimal),
    CONSTRAINT fk_Animal_Cliente
        FOREIGN KEY (Cliente_Pessoa_idPessoa)
        REFERENCES Cliente (Pessoa_idPessoa)
        ON UPDATE CASCADE
        ON DELETE CASCADE,
    CHECK (pesoKg > 0)
) ENGINE = InnoDB;


-- ---------------------------------------------------------------------
--  Prontuario | RELACIONAMENTO 1:1 com Animal.
--  O UNIQUE na FK e' o que transforma o 1:N em 1:1 - impede que o mesmo
--  animal apareca em dois prontuarios.
--  Separado de Animal por ser dado clinico sensivel e de acesso restrito.
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS Prontuario (
    idProntuario     INT NOT NULL AUTO_INCREMENT,
    dataAbertura     DATE NOT NULL,
    alergias         TEXT NULL,
    observacoes      TEXT NULL,
    Animal_idAnimal  INT NOT NULL,
    PRIMARY KEY (idProntuario),
    UNIQUE (Animal_idAnimal),                -- garante o 1:1
    CONSTRAINT fk_Prontuario_Animal
        FOREIGN KEY (Animal_idAnimal)
        REFERENCES Animal (idAnimal)
        ON UPDATE CASCADE
        ON DELETE CASCADE
) ENGINE = InnoDB;


-- =====================================================================
--  LAYER 3 - ATENDIMENTOS
-- =====================================================================

-- ---------------------------------------------------------------------
--  Servico | Catalogo de servicos oferecidos (banho, tosa, consulta...).
-- ---------------------------------------------------------------------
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
) ENGINE = InnoDB;


-- ---------------------------------------------------------------------
--  Atendimento | A visita do animal ao petshop.
--  Lado N de DOIS relacionamentos 1:N (com Animal e com Funcionario).
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS Atendimento (
    idAtendimento                INT NOT NULL AUTO_INCREMENT,
    dataAtendimento              DATE NOT NULL,
    horaAtendimento              TIME NOT NULL,
    status                       ENUM('Agendado', 'Em Andamento', 'Concluido', 'Cancelado')
                                 NOT NULL DEFAULT 'Agendado',
    valorTotal                   DECIMAL(10,2) NOT NULL DEFAULT 0.00,
    Animal_idAnimal              INT NOT NULL,
    Funcionario_Pessoa_idPessoa  INT NULL,    -- NULL se o funcionario foi desligado
    PRIMARY KEY (idAtendimento),
    CONSTRAINT fk_Atendimento_Animal
        FOREIGN KEY (Animal_idAnimal)
        REFERENCES Animal (idAnimal)
        ON UPDATE CASCADE
        ON DELETE CASCADE,
    CONSTRAINT fk_Atendimento_Funcionario
        FOREIGN KEY (Funcionario_Pessoa_idPessoa)
        REFERENCES Funcionario (Pessoa_idPessoa)
        ON UPDATE CASCADE
        ON DELETE SET NULL,                  -- preserva o historico do atendimento
    CHECK (valorTotal >= 0)
) ENGINE = InnoDB;


-- ---------------------------------------------------------------------
--  ServicoPrestado | TABELA INTERMEDIARIA do N:M Atendimento x Servico.
--
--  NOME BEM DEFINIDO: nao usamos o padrao "Atendimento_has_Servico".
--  "ServicoPrestado" descreve o que a linha realmente representa -
--  um servico efetivamente executado naquele atendimento.
--
--  Atributos proprios da associacao:
--    quantidade   - o mesmo servico pode ser feito + de uma vez
--    precoCobrado - congela o preco da epoca (o preco do catalogo muda)
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS ServicoPrestado (
    Atendimento_idAtendimento  INT NOT NULL,
    Servico_idServico          INT NOT NULL,
    quantidade                 INT NOT NULL DEFAULT 1,
    precoCobrado               DECIMAL(10,2) NOT NULL,
    observacao                 VARCHAR(200) NULL,
    PRIMARY KEY (Atendimento_idAtendimento, Servico_idServico),   -- PK COMPOSTA
    CONSTRAINT fk_ServicoPrestado_Atendimento
        FOREIGN KEY (Atendimento_idAtendimento)
        REFERENCES Atendimento (idAtendimento)
        ON UPDATE CASCADE
        ON DELETE CASCADE,
    CONSTRAINT fk_ServicoPrestado_Servico
        FOREIGN KEY (Servico_idServico)
        REFERENCES Servico (idServico)
        ON UPDATE CASCADE
        ON DELETE CASCADE,
    CHECK (quantidade > 0),
    CHECK (precoCobrado >= 0)
) ENGINE = InnoDB;


-- =====================================================================
--  LAYER 4 - PRODUTOS
-- =====================================================================

-- ---------------------------------------------------------------------
--  Produto | Itens vendidos na loja (racao, medicamento, brinquedo...).
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS Produto (
    idProduto   INT NOT NULL AUTO_INCREMENT,
    nome        VARCHAR(100) NOT NULL,
    categoria   ENUM('Racao', 'Brinquedo', 'Higiene', 'Medicamento', 'Acessorio') NOT NULL,
    preco       DECIMAL(10,2) NOT NULL,
    estoque     INT NOT NULL DEFAULT 0,
    validade    DATE NULL,                   -- NULL: brinquedo/acessorio nao vence
    PRIMARY KEY (idProduto),
    CHECK (preco > 0),
    CHECK (estoque >= 0)
) ENGINE = InnoDB;


-- ---------------------------------------------------------------------
--  ProdutoConsumido | TABELA INTERMEDIARIA do N:M Atendimento x Produto.
--
--  NOME BEM DEFINIDO: "ProdutoConsumido" deixa claro que a linha
--  representa um produto gasto ou vendido durante o atendimento
--  (a vacina aplicada, o shampoo usado no banho, a racao levada).
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS ProdutoConsumido (
    Atendimento_idAtendimento  INT NOT NULL,
    Produto_idProduto          INT NOT NULL,
    quantidade                 INT NOT NULL DEFAULT 1,
    precoCobrado               DECIMAL(10,2) NOT NULL,
    PRIMARY KEY (Atendimento_idAtendimento, Produto_idProduto),   -- PK COMPOSTA
    CONSTRAINT fk_ProdutoConsumido_Atendimento
        FOREIGN KEY (Atendimento_idAtendimento)
        REFERENCES Atendimento (idAtendimento)
        ON UPDATE CASCADE
        ON DELETE CASCADE,
    CONSTRAINT fk_ProdutoConsumido_Produto
        FOREIGN KEY (Produto_idProduto)
        REFERENCES Produto (idProduto)
        ON UPDATE CASCADE
        ON DELETE CASCADE,
    CHECK (quantidade > 0),
    CHECK (precoCobrado >= 0)
) ENGINE = InnoDB;


-- =====================================================================
--  INDICES
--  Criados nas colunas que mais aparecem em clausulas WHERE.
--  Aceleram o SELECT ao custo de deixar INSERT/UPDATE um pouco mais lentos.
-- =====================================================================
CREATE INDEX idx_pessoa_nome      ON Pessoa (nome);
CREATE INDEX idx_animal_nome      ON Animal (nome);
CREATE INDEX idx_atendimento_data ON Atendimento (dataAtendimento);


-- =====================================================================
--  CONFERENCIA
-- =====================================================================
SHOW TABLES;
