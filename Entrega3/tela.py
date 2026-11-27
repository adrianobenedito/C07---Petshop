# tela.py - funções de entrada e saída usadas por todos os menus
import re
from datetime import date, timedelta
from decimal import Decimal, InvalidOperation

from mysql.connector import Error


# ---------------------------------------------------------------- entrada

def _ler(mensagem, converter, atual, obrigatorio):
    """Lê um valor do teclado e converte para o tipo certo.

    - atual: valor que já está no banco (usado no UPDATE). Se o usuário
      apertar Enter sem digitar nada, o valor atual é mantido.
    - obrigatorio=False: Enter sem digitar devolve None (campo opcional ou filtro).
    """
    while True:
        sufixo = f" [{atual}]" if atual is not None else ""
        texto = input(f"  {mensagem}{sufixo}: ").strip()
        if not texto:
            if atual is not None:
                return atual
            if not obrigatorio:
                return None
            print("    Campo obrigatório.")
            continue
        try:
            return converter(texto)
        except ValueError as erro:
            print(f"    Valor inválido: {erro}")


def ler_texto(mensagem, atual=None, obrigatorio=True):
    return _ler(mensagem, str, atual, obrigatorio)


def _inteiro(texto):
    if not texto.lstrip("-").isdigit():
        raise ValueError("digite um número inteiro")
    return int(texto)


def ler_int(mensagem, atual=None, obrigatorio=True):
    return _ler(mensagem, _inteiro, atual, obrigatorio)


def _decimal(texto):
    try:
        return Decimal(texto.replace(",", "."))
    except InvalidOperation:
        raise ValueError("digite um número, ex.: 49.90")


def ler_decimal(mensagem, atual=None, obrigatorio=True):
    return _ler(mensagem, _decimal, atual, obrigatorio)


def ler_data(mensagem, atual=None, obrigatorio=True):
    def converter(texto):
        try:
            return date.fromisoformat(texto)
        except ValueError:
            raise ValueError("data inexistente ou fora do formato AAAA-MM-DD")
    return _ler(mensagem + " (AAAA-MM-DD)", converter, atual, obrigatorio)


def _hora(texto):
    if not re.fullmatch(r"\d{1,2}:\d{2}(:\d{2})?", texto):
        raise ValueError("use o formato HH:MM")
    return texto


def ler_hora(mensagem, atual=None, obrigatorio=True):
    return _ler(mensagem + " (HH:MM)", _hora, atual, obrigatorio)


def ler_opcao(mensagem, opcoes, atual=None, obrigatorio=True):
    """Lê um valor que precisa estar na lista (usado nas colunas ENUM)."""
    def converter(texto):
        for opcao in opcoes:
            if opcao.lower() == texto.lower():
                return opcao
        raise ValueError("escolha uma das opções")
    return _ler(f"{mensagem} ({'/'.join(opcoes)})", converter, atual, obrigatorio)


def ler_sim_nao(mensagem, atual=None):
    """Lê s/n e devolve True/False (usado na coluna BOOLEAN)."""
    def converter(texto):
        if texto.lower() not in ("s", "n"):
            raise ValueError("digite s ou n")
        return texto.lower()
    padrao = None if atual is None else ("s" if atual else "n")
    return _ler(mensagem + " (s/n)", converter, padrao, True) == "s"


def confirmar(mensagem):
    return input(f"  {mensagem} (s/n): ").strip().lower() == "s"


# ---------------------------------------------------------------- saída

def formatar_duracao(valor):
    """O conector devolve a coluna TIME como timedelta; aqui vira "HH:MM:SS"."""
    segundos = int(valor.total_seconds())
    return f"{segundos // 3600:02d}:{segundos % 3600 // 60:02d}:{segundos % 60:02d}"


def _formatar(valor):
    if valor is None:
        return "-"
    if isinstance(valor, timedelta):
        return formatar_duracao(valor)
    texto = str(valor)
    return texto if len(texto) <= 35 else texto[:32] + "..."


def mostrar_tabela(linhas):
    """Imprime a lista de dicts devolvida pelo SELECT como uma tabela."""
    if not linhas:
        print("\n  Nenhum registro encontrado.")
        return
    colunas = list(linhas[0].keys())
    valores = [[_formatar(linha[c]) for c in colunas] for linha in linhas]
    larguras = [max(len(c), *(len(v[i]) for v in valores)) for i, c in enumerate(colunas)]

    print()
    print("  " + " | ".join(c.ljust(larguras[i]) for i, c in enumerate(colunas)))
    print("  " + "-+-".join("-" * largura for largura in larguras))
    for v in valores:
        print("  " + " | ".join(v[i].ljust(larguras[i]) for i in range(len(colunas))))
    print(f"\n  {len(linhas)} registro(s).")


def mostrar_erro(erro):
    """Traduz os erros mais comuns do MySQL para uma mensagem simples."""
    mensagens = {
        1062: "Já existe um registro com esse valor (UNIQUE ou chave primária).",
        1451: "O registro está sendo usado por outra tabela (FOREIGN KEY).",
        1452: "O id informado não existe na tabela relacionada (FOREIGN KEY).",
        3819: "O valor viola uma regra CHECK da tabela.",
        1406: "Texto maior do que o tamanho da coluna.",
        2003: "Não foi possível conectar ao MySQL. O servidor está ligado?",
        1045: "Usuário ou senha do MySQL inválidos (veja PETSHOP_DB_SENHA).",
        1049: "O banco petshop não existe. Rode o petshop_final.sql primeiro.",
    }
    print(f"\n  ERRO: {mensagens.get(erro.errno, 'Erro no banco de dados.')}")
    print(f"  (MySQL {erro.errno}: {erro.msg})")


# ---------------------------------------------------------------- menus

def menu(titulo, opcoes, texto_sair="Voltar"):
    """Mostra um menu e chama a função da opção escolhida.
    opcoes: lista de (texto, função)."""
    while True:
        print(f"\n===== {titulo} =====")
        for numero, (texto, _) in enumerate(opcoes, start=1):
            print(f"  {numero}. {texto}")
        print(f"  0. {texto_sair}")
        escolha = input("Opção: ").strip()

        if escolha == "0":
            return
        if escolha.isdigit() and 1 <= int(escolha) <= len(opcoes):
            try:
                opcoes[int(escolha) - 1][1]()
            except Error as erro:
                mostrar_erro(erro)
        else:
            print("  Opção inválida.")


def escolher_registro(nome, buscar_por_id):
    """Pede o id, busca o registro e mostra na tela.
    Devolve (id, registro) ou (None, None) se o id não existir."""
    id_registro = ler_int(f"Id do(a) {nome}")
    registro = buscar_por_id(id_registro)
    if registro is None:
        print(f"\n  {nome.capitalize()} {id_registro} não encontrado(a).")
        return None, None
    mostrar_tabela([registro])
    return id_registro, registro


def remover_por_id(nome, buscar_por_id, remover, aviso=None):
    """DELETE sempre filtrado pelo id e com confirmação, para não apagar
    registros por engano."""
    id_registro, registro = escolher_registro(nome, buscar_por_id)
    if registro is None:
        return
    if aviso:
        print(f"  Atenção: {aviso}")
    if confirmar(f"Confirma a remoção do(a) {nome} {id_registro}?"):
        remover(id_registro)
        print(f"\n  {nome.capitalize()} {id_registro} removido(a).")
    else:
        print("\n  Remoção cancelada.")
