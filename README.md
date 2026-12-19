![LoopBank](./loopbank-banner.png)

## Objetivo do sistema

O **LoopBank** é um sistema web de gerenciamento bancário desenvolvido em equipe no curso de Engenharia de Computação da Universidade Federal de Sergipe (UFS). Seu objetivo é simular a administração de agências, clientes, contas e operações bancárias, aplicando conceitos de programação, orientação a objetos, persistência de dados e análise financeira.

## Tecnologias utilizadas

| Camada | Tecnologias |
| --- | --- |
| Backend | Python, Flask |
| Frontend | HTML, CSS, Jinja2 |
| Persistência | JSON |
| Análise e visualização de dados | Pandas, NumPy, Plotly, Statsmodels |
| Versionamento e colaboração | Git, GitHub, GitHub Projects |

## Arquitetura e estrutura de classes

A aplicação utiliza rotas Flask para integrar a interface web às classes do domínio bancário. Os dados são carregados do JSON ao abrir o sistema, manipulados em memória por meio de objetos Python e gravados novamente ao fechar o sistema.

```mermaid
classDiagram
    Agencia "1" --> "*" Cliente : gerencia
    Cliente "1" --> "*" Conta : possui
    Conta <|-- ContaCorrente
    Conta <|-- ContaPoupanca
    Conta "1" --> "*" Transacao : registra
    Dashboard ..> Agencia : consolida dados
    Relatorio ..> Cliente : analisa
```

| Classe ou módulo | Responsabilidade |
| --- | --- |
| `Agencia` | Gerenciamento de clientes, contas e consultas |
| `Cliente` | Dados cadastrais e contas associadas |
| `Conta` | Comportamentos comuns das contas bancárias |
| `ContaCorrente` | Regras específicas da conta corrente |
| `ContaPoupanca` | Regras de rendimento e resgate da poupança |
| `Transacao` | Registro e histórico de movimentações |
| `Dashboard` | Indicadores gerenciais |
| `Relatorio` | Gráficos e análises financeiras por cliente |

Os módulos Python estão na raiz do repositório. O arquivo `app.py` concentra as rotas e a integração com a persistência; `templates/` contém as páginas HTML, `static/css/` contém os estilos e `dados_bancarios.json` armazena os registros.

## Funcionalidades

- Gerenciamento de múltiplas agências, cadastro e exclusão de clientes.
- Validação de CPF e prevenção de cadastros duplicados.
- Consultas por CPF e número da conta, com filtros de saldo positivo.
- Operações de depósito, saque e resgate total da poupança.
- Histórico de transações e persistência em JSON.
- Dashboard gerencial, relatórios por cliente e gráficos de movimentação, evolução do saldo e regressão linear.

## Instruções de execução

Clone o repositório e crie um ambiente virtual:

```bash
git clone https://github.com/heloisaStudies/LoopBank.git
cd LoopBank
python3 -m venv .venv
source .venv/bin/activate
python -m pip install flask pandas numpy plotly statsmodels
python app.py
```

No Windows, utilize `py -m venv .venv` e ative o ambiente no PowerShell com `.\.venv\Scripts\Activate.ps1`.

Acesse [http://127.0.0.1:5000](http://127.0.0.1:5000). Abra o sistema pela interface e utilize a opção de fechá-lo antes de encerrar o servidor para salvar as alterações no JSON. Os gráficos podem exigir conexão com a internet para carregar os recursos do Plotly.

## Contribuições individuais

**[Heloísa Gravatá](https://github.com/heloisaStudies)**

- Implementação e expansão de funcionalidades relacionadas aos clientes, à conta poupança, aos relatórios e aos métodos de listagem.
- Desenvolvimento da interface e da lógica de consultas por CPF e número da conta, com filtros de saldo.
- Implementação de operações bancárias e integração do histórico de transações à interface.
- Colaboração na refatoração do sistema, na implementação de rotas Flask e nos testes de funcionamento.

As contribuições e suas respectivas tarefas estão documentadas no [GitHub Projects](https://github.com/users/heloisaStudies/projects/1) e no [histórico de commits](https://github.com/heloisaStudies/LoopBank/commits?author=heloisaStudies).

**Equipe:** [Heloísa Gravatá](https://github.com/heloisaStudies), [@eduardasouza-dev](https://github.com/eduardasouza-dev) e [@jotavecodex](https://github.com/jotavecodex).

## Evolução das 6 etapas

O desenvolvimento foi incremental, com tarefas organizadas no GitHub Projects e versões registradas por meio de tags.

| Etapa | Foco do desenvolvimento | Código |
| --- | --- | --- |
| 1 | Programação imperativa: funcionalidades iniciais de clientes e contas. | [etapa1](https://github.com/heloisaStudies/LoopBank/tree/etapa1) |
| 2 | Listas e tuplas, agências, funções de busca e relatórios. | [etapa2](https://github.com/heloisaStudies/LoopBank/tree/etapa2) |
| 3 | Dicionários, novos tipos de conta e testes de funcionamento. | [etapa3](https://github.com/heloisaStudies/LoopBank/tree/etapa3) |
| 4 | Listagens, dashboard e integração com Flask. | [etapa4](https://github.com/heloisaStudies/LoopBank/tree/etapa4) |
| 5 | Refatoração para POO; na etapa 5.1, refinamento das classes, rotas e acesso ao JSON. | [etapa5](https://github.com/heloisaStudies/LoopBank/tree/etapa5) / [etapa5.1](https://github.com/heloisaStudies/LoopBank/tree/etapa5.1) |
| 6 | Persistência de dados, transações e visualização financeira. | [etapa6](https://github.com/heloisaStudies/LoopBank/tree/etapa6) |

[GitHub Projects](https://github.com/users/heloisaStudies/projects/1) — tarefas e responsáveis · [Tags](https://github.com/heloisaStudies/LoopBank/tags) — versões do código · [Releases](https://github.com/heloisaStudies/LoopBank/releases) — versões publicadas.

> Projeto de finalidade educacional, não destinado ao uso com dados bancários reais ou em produção.
