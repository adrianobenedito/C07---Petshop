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
