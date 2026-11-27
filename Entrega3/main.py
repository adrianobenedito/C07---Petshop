# main.py - menu principal do sistema do Petshop "Patas & Cia"
import animais
import atendimentos
import clientes
import consultas
import funcionarios
import produtos
import prontuarios
import servicos
from banco import menu

print("=" * 45)
print("   PETSHOP PATAS & CIA - Sistema de Gestão")
print("=" * 45)

menu("MENU PRINCIPAL", [
    ("Clientes", clientes.abrir),
    ("Funcionários", funcionarios.abrir),
    ("Animais", animais.abrir),
    ("Prontuários", prontuarios.abrir),
    ("Serviços", servicos.abrir),
    ("Produtos", produtos.abrir),
    ("Atendimentos", atendimentos.abrir),
    ("Consultas com JOIN", consultas.abrir),
], texto_sair="Sair")
print("Até logo!")
