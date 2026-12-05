import json
import os
from flask import Flask, render_template, request, redirect, url_for
from cliente import Cliente
from agencia import Agencia
from conta_corrente import ContaCorrente
from conta_poupanca import ContaPoupanca



app = Flask(__name__) #cria a aplicação web


#aqui é o filtro pra mostrar dinheiro no formato brasileiro
@app.template_filter("brl")
def brl(valor):
    texto = f"{valor:,.2f}"      #1234.5 vira "1,234.50" (formato americano)
    #troca a virgula por X, o ponto por virgula e o X por ponto,   ex: "1.234,50"
    return texto.replace(",", "X").replace(".", ",").replace("X", ".")



# Nome do arquivo onde os dados serão salvos
ARQUIVO_DADOS = 'dados_bancarios.json'

# Função para carregar clientes e contas a partir de um arquivo JSON
def carregar_dados():
    if os.path.exists(ARQUIVO_DADOS):
        with open(ARQUIVO_DADOS, 'r', encoding='utf-8') as f:
            conteudo = f.read().strip()

            if not conteudo:
                return []

            return json.loads(conteudo)

    return []


# Função para salvar clientes e contas em um arquivo JSON
def salvar_dados(dados):
    """Salva a lista de clientes e contas no arquivo JSON."""
    with open(ARQUIVO_DADOS, 'w', encoding='utf-8') as f:
        json.dump(dados, f, indent=4, ensure_ascii=False)


agencias = [] #lista para usar no sistema/ sistema fechado

def povoarEstruturas():
    dados = carregar_dados()
    agencias = [] #lista temporaria

    for dadoAgencia in dados: #cria cada objeto da classe agência com base nos dados
        #instancia
        agencia = Agencia(dadoAgencia['numero'], dadoAgencia['nome'], dadoAgencia['endereco'], [])

        for dadoCliente in dadoAgencia['clientes']: #usa o método que transforma para objeto
            cliente = Cliente.deDicionario(dadoCliente)

            for dadoConta in dadoCliente['contas']:

                if dadoConta['tipo'] == 'ContaCorrente':
                        conta = ContaCorrente(
                            cliente=dadoCliente['nome'],
                            cpf=dadoCliente['cpf'],
                            numeroConta=dadoConta['numero'],
                            saldo=dadoConta['saldo'],
                            limite=dadoConta['limiteChequeEspecial'],
                            tarifaMensal=dadoConta['tarifaMensal']
                        )

                        conta.chavesPix = dadoConta['chavesPix']


                elif dadoConta['tipo'] == 'ContaPoupanca':
                        conta = ContaPoupanca(
                            cliente=dadoCliente['nome'],
                            cpf=dadoCliente['cpf'],
                            numeroConta=dadoConta['numero'],
                            saldo=dadoConta['saldo'],
                            taxa=dadoConta['taxaRendimento']
                        )

                else:raise ValueError(f"Tipo de conta inválido: {dadoConta['tipo']}")
                
                conta.agencia = agencia
                cliente.adicionarConta(conta)

            agencia.adicionarCliente(cliente)

        agencias.append(agencia)

    return agencias
            

@app.route('/abrir_sistema', methods=['POST'])
def abrirSistema():
    if not agencias: #apenas se a lista estiver vazia
        agencias.extend(povoarEstruturas())

    return redirect(url_for('areaGerente'))


@app.route('/') #primeira rota - pagina inicial
def inicio():
    return render_template('index.html') #devolve o arquivo html


@app.route('/consultas')
def abaConsultas():
    if not agencias: #no caso da lista estiver vazia/sistema fechado
        return redirect(url_for('inicio'))
    
    #No caso de não ter buscado ainda, vai por padrão os segundos argumentos ou seja todas as contas do banco
    tipoBusca = request.args.get('tipo', 'Conta')
    busca = request.args.get('busca', '')
    filtroSaldo = request.args.get('filtro', 'Todos')


    if tipoBusca == 'CPF': #procura por um cliente especifico
         
         for agencia in agencias:
            cliente = agencia.procurarCliente(busca) #chama o método com o cpf digitado na busca

            if cliente:
                contasCliente = agencia.procurarPorCpf(busca) #busca=cpf, parametro necessario

                #todas as contas daquele cliente
                if filtroSaldo == 'Todos':

                    return render_template('consultas.html', cliente=cliente, contas=contasCliente)

                #somente as contas positivas daquele cliente
                else: #filtro = Contas positivas
                    contasPositivas = agencia.listar_ContasPositivas(contasCliente)

                    return render_template('consultas.html', cliente=cliente, contas=contasPositivas)

         return render_template('consultas.html', mensagem='Cliente não encontrado')

    #procurar nas contas do banco (sem pessoa específica)
    else: #tipo = 'Conta'
        contas = []  
        for agencia in agencias:
            contas.extend(agencia.listarContas())

        if filtroSaldo == 'Todos':
            return render_template('consultas.html', contas=contas)
    
        else: #filtro = Contas positivas
            contasPositivas = agencia.listar_ContasPositivas(contas)

            return render_template('consultas.html', contas=contasPositivas)


@app.route('/fechar_sistema', methods=['POST'])
def fecharSistema():
    if agencias:
        dados = []

        for agencia in agencias: #transforma para dicionario
            dados.append({
                "numero": agencia.numero,
                "nome": agencia.nome,
                "endereco": agencia.endereco,
                "clientes": [
                    cliente.paraDicionario()
                    for cliente in agencia.getClientes()
                ]
            })

        salvar_dados(dados) #salva os dados
        agencias.clear() #e limpa a lista

    return redirect(url_for('inicio'))

if __name__ == '__main__':
    app.run(debug=True)


