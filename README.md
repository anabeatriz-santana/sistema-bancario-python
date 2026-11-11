# Sistema Bancário em Python

Simulação de um banco no terminal, feita em Python puro (sem bibliotecas externas). Projeto do desafio da DIO, com melhorias em relação à versão base apresentada no curso.

## Funcionalidades

- Cadastrar usuários (CPF, nome, data de nascimento e endereço)
- Criar contas vinculadas a um usuário (agência `0001`, número sequencial)
- Depositar
- Sacar, respeitando as regras do banco
- Ver o extrato com data e hora de cada movimentação
- Listar todas as contas

## Regras do banco

| Regra | Valor |
|-------|-------|
| Limite por saque | R$ 500,00 |
| Saques por dia (por conta) | 3 |
| Agência | 0001 |

## O que foi melhorado

- **Cada conta tem o próprio saldo e extrato.** Um usuário pode ter várias contas, e o programa pergunta qual usar quando necessário.
- **Limite de saques por dia funcionando de verdade.** O programa conta os saques do dia a partir do extrato da conta e bloqueia o quarto saque.
- **Entradas validadas.** Letras no lugar de números, CPF fora do padrão ou data inexistente (como 31-02-2000) mostram uma mensagem de erro em vez de fechar o programa.
- **Extrato com data e hora** de cada depósito e saque.
- **Dinheiro com `Decimal`.** Evita erros de arredondamento do `float` (por exemplo, `0.1 + 0.2` dá `0.30000000000000004` em float).
- **Aceita vírgula ou ponto** nos valores: `150,50` ou `150.50`.

## Conceitos praticados

- Funções com parâmetros somente posicionais (`/`) e somente nomeados (`*`)
- Estruturas de dados: listas e dicionários aninhados
- List comprehension
- Módulos `datetime` e `decimal`
- Tratamento de erros com `try/except`
- Organização do código em funções com uma responsabilidade cada

## Como rodar

Precisa do Python 3.8 ou superior. Dentro da pasta do projeto:

```bash
python sistema_bancario.py
```

(No Mac/Linux, use `python3` no lugar de `python`.)

## Exemplo de uso

Extrato de uma conta depois de um depósito e três saques:

```
================ EXTRATO ================
Agência: 0001   C/C: 1
Titular: Maria Silva
-----------------------------------------
16/10/2026 01:02  Depósito   R$    1000.50
16/10/2026 01:02  Saque      R$     200.00
16/10/2026 01:02  Saque      R$     200.00
16/10/2026 01:02  Saque      R$     200.00
-----------------------------------------
Saldo: R$ 400.50
=========================================
```

Tentando um quarto saque no mesmo dia:

```
[ERRO] Operação falhou! Limite de 3 saques por dia atingido.
```

## Próximos passos

- Salvar usuários e contas em arquivo JSON, para os dados não se perderem ao fechar o programa
- Validar o CPF com os dígitos verificadores
- Criar uma versão orientada a objetos (classes `Cliente`, `Conta` e `Transacao`)
- Adicionar testes automatizados com `pytest`

## Referências

- Repositório do desafio (DIO): [trilha-python-dio](https://github.com/digitalinnovationone/trilha-python-dio)
- Código de referência: [desafio.py](https://github.com/digitalinnovationone/trilha-python-dio/blob/main/01%20-%20Estrutura%20de%20dados/desafio.py)
- Imagem de referência do desafio: [acesse aqui](https://academiapme-my.sharepoint.com/:i:/g/personal/renato_dio_me/EWlnaqvFAAZKmHaBBfA17-oBfb5pTrzoELam7dSgtOA7uQ?e=5UskS9)

## Créditos

Desafio proposto pela DIO. Implementação e melhorias desenvolvidas como parte dos meus estudos.
