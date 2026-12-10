import json
from flask import Flask, render_template, request, redirect, url_for
from cliente import Cliente
from agencia import Agencia
from conta_corrente import ContaCorrente
from conta_poupanca import ContaPoupanca
from dashboard import Dashboard
from graficos import Relatorio
from transacao import Transacao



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
def carregar_dados_bancarios(ARQUIVO_DADOS="dados_bancarios.json"):
    with open(ARQUIVO_DADOS, 'r', encoding='utf-8') as f:
        dados_brutos = json.load(f)

    #codigo pertecente a antiga função de povoar dados
    agencias = [] #lista temporaria
                
    for dadoAgencia in dados_brutos: #cria cada objeto da classe agência com base nos dados
        #instancia
        agencia = Agencia(dadoAgencia['numero'], dadoAgencia['nome'], dadoAgencia['endereco'], [])
        for dadoCliente in dadoAgencia['clientes']: #usa o método que transforma para objeto
            cliente = Cliente.deDicionario(dadoCliente)
            
            for dadoConta in dadoCliente['contas']:
                        
                if dadoConta['tipo'] == 'ContaCorrente':
            
                    conta = ContaCorrente(
                            numero=dadoConta['numero'],
                            agencia=agencia,  # a agencia agora entra direto no construtor
                            saldo=dadoConta['saldo'],
                            limiteChequeEspecial=dadoConta['limiteChequeEspecial'],
                            tarifaMensal=dadoConta['tarifaMensal']
                            )
                    for chave in dadoConta['chavesPix']:  # a lista e privada, entao cadastra uma a uma
                        conta.cadastrarChavePix(chave)
                    
                    
                elif dadoConta['tipo'] == 'ContaPoupanca':
                    conta = ContaPoupanca(
                                    numero=dadoConta['numero'],
                                    agencia=agencia,
                                    saldo=dadoConta['saldo'],
                                    taxaRendimento=dadoConta['taxaRendimento']
                                )
                    
                else:
                            
                    raise ValueError(f"Tipo de conta inválido: {dadoConta['tipo']}")
                    
                for dadoTransacao in dadoConta['transacoes']:
                    transacao = Transacao.deDicionario(dadoTransacao) #cria o objeto
                    conta.adicionarTransacao(transacao) #adiciona a transacao ao historico da cconta

                cliente.adicionarConta(conta)
                    
            agencia.adicionarCliente(cliente)
                            
        agencias.append(agencia)
                        
    return agencias
        
    
# Função para salvar clientes e contas em um arquivo JSON
def salvar_dados_bancarios(agencias, ARQUIVO_DADOS='dados_bancarios.json'):
    #fazia parte da antiga função fecharSistema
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

    """Salva a lista de clientes e contas no arquivo JSON."""
    with open(ARQUIVO_DADOS, 'w', encoding='utf-8') as f:
        json.dump(dados, f, indent=4, ensure_ascii=False)
        

agencias = [] #lista para usar no sistema/ sistema fechado


@app.route('/abrir_sistema', methods=['POST'])
def abrirSistema():
    if not agencias: #apenas se a lista estiver vazia
        agencias.extend(carregar_dados_bancarios())

    return redirect(url_for('areaGerente'))


@app.route('/gerente') #rota que faltava: o abrirSistema redireciona pra ca (url_for('areaGerente'))
def areaGerente():
    if not agencias: #sistema fechado volta pra pagina inicial
        return redirect(url_for('inicio'))

    # calcula os numeros da visao geral (clientes, contas e saldos)
    dashboard = Dashboard(agencias).gerarDashboard()

    #graficos do cliente buscado na visao geral (classe Relatorio, igual ao collab)
    graficos = None
    termo = request.args.get('cliente', '').strip()
    if termo:
        encontrados = []
        for agencia in agencias:
            encontrados.extend(agencia.buscarClientes(termo))
        if len(encontrados) == 1: #só desenha quando a busca acha um unico cliente
            graficos = Relatorio(encontrados[0]).gerar_graficos()

    return render_template('sistema.html', agencias=agencias, dashboard=dashboard, graficos=graficos)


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
    mensagem = request.args.get('mensagem')


    if tipoBusca == 'CPF': #procura por um cliente especifico
         
         for agencia in agencias:
            cliente = agencia.procurarCliente(busca) #chama o método com o cpf digitado na busca

            if cliente:
                contasCliente = cliente.getContas() #pega as contas direto do cliente (a conta nao guarda mais o cpf, entao o procurarPorCpf da agencia nao serve)

                #todas as contas daquele cliente
                if filtroSaldo == 'Todos':

                    return render_template('consultas.html', cliente=cliente, contas=contasCliente)

                #somente as contas positivas daquele cliente
                else: #filtro = Contas positivas
                    contasPositivas = agencia.listar_ContasPositivas(contasCliente)

                    return render_template('consultas.html', cliente=cliente, contas=contasPositivas)

         return render_template('consultas.html', mensagem='Cliente não encontrado')

    #procurar nas contas do banco
    else: #tipo = 'Conta'

        if busca: #se buscou com o número da conta

            for agencia in agencias:#usa o metódo para pegar as contas do banco
                conta, cliente = agencia.procurarPorConta(busca) #pega o cliente da conta e a conta correspodente ao numero

                if cliente and conta: #achou o cliente e a conta

                    return render_template('consultas.html', conta=conta, cliente=cliente, mensagem=mensagem)

            return render_template('consultas.html', mensagem='Conta não encontrada') #não achou
                        
        else: #no caso de não buscar nada ou buscar/filtrar sem a conta
            
            contas = []
            for agencia in agencias:
                contas.extend(agencia.listarContas())

            if filtroSaldo == 'Todos':
                return render_template('consultas.html', contas=contas)
            
            else: #filtro = Contas positivas
                contasPositivas = agencia.listar_ContasPositivas(contas)
                
                return render_template('consultas.html', contas=contasPositivas)


#rota de clientes, para listar e buscar na lupa da tela
@app.route('/clientes')  
def abaClientes():      
    if not agencias:
        return redirect(url_for('inicio'))

    busca = request.args.get('busca', '')
    clientes = []
    for agencia in agencias:
        clientes.extend(agencia.buscarClientes(busca))

    return render_template('clientes.html', clientes=clientes, busca=busca)


#rota para cadastrar
@app.route('/clientes/cadastrar', methods=['GET', 'POST'])
def cadastrarCliente():
    if not agencias:
        return redirect(url_for('inicio'))

    if request.method == 'GET':          #a pessoa só abriu a página
        return render_template('cadastro_cliente.html', agencias=agencias)

    nome = request.form.get('nome', '').strip()   #clicou em cadastrar
    cpf = request.form.get('cpf', '')
    numeroAgencia = request.form.get('agencia', '')

    #procura a agencia escolhida (devolve False se não achar)
    agencia = Agencia.procurarAgencia(agencias, numeroAgencia)

    #1 - a agencia precisa existir
    if not agencia:
        return render_template('cadastro_cliente.html', erro='Escolha uma agência', agencias=agencias)

    #2 - o nome nao pode ficar vazio
    if nome == '':
        return render_template('cadastro_cliente.html', erro='Informe o nome', agencias=agencias)

    #3 - pergunta ao validarCpf antes de criar o cliente
    if not Cliente.validarCpf(cpf):
        return render_template('cadastro_cliente.html', erro='CPF inválido', agencias=agencias)

    #4 - confere se algum cliente de alguma agencia já tem esse CPF
    jaExiste = False
    for a in agencias:
        if a.procurarCliente(cpf):
            jaExiste = True

    if jaExiste:
        return render_template('cadastro_cliente.html', erro='CPF já cadastrado', agencias=agencias)

    #5 - passou em tudo, entao pode criar
    cliente = Cliente(cpf, nome)
    agencia.adicionarCliente(cliente)     #entra na agencia escolhida
    return redirect(url_for('abaClientes', busca=cliente.cpf))  #para ver o resultado na hora


#rota de excluir cliente
@app.route('/clientes/excluir/<cpf>', methods=['POST'])
def excluirCliente(cpf):
    removido = False
    for agencia in agencias:
        if not removido:             #só tenta enquanto ainda não removeu
            removido = agencia.removerCliente(cpf)
    return redirect(url_for('abaClientes'))

@app.route('/operaçoes', methods=['POST'])
def realizarOperação():
    if not agencias: #no caso do sistema fechado/ lista vazia
        return redirect(url_for('inicio'))

    numeroConta = request.form.get('numeroConta')
    operacao = request.form.get('operacao')
    valor = request.form.get('valor')

    #para cada agência afinal não sabemos a agencia da conta e o banco possui mais de uma
    for agencia in agencias:
        conta, cliente = agencia.procurarPorConta(numeroConta) #procura a conta e o cliente da conta (a verificação ocorre na função)

        if cliente and conta: 

            if operacao == 'SAQUE':
                valor = float(valor)
                saque = conta.sacar(valor)

                if saque:

                    return redirect(url_for(
                        'abaConsultas', 
                        tipo='Conta', 
                        busca=numeroConta,
                        mensagem='Saque realizado com sucesso'
                        ))

                
                else:
                    
                    return redirect(url_for(
                        'abaConsultas', 
                        tipo='Conta', 
                        busca=numeroConta,
                        mensagem='Valor inválido'
                        ))


            elif operacao == 'DEPOSITO':
                valor = float(valor)
                deposito = conta.depositar(valor)

                if deposito:

                    return redirect(url_for(
                        'abaConsultas', 
                        tipo='Conta', 
                        busca=numeroConta,
                        mensagem='Depósito realizado com sucesso'
                    ))
                
                else:

                    return redirect(url_for(
                        'abaConsultas',
                        tipo='Conta', 
                        busca=numeroConta, 
                        mensagem='Valor inválido'
                    ))

            elif operacao == 'RESGATE TOTAL':

                if type(conta) == ContaPoupanca:
                  resgate = conta.resgateTotal()

                  if resgate:
                      return redirect(url_for(
                          'abaConsultas',
                          tipo='Conta', 
                          busca=numeroConta,
                          mensagem='Resgate realizado com sucesso'
                          ))
                  else:
                      return redirect(url_for('abaConsultas', tipo='Conta', busca=numeroConta, mensagem='Saldo insuficiênte'))

                else:
                    return redirect(url_for('abaConsultas', tipo='Conta', busca=numeroConta, mensagem='Não é uma ponta poupança'))
                    
                      

            else:
                return redirect(url_for(
                    'abaConsultas', 
                    tipo='Conta', 
                    busca=numeroConta, 
                    mensagem='Operação Inválida'
                    ))

    return redirect(url_for('abaConsultas', tipo='Conta', busca=numeroConta, mensagem='Conta não encontrada'))

 


            

        

    
    

    


@app.route('/fechar_sistema', methods=['POST'])
def fecharSistema():
    if agencias:

        salvar_dados_bancarios(agencias, ARQUIVO_DADOS='dados_bancarios.json') #salva os dados
        agencias.clear() #e limpa a lista

    return redirect(url_for('inicio'))


if __name__ == '__main__':
    app.run(debug=True)