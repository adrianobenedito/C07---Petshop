# banco.py - conexão com o MySQL e funções usadas por todas as telas
import mysql.connector
from mysql.connector import Error

CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "root",
    "database": "petshop",
}


def get_conexao():
    return mysql.connector.connect(**CONFIG)


def consultar(sql, params=()):
    """SELECT: devolve a lista de linhas (cada linha é um dicionário)."""
    with get_conexao() as conexao, conexao.cursor(dictionary=True) as cursor:
        cursor.execute(sql, params)
        return cursor.fetchall()


def executar(sql, params=()):
    """INSERT, UPDATE ou DELETE: grava com commit() e devolve quantas linhas mudaram.
    Os valores vão sempre como %s, nunca colados no SQL (evita SQL Injection)."""
    with get_conexao() as conexao, conexao.cursor() as cursor:
        cursor.execute(sql, params)
        conexao.commit()
        return cursor.rowcount


def executar_juntos(comandos):
    """Vários comandos numa transação só (usado na herança Pessoa + Cliente/Funcionario).
    O commit() só acontece se todos derem certo; se um falhar, nada é gravado."""
    with get_conexao() as conexao, conexao.cursor() as cursor:
        total = 0
        for sql, params in comandos:
            cursor.execute(sql, params)
            total = total + cursor.rowcount
        conexao.commit()
        return total


def ler(mensagem, atual=None):
    """Lê um valor do teclado. Enter sem digitar mantém o valor atual (no UPDATE)
    ou devolve None (campo vazio)."""
    sufixo = f" [{atual}]" if atual is not None else ""
    texto = input(f"  {mensagem}{sufixo}: ").strip()
    return texto if texto else atual


def mostrar(linhas):
    """Imprime o resultado de um SELECT: uma linha com os nomes das colunas e
    depois uma linha por registro."""
    if not linhas:
        print("\n  Nenhum registro encontrado.")
        return
    colunas = list(linhas[0].keys())
    print()
    print("  " + " | ".join(colunas))
    for linha in linhas:
        valores = [str(linha[coluna]) for coluna in colunas]
        print("  " + " | ".join(valores))


def menu(titulo, opcoes, texto_sair="Voltar"):
    """Mostra o menu e chama a função da opção escolhida. opcoes: lista de (texto, função)."""
    while True:
        print(f"\n===== {titulo} =====")
        numero = 1
        for texto, funcao in opcoes:
            print(f"  {numero}. {texto}")
            numero = numero + 1
        print(f"  0. {texto_sair}")

        escolha = input("Opção: ").strip()
        if escolha == "0":
            return
        if not escolha.isdigit() or int(escolha) > len(opcoes):
            print("  Opção inválida.")
            continue

        texto, funcao = opcoes[int(escolha) - 1]
        try:
            funcao()
        except Error as erro:
            print(f"\n  ERRO do MySQL: {erro.msg}")
