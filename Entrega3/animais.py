# animais.py - CRUD da tabela Animal
from banco import consultar, executar, ler, menu, mostrar


def listar():
    mostrar(consultar("SELECT * FROM Animal ORDER BY nome"))


def buscar():
    nome = ler("Nome contém") or ""
    mostrar(consultar("SELECT * FROM Animal WHERE nome LIKE %s ORDER BY nome",
                      (f"%{nome}%",)))


def cadastrar():
    executar(
        "INSERT INTO Animal (nome, especie, raca, dataNascimento, sexo, porte, pesoKg, "
        "castrado, Cliente_Pessoa_idPessoa) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)",
        (ler("Nome"),
         ler("Espécie (Cao/Gato/Ave/Roedor/Reptil)"),
         ler("Raça"),
         ler("Data de nascimento (AAAA-MM-DD)"),
         ler("Sexo (Macho/Femea)"),
         ler("Porte (Pequeno/Medio/Grande)"),
         ler("Peso em kg"),
         ler("Castrado (1 = sim, 0 = não)"),
         ler("Id do tutor (cliente)")))
    print("\n  Animal cadastrado.")


def atualizar():
    id_animal = ler("Id do animal")
    linhas = consultar("SELECT * FROM Animal WHERE idAnimal = %s", (id_animal,))
    if not linhas:
        print("\n  Animal não encontrado.")
        return
    atual = linhas[0]
    print("  Enter mantém o valor atual.")
    executar(
        "UPDATE Animal SET nome = %s, especie = %s, raca = %s, dataNascimento = %s, "
        "sexo = %s, porte = %s, pesoKg = %s, castrado = %s, Cliente_Pessoa_idPessoa = %s "
        "WHERE idAnimal = %s",
        (ler("Nome", atual["nome"]),
         ler("Espécie", atual["especie"]),
         ler("Raça", atual["raca"]),
         ler("Data de nascimento", atual["dataNascimento"]),
         ler("Sexo", atual["sexo"]),
         ler("Porte", atual["porte"]),
         ler("Peso em kg", atual["pesoKg"]),
         ler("Castrado (1/0)", atual["castrado"]),
         ler("Id do tutor", atual["Cliente_Pessoa_idPessoa"]),
         id_animal))
    print("\n  Animal atualizado.")


def remover():
    """O prontuário e os atendimentos do animal saem junto (ON DELETE CASCADE)."""
    id_animal = ler("Id do animal")
    if executar("DELETE FROM Animal WHERE idAnimal = %s", (id_animal,)):
        print("\n  Animal removido.")
    else:
        print("\n  Animal não encontrado.")


def abrir():
    menu("ANIMAIS", [
        ("Listar todos", listar),
        ("Buscar por nome", buscar),
        ("Cadastrar", cadastrar),
        ("Atualizar (por id)", atualizar),
        ("Remover (por id)", remover),
    ])
