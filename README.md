![LoopBank](./loopbank-banner.png)

Sistema web de gerenciamento bancário desenvolvido em equipe no curso de **Engenharia de Computação da UFS**. O projeto evoluiu da programação imperativa para a orientação a objetos, integrando uma interface web, persistência de dados e análise financeira.

## Funcionalidades

- Gerenciamento de agências, clientes e contas correntes e poupanças.
- Consultas por CPF e número da conta, com filtros de saldo.
- Depósitos, saques, resgate de poupança e histórico de transações.
- Dashboard e relatórios financeiros com gráficos e regressão linear.
- Persistência em JSON com conversão entre registros e objetos Python.

## Tecnologias

`Python` · `Flask` · `Jinja2` · `HTML` · `CSS` · `JSON` · `Pandas` · `NumPy` · `Plotly` · `Statsmodels` · `Git`

## Desenvolvimento

O projeto foi construído em etapas, com refatorações progressivas: programação imperativa, listas e tuplas, dicionários, Flask, POO, persistência e visualização de dados.

- **[GitHub Projects](https://github.com/users/heloisaStudies/projects/1):** etapas, tarefas e responsáveis.
- **[Tags](https://github.com/heloisaStudies/LoopBank/tags):** código de cada versão.
- **[Releases](https://github.com/heloisaStudies/LoopBank/releases):** versões publicadas.

## Como executar

```bash
git clone https://github.com/heloisaStudies/LoopBank.git
cd LoopBank
python3 -m venv .venv
source .venv/bin/activate
python -m pip install flask pandas numpy plotly statsmodels
python app.py
```

No Windows (PowerShell), ative o ambiente virtual com `.\.venv\Scripts\Activate.ps1`.

Acesse [http://127.0.0.1:5000](http://127.0.0.1:5000). Feche o sistema pela interface para salvar as alterações no JSON antes de encerrar o servidor.

## Equipe

- [Heloísa Gravatá](https://github.com/heloisaStudies) — clientes, poupanças, relatórios, rotas Flask, consultas e operações bancárias.
- [@eduardasouza-dev](https://github.com/eduardasouza-dev) — fluxo do sistema, contas, relatórios e rotas Flask.
- [@jotavecodex](https://github.com/jotavecodex) — contas, agências, buscas, dashboard e gráficos.

Projeto de finalidade educacional, não destinado ao uso com dados bancários reais ou em produção.
