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
  conexao.py                    Dados de acesso e funções comuns de banco
  tela.py                       Leitura do teclado, tabela na tela, mensagens de erro e menu
  main.py                       Menu principal
  dao/                          Um arquivo por entidade, só com o SQL (padrão DAO)
  menus/                        Um arquivo por entidade, com as telas do CRUD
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
2. Instalar a dependência e rodar:

```powershell
cd Entrega3
python -m venv venv
venv\Scripts\Activate.ps1
pip install -r requirements.txt
$env:PETSHOP_DB_SENHA = "senha do root"   # se não for "root"
python main.py
```

## Organização do código

| Arquivo | Papel |
|---|---|
| `conexao.py` | `get_conexao()` com os dados de acesso. `consultar()` faz SELECT e devolve as linhas como `dict`. `executar()` faz INSERT/UPDATE/DELETE e chama `commit()`. `montar_where()` monta o WHERE só com os filtros preenchidos |
| `dao/*_dao.py` | Todo o SQL de cada entidade (padrão DAO). Os valores sempre vão como parâmetro `%s`, nunca concatenados, para evitar SQL Injection |
| `menus/*_menu.py` | As telas: lê os dados do teclado, chama o DAO e mostra o resultado |
| `tela.py` | Funções de leitura com validação (número, data, opção de ENUM), tabela na tela, tradução dos erros do MySQL e o menu |
| `main.py` | Testa a conexão e abre o menu principal |

Quando uma operação tem mais de um comando, eles rodam numa **transação**: se um falhar, o
`rollback()` desfaz os anteriores. Isso acontece no cadastro de cliente e funcionário (INSERT em
`Pessoa` e no subtipo) e no lançamento de itens do atendimento (INSERT do item + recálculo do total).

## Entidades no menu

| Menu | Tabelas | Buscar por filtro | Atualizar | Remover |
|---|---|---|---|---|
| Clientes | `Pessoa` + `Cliente` | nome, CPF, preferência de contato, pontos mínimos | por id (dois UPDATEs, por causa da herança) | por id |
| Funcionários | `Pessoa` + `Funcionario` | nome, cargo, salário mínimo, supervisor | por id; reajuste de salário de todos ou de um cargo | por id |
| Animais | `Animal` | nome, espécie, porte, tutor | por id | por id |
| Prontuários | `Prontuario` | nome do animal, alergia, data de abertura | por id | por id |
| Serviços | `Servico` | nome, categoria, preço máximo | por id; reajuste de preço do catálogo todo ou de uma categoria | por id |
| Produtos | `Produto` | nome, categoria, estoque baixo, validade | por id; reajuste de preço de todos ou de uma categoria | por id |
| Atendimentos | `Atendimento` + `ServicoPrestado` + `ProdutoConsumido` | status, data, animal, responsável | por id; cancelar os agendamentos de uma data | por id |

- **Busca geral**: a opção "Listar todos" de cada menu.
- **Busca por filtro**: o usuário preenche só os filtros que quiser (Enter pula).
- **Update com e sem filtro**: além da atualização de um registro pelo id, há atualizações em
  várias linhas sem filtro (reajuste do catálogo todo) e com filtro (reajuste de uma categoria ou
  cargo, cancelamento dos agendamentos de uma data).
- **Delete**: sempre pelo id, mostrando o registro e pedindo confirmação antes. Quando a remoção
  apaga dados em cascata (por exemplo, os animais de um cliente), o menu avisa antes.
- No **cliente** e no **funcionário**, a linha de `Pessoa` só é apagada se ela não tiver o outro
  papel: remover a Camila como cliente mantém o cadastro dela como funcionária.

No menu de atendimentos também são usados os objetos da 2ª entrega:

| Objeto | Onde é usado |
|---|---|
| View `vw_agenda_atendimentos` | "Listar todos" e "Buscar por filtro" dos atendimentos |
| Trigger `trg_produtoconsumido_ai` | "Lançar produto": o estoque baixa sozinho. Sem estoque, o `CHECK (estoque >= 0)` recusa e a transação é desfeita |
| Function `fn_valor_atendimento` | Recalcula o `valorTotal` sempre que um item é lançado ou retirado |
| Procedure `sp_concluir_atendimento` | "Concluir atendimento", chamada com `cursor.callproc()` |

## Consultas com JOIN (menu 8)

| # | Relacionamento | Consulta | Filtro |
|---|---|---|---|
| 1 | 1:1 | Ficha clínica: animal + prontuário (`LEFT JOIN`, mostra também quem não tem prontuário) | nome do animal |
| 2 | 1:N | Tutores e os seus animais | nome do tutor |
| 3 | 1:N | Quantidade de animais por tutor (`GROUP BY`) | - |
| 4 | N:M | Serviços de cada atendimento (pela tabela `ServicoPrestado`) | id do atendimento |
| 5 | N:M | Produtos de cada atendimento (pela tabela `ProdutoConsumido`) | id do atendimento |
| 6 | N:M | Faturamento por serviço (`GROUP BY`) | - |
| 7 | Herança | Papel de cada pessoa: cliente, funcionário ou os dois | - |

## Script SQL final

`Entrega3/petshop_final.sql` junta, na ordem de execução, os scripts 01, 02, 03 e 06 da segunda
entrega. Os scripts 04 (DML de demonstração) e 05 (consultas) ficaram de fora, porque na
terceira entrega essas operações são feitas pela aplicação.
