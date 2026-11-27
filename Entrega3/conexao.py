# conexao.py - dados de acesso ao banco e funcoes que todos os DAOs usam
import os

import mysql.connector

# A senha sai da variavel de ambiente PETSHOP_DB_SENHA (padrao "root"),
# para nao deixar a senha real gravada no codigo.
CONFIG = {
    "host": "localhost",
    "port": 3306,
    "user": os.getenv("PETSHOP_DB_USUARIO", "root"),
    "password": os.getenv("PETSHOP_DB_SENHA", "root"),
    "database": "petshop",
}


def get_conexao():
    return mysql.connector.connect(**CONFIG)


def consultar(sql, params=()):
    """Executa um SELECT e devolve a lista de linhas (cada linha e' um dict)."""
    with get_conexao() as conexao:
        with conexao.cursor(dictionary=True) as cursor:
            cursor.execute(sql, params)
            return cursor.fetchall()


def executar(sql, params=()):
    """Executa um INSERT, UPDATE ou DELETE e confirma com commit().
    Devolve (linhas afetadas, id gerado pelo AUTO_INCREMENT)."""
    with get_conexao() as conexao:
        with conexao.cursor() as cursor:
            cursor.execute(sql, params)
            conexao.commit()
            return cursor.rowcount, cursor.lastrowid


def montar_where(filtros):
    """Monta o WHERE a partir de uma lista (trecho_sql, valor).

    Os filtros sem valor (None) sao ignorados. O trecho SQL e' fixo no codigo
    e so' o valor vem do usuario, sempre como parametro %s (evita SQL Injection).
    Ex.: [("a.nome LIKE %s", "%thor%"), ("a.especie = %s", None)]
         -> (" WHERE a.nome LIKE %s", ("%thor%",))
    """
    partes = []
    params = []
    for trecho, valor in filtros:
        if valor is not None:
            partes.append(trecho)
            params.append(valor)
    where = " WHERE " + " AND ".join(partes) if partes else ""
    return where, tuple(params)


def like(texto):
    """Transforma 'ana' em '%ana%' para buscar com LIKE (None continua None)."""
    return f"%{texto}%" if texto else None
