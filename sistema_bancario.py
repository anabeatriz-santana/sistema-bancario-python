"""
Sistema Bancário em Python
==========================

Simulação de um banco no terminal: cadastro de usuários, criação de contas,
depósito, saque e extrato.

Este projeto parte do desafio da DIO (módulo de funções e estruturas de dados)
e traz melhorias em relação à versão base:

  * cada conta tem o próprio saldo e o próprio extrato;
  * o limite de saques diários é calculado a partir do extrato e funciona de verdade;
  * as entradas são validadas: digitar letras no lugar de números não quebra o programa;
  * o extrato mostra data e hora de cada movimentação;
  * o dinheiro usa Decimal, evitando os erros de arredondamento do float.
"""

from datetime import datetime
from decimal import Decimal, InvalidOperation

AGENCIA = "0001"
LIMITE_POR_SAQUE = Decimal("500.00")
LIMITE_SAQUES_DIARIOS = 3


# ---------------------------------------------------------------------------
# Interface com o usuário
# ---------------------------------------------------------------------------

def menu():
    """Mostra o menu de opções e devolve o que o usuário digitou."""
    texto = """
================ MENU ================
[d]  Depositar
[s]  Sacar
[e]  Extrato
[nc] Nova conta
[lc] Listar contas
[nu] Novo usuário
[q]  Sair
=> """
    return input(texto).strip().lower()


def ler_valor(mensagem):
    """Pede um valor em reais e devolve como Decimal (ou None se for inválido).

    Aceita vírgula ou ponto como separador decimal: 150,50 ou 150.50.
    """
    texto = input(mensagem).strip().replace(",", ".")

    try:
        valor = Decimal(texto).quantize(Decimal("0.01"))
    except InvalidOperation:
        print("\n[ERRO] Valor inválido! Digite apenas números, por exemplo: 150.50")
        return None

    if not valor.is_finite():
        print("\n[ERRO] Valor inválido! Digite apenas números, por exemplo: 150.50")
        return None

    return valor


# ---------------------------------------------------------------------------
# Usuários
# ---------------------------------------------------------------------------

def filtrar_usuario(cpf, usuarios):
    """Procura um usuário pelo CPF. Devolve o dicionário do usuário ou None."""
    for usuario in usuarios:
        if usuario["cpf"] == cpf:
            return usuario
    return None


def criar_usuario(usuarios):
    """Cadastra um novo usuário, validando CPF, nome e data de nascimento."""
    cpf = input("Informe o CPF (somente números): ").strip()

    if not (cpf.isdigit() and len(cpf) == 11):
        print("\n[ERRO] CPF inválido! Digite os 11 números, sem pontos ou traços.")
        return

    if filtrar_usuario(cpf, usuarios):
        print("\n[ERRO] Já existe um usuário com esse CPF!")
        return

    nome = input("Informe o nome completo: ").strip()
    if not nome:
        print("\n[ERRO] O nome não pode ficar vazio.")
        return

    data_nascimento = input("Informe a data de nascimento (dd-mm-aaaa): ").strip()
    try:
        datetime.strptime(data_nascimento, "%d-%m-%Y")
    except ValueError:
        print("\n[ERRO] Data inválida! Use o formato dd-mm-aaaa.")
        return

    endereco = input("Informe o endereço (logradouro, nro - bairro - cidade/UF): ").strip()

    usuarios.append({
        "nome": nome,
        "data_nascimento": data_nascimento,
        "cpf": cpf,
        "endereco": endereco,
    })
    print("\n[OK] Usuário criado com sucesso!")


# ---------------------------------------------------------------------------
# Contas
# ---------------------------------------------------------------------------

def criar_conta(agencia, numero_conta, usuarios):
    """Cria uma conta para um usuário já cadastrado. Devolve a conta ou None."""
    cpf = input("Informe o CPF do titular: ").strip()
    usuario = filtrar_usuario(cpf, usuarios)

    if not usuario:
        print("\n[ERRO] Usuário não encontrado. Cadastre o usuário primeiro (opção nu).")
        return None

    print(f"\n[OK] Conta {numero_conta} criada com sucesso!")
    return {
        "agencia": agencia,
        "numero_conta": numero_conta,
        "usuario": usuario,
        "saldo": Decimal("0.00"),
        "extrato": [],
    }


def selecionar_conta(contas):
    """Pergunta o CPF do titular e devolve a conta que será usada na operação.

    Se o titular tiver mais de uma conta, pede para escolher o número da conta.
    """
    cpf = input("Informe o CPF do titular da conta: ").strip()
    contas_do_titular = [conta for conta in contas if conta["usuario"]["cpf"] == cpf]

    if not contas_do_titular:
        print("\n[ERRO] Nenhuma conta encontrada para esse CPF.")
        return None

    if len(contas_do_titular) == 1:
        return contas_do_titular[0]

    print("\nEsse CPF tem mais de uma conta:")
    for conta in contas_do_titular:
        print(f"  C/C {conta['numero_conta']}")

    numero = input("Digite o número da conta: ").strip()
    for conta in contas_do_titular:
        if str(conta["numero_conta"]) == numero:
            return conta

    print("\n[ERRO] Número de conta inválido.")
    return None


def listar_contas(contas):
    """Mostra todas as contas cadastradas."""
    if not contas:
        print("\nNenhuma conta cadastrada ainda.")
        return

    for conta in contas:
        print("=" * 41)
        print(f"Agência:\t{conta['agencia']}")
        print(f"C/C:\t\t{conta['numero_conta']}")
        print(f"Titular:\t{conta['usuario']['nome']}")
        print(f"Saldo:\t\tR$ {conta['saldo']:.2f}")


# ---------------------------------------------------------------------------
# Operações bancárias
# ---------------------------------------------------------------------------

def registrar_transacao(conta, tipo, valor):
    """Guarda uma movimentação (depósito ou saque) no extrato da conta."""
    conta["extrato"].append({
        "tipo": tipo,
        "valor": valor,
        "data_hora": datetime.now(),
    })


def depositar(conta, valor, /):
    """Deposita um valor na conta.

    A barra (/) na lista de parâmetros significa que `conta` e `valor` só
    podem ser passados por posição: depositar(conta, valor).

    Como a conta é um dicionário, a função altera o próprio dicionário
    e por isso não precisa devolver nada.
    """
    if valor <= 0:
        print("\n[ERRO] Operação falhou! O valor informado é inválido.")
        return

    conta["saldo"] += valor
    registrar_transacao(conta, "Depósito", valor)
    print("\n[OK] Depósito realizado com sucesso!")


def sacar(*, conta, valor, limite, limite_saques):
    """Saca um valor da conta, respeitando as regras do banco.

    O asterisco (*) no começo da lista de parâmetros obriga a passar tudo
    pelo nome: sacar(conta=conta, valor=valor, ...). Fica bem mais legível
    quando a função recebe vários argumentos.
    """
    hoje = datetime.now().date()
    saques_hoje = len([
        mov for mov in conta["extrato"]
        if mov["tipo"] == "Saque" and mov["data_hora"].date() == hoje
    ])

    if valor <= 0:
        print("\n[ERRO] Operação falhou! O valor informado é inválido.")
    elif valor > conta["saldo"]:
        print("\n[ERRO] Operação falhou! Saldo insuficiente.")
    elif valor > limite:
        print(f"\n[ERRO] Operação falhou! O limite por saque é R$ {limite:.2f}.")
    elif saques_hoje >= limite_saques:
        print(f"\n[ERRO] Operação falhou! Limite de {limite_saques} saques por dia atingido.")
    else:
        conta["saldo"] -= valor
        registrar_transacao(conta, "Saque", valor)
        print("\n[OK] Saque realizado com sucesso!")


def exibir_extrato(conta):
    """Mostra todas as movimentações da conta e o saldo atual."""
    print("\n================ EXTRATO ================")
    print(f"Agência: {conta['agencia']}   C/C: {conta['numero_conta']}")
    print(f"Titular: {conta['usuario']['nome']}")
    print("-" * 41)

    if not conta["extrato"]:
        print("Não foram realizadas movimentações.")

    for mov in conta["extrato"]:
        data = mov["data_hora"].strftime("%d/%m/%Y %H:%M")
        print(f"{data}  {mov['tipo']:<9}  R$ {mov['valor']:>10.2f}")

    print("-" * 41)
    print(f"Saldo: R$ {conta['saldo']:.2f}")
    print("=" * 41)


# ---------------------------------------------------------------------------
# Programa principal
# ---------------------------------------------------------------------------

def main():
    usuarios = []
    contas = []

    while True:
        opcao = menu()

        if opcao == "d":
            conta = selecionar_conta(contas)
            if conta:
                valor = ler_valor("Informe o valor do depósito: ")
                if valor is not None:
                    depositar(conta, valor)

        elif opcao == "s":
            conta = selecionar_conta(contas)
            if conta:
                valor = ler_valor("Informe o valor do saque: ")
                if valor is not None:
                    sacar(
                        conta=conta,
                        valor=valor,
                        limite=LIMITE_POR_SAQUE,
                        limite_saques=LIMITE_SAQUES_DIARIOS,
                    )

        elif opcao == "e":
            conta = selecionar_conta(contas)
            if conta:
                exibir_extrato(conta)

        elif opcao == "nu":
            criar_usuario(usuarios)

        elif opcao == "nc":
            numero_conta = len(contas) + 1
            conta = criar_conta(AGENCIA, numero_conta, usuarios)
            if conta:
                contas.append(conta)

        elif opcao == "lc":
            listar_contas(contas)

        elif opcao == "q":
            print("\nAté logo!")
            break

        else:
            print("\n[ERRO] Opção inválida, escolha uma das opções do menu.")


if __name__ == "__main__":
    main()
