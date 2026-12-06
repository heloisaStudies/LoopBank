import pandas as pd                                                  #importa pandas pra organizar os dados
import numpy as np                                                   #importa numpy pros calculos numericos
import plotly.express as px                                          #importa plotly pra gerar os graficos
import statsmodels.api as sm                                         #importa statsmodels pra regressao linear

MESES = {1: 'Janeiro', 2: 'Fevereiro', 3: 'Março', 4: 'Abril', 5: 'Maio', 6: 'Junho',
         7: 'Julho', 8: 'Agosto', 9: 'Setembro', 10: 'Outubro', 11: 'Novembro', 12: 'Dezembro'}


class Relatorio:                                                     #classe pra gerar os graficos e analises do cliente

    def __init__(self, cliente):                                     #construtor que puxa o cliente, contas e transacoes
        self.cliente = cliente
        self.contas = cliente.getContas()
        self.transacoes = self._transacoes_ordenadas()

    def _transacoes_ordenadas(self):                                 #junta todas as transacoes das contas e ordena por data
        todas = []
        for conta in self.contas:
            todas.extend(conta.getTransacoes())
        return sorted(todas, key=lambda t: t.data)                   #ordena pela data no formato aaaa-mm-dd

    def _dados_pizza(self):                                          #separa os saldos de cada conta pro grafico de pizza
        dados = {}
        for conta in self.contas:
            if conta.saldo <= 0:                                     #ignora saldo negativo pq pizza so aceita positivo
                continue
            nome = type(conta).__name__
            if nome in dados:                                        #se tiver duas contas do mesmo tipo diferencia pelo numero
                nome = f"{nome} {conta.numero}"
            dados[nome] = {"saldo": conta.saldo}
        return dados

    def _saldo_inicial(self):                                        #calcula qual era o saldo antes da primeira movimentacao
        patrimonio = sum(conta.saldo for conta in self.contas)
        efeito = sum(t.valor if t.ehEntrada() else -t.valor for t in self.transacoes)
        return round(patrimonio - efeito, 2)

    @staticmethod
    def plot_distribuicao_contas(dados_cliente, nome_cliente):       #gera o grafico de pizza comparando o saldo das contas
        df = pd.DataFrame({
            'Conta': list(dados_cliente.keys()),
            'Saldo': [info["saldo"] for info in dados_cliente.values()]
        })

        fig = px.pie(df, values='Saldo', names='Conta',
                     title=f'Distribuição de Patrimônio - {nome_cliente}',
                     color_discrete_sequence=['#4CAF50', '#2196F3'],
                     hole=0.3)                                       #deixa o grafico no estilo rosquinha
        return fig

    def plot_movimentacao_mensal(self):                              #gera o grafico de barras com entradas e saidas por mes
        if not self.transacoes:
            return None

        por_mes = {}                                                 #agrupa entradas e saidas de cada mes
        for t in self.transacoes:
            chave = t.data[:7]                                       #pega so o ano e o mes da data
            entradas, saidas = por_mes.get(chave, (0.0, 0.0))
            if t.ehEntrada():
                entradas += t.valor
            else:
                saidas += t.valor
            por_mes[chave] = (entradas, saidas)

        chaves = sorted(por_mes)
        df_movimentacao = pd.DataFrame({
            'Mês': [f"{MESES[int(c[5:7])]} {c[:4]}" for c in chaves],
            'Entradas (Depósitos/Pix)': [round(por_mes[c][0], 2) for c in chaves],
            'Saídas (Saques/Pagamentos)': [round(por_mes[c][1], 2) for c in chaves]
        })

        df_long = df_movimentacao.melt(id_vars='Mês', var_name='Tipo', value_name='Valor (R$)')  #transforma a tabela pro formato que o plotly precisa

        fig = px.bar(df_long, x='Mês', y='Valor (R$)', color='Tipo', barmode='group',
                     title='Movimentação Financeira Mensal',
                     color_discrete_map={'Entradas (Depósitos/Pix)': 'green',
                                         'Saídas (Saques/Pagamentos)': 'red'})
        return fig

    def _dataframe_evolucao(self):                                   #monta a tabela com a evolucao do saldo por data
        datas = pd.to_datetime([t.data for t in self.transacoes])
        valores = [t.valor if t.ehEntrada() else -t.valor for t in self.transacoes]

        df = pd.DataFrame({'Data': datas, 'Movimentação': valores}).sort_values('Data')
        df['Saldo Acumulado'] = df['Movimentação'].cumsum() + self._saldo_inicial()  #soma as movimentacoes a partir do saldo inicial
        return df

    def plot_evolucao_temporal(self):                                #gera o grafico de linha do saldo ao longo do tempo
        if not self.transacoes:
            return None

        df = self._dataframe_evolucao()

        fig = px.line(df, x='Data', y='Saldo Acumulado', markers=True,
                      title='Evolução do Saldo ao Longo do Tempo',
                      color_discrete_sequence=['purple'])

        fig.update_layout(xaxis_title='Período', yaxis_title='Saldo (R$)')
        return fig

    def analisar_tendencia(self):                                    #calcula a regressao linear e devolve o grafico e diagnostico
        if not self.transacoes:
            return None, None

        df = self._dataframe_evolucao()
        dias_passados = (df['Data'] - df['Data'].min()).dt.days.to_numpy()
        saldo_diario = df['Saldo Acumulado'].to_numpy()

        if len(set(dias_passados)) < 2:                              #precisa de pelo menos dois dias diferentes pra tracar a reta
            return None, None

        df_tendencia = pd.DataFrame({'Dias': dias_passados, 'Saldo': saldo_diario})

        fig = px.scatter(df_tendencia, x='Dias', y='Saldo', trendline='ols',  #desenha os pontos junto com a reta de tendencia
                         title='Análise de Tendência de Saldo (Regressão Linear OLS)',
                         labels={'Dias': 'Dias desde a 1ª movimentação', 'Saldo': 'Saldo em Conta (R$)'},
                         trendline_color_override='red')

        X = sm.add_constant(dias_passados)                           #prepara os dados pro calculo da regressao
        modelo = sm.OLS(saldo_diario, X)
        resultado = modelo.fit()

        inclinacao = resultado.params[1]                             #pega o coeficiente angular da reta
        valor = f"{abs(inclinacao):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

        if inclinacao > 0:
            diagnostico = {"sinal": "positiva",
                           "texto": f"Tendência POSITIVA. Crescimento médio de R$ {valor}/dia."}
        else:
            diagnostico = {"sinal": "negativa",
                           "texto": f"Tendência NEGATIVA. Queda média de R$ {valor}/dia."}
        return fig, diagnostico

    def gerar_graficos(self):                                        #monta todos os graficos em html pra mandar pro flask
        dados = self._dados_pizza()
        pizza = self.plot_distribuicao_contas(dados, self.cliente.nome) if dados else None
        barras = self.plot_movimentacao_mensal()
        linha = self.plot_evolucao_temporal()
        tendencia, diagnostico = self.analisar_tendencia()

        resultado = {}
        primeiro = True                                              #carrega o script do plotly so no primeiro grafico
        for chave, fig in (("pizza", pizza), ("barras", barras), ("linha", linha), ("tendencia", tendencia)):
            if fig is None:
                resultado[chave] = None
                continue
            fig.update_layout(height=380, margin=dict(t=60, b=40, l=20, r=20))
            resultado[chave] = fig.to_html(full_html=False,
                                           include_plotlyjs='cdn' if primeiro else False,
                                           default_height='380px', default_width='100%',
                                           config={'displayModeBar': False})
            primeiro = False
        resultado["diagnostico"] = diagnostico
        return resultado