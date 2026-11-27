# C07 – Petshop

Projeto Prático de Banco de Dados – Petshop "Patas & Cia"
Inatel – Instituto Nacional de Telecomunicações

| Nome | Matrícula |
|---|---|
| Adriano Benedito Ferreira Filho | GES 691 |

## O tema

Banco de dados de um **petshop com atendimento veterinário e loja**. O tutor (cliente) traz o
seu animal, um funcionário faz o atendimento e, nele, são prestados **serviços** (banho, tosa,
consulta, vacina) e consumidos ou vendidos **produtos** (ração, shampoo, medicamento).

## Estrutura

```
Entrega1/
  modelo_petshop.mwb            Modelo EER (MySQL Workbench)
  modelo_petshop.sql            Script do modelo
Entrega2/
  01_criacao_banco.sql          Banco e tabelas
  02_objetos_programaveis.sql   Function, trigger, procedure e view
  03_insercao_dados.sql         Inserção dos dados
  04_manipulacao_dados.sql      Comandos DML
  05_consultas_join.sql         Consultas com JOIN
  06_usuarios_roles.sql         Usuários e role
Entrega3/
  petshop_final.sql             Script SQL final (01 + 02 + 03 + 06 numa execução só)
  requirements.txt              Dependência Python (mysql-connector-python)
  banco.py                      Conexão, funções comuns e o menu
  main.py                       Menu principal
  clientes.py ... consultas.py  Um arquivo por entidade, com o SQL e as telas do CRUD
```

---

# Segunda Entrega

## Como executar

Requer MySQL 8.0+. Executar os arquivos da pasta `Entrega2` como `root`, na ordem 01 → 06.
O 02 vem antes do 03 para que o trigger já baixe o estoque na carga dos dados.

## 1. Script do modelo – `01`

Cria o banco `petshop` e as 10 tabelas do modelo da primeira entrega.

| Relacionamento | Tabelas | Como foi implementado |
|---|---|---|
| Herança | Pessoa → Cliente / Funcionario | A PK do subtipo é também FK para `Pessoa` |
| 1:1 | Animal – Prontuario | FK `Animal_idAnimal` em `Prontuario`, com `UNIQUE` |
| 1:N | Cliente – Animal | FK no lado N (`Animal`) |
| 1:N | Animal – Atendimento, Funcionario – Atendimento | FKs em `Atendimento` |
| N:M | Atendimento – Servico | Tabela intermediária `ServicoPrestado`, com PK composta |
| N:M | Atendimento – Produto | Tabela intermediária `ProdutoConsumido`, com PK composta |
| Recursivo | Funcionario – Funcionario | FK `supervisor_idPessoa` para a própria tabela |

Restrições usadas: `PRIMARY KEY`, `FOREIGN KEY` com `ON DELETE CASCADE` (apagar o pai apaga os
filhos), `NOT NULL`, `UNIQUE` (CPF, e-mail, nome do serviço), `CHECK` (preço, salário, estoque e
quantidade positivos), `DEFAULT`, `ENUM` e índices em `Pessoa.nome`, `Animal.nome` e
`Atendimento.dataAtendimento`.

## 2. Herança

`Pessoa` é o supertipo (nome, CPF, e-mail, telefone, nascimento). `Cliente` e `Funcionario` são os
subtipos, cada um só com os seus campos próprios. Na inserção, a pessoa é gravada primeiro e o
subtipo usa o mesmo id. As pessoas 1 a 5 são clientes, as 6 a 10 são funcionários e a 10 (Camila)
é funcionária e também cliente.

## 3. Inserção dos dados – `03`

Os `INSERT`s seguem a ordem das FKs: primeiro as tabelas "pai" (`Pessoa`, `Servico`, `Produto`),
depois as que apontam para elas. O supervisor é inserido antes do subordinado por causa da FK
recursiva. Em `ServicoPrestado` e `ProdutoConsumido`, `precoCobrado` guarda o preço da época do
atendimento, e o `valorTotal` de cada atendimento é a soma desses itens. Cada `INSERT` em
`ProdutoConsumido` já baixa o estoque pelo trigger. No final, um `SELECT COUNT(*)` por tabela
confere a carga.

| Tabela | Registros |
|---|---|
| Pessoa | 10 |
| Cliente | 6 |
| Funcionario | 5 |
| Animal | 6 |
| Prontuario | 5 |
| Servico | 6 |
| Produto | 7 |
| Atendimento | 6 |
| ServicoPrestado | 9 |
| ProdutoConsumido | 6 |

## 4. Comandos DML – `04`

Os comandos estão no arquivo na mesma ordem da tabela abaixo.

| # | Comando | Motivo |
|---|---|---|
| 1 | `INSERT` em `Prontuario` | Abrir o prontuário do Kiwi, atendido pela primeira vez |
| 2 | `INSERT` em `Animal` | Cadastrar um animal novo (Nina), adotado pelo Carlos |
| 3 | `UPDATE` em `Servico` (várias linhas) | Reajuste de 8% em todo o catálogo. O histórico não muda, porque os atendimentos guardam o `precoCobrado` |
| 4 | `UPDATE` em `Pessoa` e em `Cliente` | A Juliana trocou o telefone (dado de `Pessoa`) e a forma de contato (dado de `Cliente`). Por causa da herança, são dois `UPDATE`s pelo mesmo id |
| 5 | `INSERT` em `ProdutoConsumido` + `CALL` | Coleira usada no atendimento 5: o trigger baixa o estoque. Depois a procedure conclui o atendimento |
| 6 | `DELETE` em `ServicoPrestado` + `UPDATE` em `Atendimento` | A tutora do Kiwi tirou a hospedagem do atendimento 6. O `UPDATE` recalcula o total com a function |
| 7 | `DELETE` em `Atendimento` | Remover o atendimento 4, que foi cancelado. O `ON DELETE CASCADE` apaga junto os itens N:M dele |

Os `SELECT`s depois dos comandos mostram o resultado de cada alteração.

## 5. Procedure, View, Trigger e Function – `02`

| Objeto | O que faz | Por que foi criado |
|---|---|---|
| Function `fn_valor_atendimento(id)` | Soma `quantidade × precoCobrado` dos serviços e dos produtos de um atendimento (se não houver itens, a soma vale 0) | A regra do valor total fica num lugar só e é reaproveitada pela procedure e pelo `UPDATE` do 04 |
| Trigger `trg_produtoconsumido_ai` | `AFTER INSERT` em `ProdutoConsumido`: baixa do estoque a quantidade consumida (`NEW.quantidade`) | O estoque se atualiza sozinho, sem depender de quem registra o consumo |
| Procedure `sp_concluir_atendimento(id)` | Muda o status para Concluído, grava o total calculado pela function e dá 1 ponto de fidelidade ao tutor | Os dois `UPDATE`s (atendimento e cliente) sempre acontecem juntos e com a mesma regra |
| View `vw_agenda_atendimentos` | Agenda com data, hora, status, animal, tutor, telefone, funcionário responsável e valor | Evita repetir o JOIN de várias tabelas, e a recepção lê a agenda sem acesso a dados como salário e CPF |

## 6. Usuários e Role – `06`

Os usuários `ana_recepcao` e `bruno_recepcao` (senha `Recepcao@2026`) recebem a role
`role_atendimento`, que permite ler a agenda (view), cadastrar pessoas, clientes e animais e
consultar serviços e produtos. As permissões ficam na role, então qualquer mudança nela vale para
os dois usuários. O `SET DEFAULT ROLE` ativa a role automaticamente no login.

## 7. Consultas com JOIN – `05`

As consultas estão no arquivo na mesma ordem da tabela abaixo.

| # | Relacionamento | Consulta |
|---|---|---|
| 1 | Herança | Clientes com os dados herdados de `Pessoa` |
| 2 | Herança | Funcionários com os dados herdados de `Pessoa` |
| 3 | 1:1 | Ficha clínica: cada animal com o seu prontuário |
| 4 | 1:1 | Animais sem prontuário (`LEFT JOIN` + `IS NULL`) |
| 5 | 1:N | Cada tutor e os seus animais |
| 6 | 1:N | Quantidade de animais por tutor (`GROUP BY`) |
| 7 | N:M | Serviços de cada atendimento, com subtotal |
| 8 | N:M | Faturamento por serviço |
| 9 | N:M | Produtos consumidos em cada atendimento |
| 10 | 1:1 + 1:N + N:M | Gasto em serviços por animal nos atendimentos concluídos, com a alergia do prontuário |

---

# Terceira Entrega

Aplicação em **Python** que acessa o banco `petshop` pelo `mysql-connector-python` e oferece um
menu no terminal com o CRUD de todas as entidades e as consultas com JOIN.

## Como executar

Requer MySQL 8.0+ e Python 3.10+.

1. Criar o banco: executar `Entrega3/petshop_final.sql` como `root` (no Workbench ou pelo terminal).
2. Se a senha do `root` não for `root`, trocar em `CONFIG` no `banco.py`.
3. Instalar a dependência e rodar:

```powershell
cd Entrega3
pip install -r requirements.txt
python main.py
```

## Organização do código

| Arquivo | Papel |
|---|---|
| `banco.py` | `get_conexao()` com os dados de acesso. `consultar()` faz SELECT e devolve as linhas. `executar()` faz INSERT/UPDATE/DELETE e chama `commit()`. `executar_juntos()` roda vários comandos numa transação só. `ler()`, `mostrar()` e `menu()` cuidam da tela |
| `main.py` | Menu principal |
| `clientes.py`, `funcionarios.py`, `animais.py`, `prontuarios.py`, `servicos.py`, `produtos.py`, `atendimentos.py` | Um arquivo por entidade, com listar, buscar, cadastrar, atualizar e remover |
| `consultas.py` | As consultas com JOIN |

Os valores digitados vão sempre como parâmetro `%s`, nunca colados no SQL, para evitar SQL Injection.
Se o MySQL recusar um comando (id que não existe, CHECK, UNIQUE...), o menu mostra o erro e continua.

## Entidades no menu

Todos os menus têm as mesmas opções:

- **Listar todos**: busca geral, sem filtro.
- **Buscar por nome**: busca com filtro (`LIKE`).
- **Cadastrar**: `INSERT`.
- **Atualizar (por id)**: `UPDATE` com filtro pelo id. O menu mostra o valor atual entre colchetes e Enter mantém.
- **Remover (por id)**: `DELETE` sempre com filtro pelo id.

Em **Serviços** há também o **reajuste de preços**: `UPDATE` sem filtro (catálogo todo) ou com
filtro (uma categoria).

**Cliente** e **Funcionário** usam a herança: os dados comuns ficam em `Pessoa`. Por isso cadastrar,
atualizar e remover fazem dois comandos (em `Pessoa` e no subtipo) numa transação só. A linha de
`Pessoa` só é apagada se ela não tiver o outro papel (a Camila é cliente e funcionária).

A listagem de **Atendimentos** usa a view `vw_agenda_atendimentos` da segunda entrega.

## Consultas com JOIN (menu 8)

| # | Relacionamento | Consulta |
|---|---|---|
| 1 | 1:1 | Ficha clínica: animal + prontuário (`LEFT JOIN`, mostra também quem não tem prontuário) |
| 2 | 1:N | Tutores e os seus animais |
| 3 | N:M | Serviços de cada atendimento (pela tabela `ServicoPrestado`) |

## Script SQL final

`Entrega3/petshop_final.sql` junta, na ordem de execução, os scripts 01, 02, 03 e 06 da segunda
entrega. Os scripts 04 (DML de demonstração) e 05 (consultas) ficaram de fora, porque na
terceira entrega essas operações são feitas pela aplicação.
