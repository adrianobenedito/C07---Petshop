# main.py - menu principal do sistema do Petshop "Patas & Cia"
from mysql.connector import Error

from conexao import get_conexao
from menus import (animal_menu, atendimento_menu, cliente_menu, consultas_menu,
                   funcionario_menu, produto_menu, prontuario_menu, servico_menu)
from tela import menu, mostrar_erro


def testar_conexao():
    """Abre e fecha uma conexão só para avisar logo no início se algo está errado."""
    try:
        with get_conexao() as conexao:
            print(f"Conectado ao MySQL {conexao.server_info}, banco petshop.")
        return True
    except Error as erro:
        mostrar_erro(erro)
        return False


def main():
    print("=" * 45)
    print("   PETSHOP PATAS & CIA - Sistema de Gestão")
    print("=" * 45)
    if not testar_conexao():
        return

    menu("MENU PRINCIPAL", [
        ("Clientes", cliente_menu.abrir),
        ("Funcionários", funcionario_menu.abrir),
        ("Animais", animal_menu.abrir),
        ("Prontuários", prontuario_menu.abrir),
        ("Serviços", servico_menu.abrir),
        ("Produtos", produto_menu.abrir),
        ("Atendimentos", atendimento_menu.abrir),
        ("Consultas com JOIN", consultas_menu.abrir),
    ], texto_sair="Sair")
    print("Até logo!")


if __name__ == "__main__":
    main()
