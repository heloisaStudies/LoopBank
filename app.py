import json
import os
import math
from flask import Flask, render_template, request, redirect, url_for
from conta import Conta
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
ARQUIVO_DADOS = 'dados.json'

# Função para carregar clientes e contas a partir de um arquivo JSON
def carregar_dados():
    """Lê a lista de clientes e contas salva no arquivo JSON."""
    if os.path.exists(ARQUIVO_DADOS):
        with open(ARQUIVO_DADOS, 'r', encoding='utf-8') as f:
            conteudo = f.read().strip()

            if not conteudo:
                return {"clientes" : [],
                         "contas" : []}
            return json.loads(conteudo)
    return {"clientes": [],
            "contas": []}
#essa função foi adaptada pra evitar que um arquivo vazio cause algum erro no futuro 


# Função para salvar clientes e contas em um arquivo JSON
def salvar_dados(dados):
    """Salva a lista de clientes e contas no arquivo JSON."""
    with open(ARQUIVO_DADOS, 'w', encoding='utf-8') as f:
        json.dump(dados, f, indent=4, ensure_ascii=False)

dados = carregar_dados()
clientes = [                    #transforma o dicionario em objetos e armazena na lista 
    Cliente.deDicionario(dados) #método da classe cliente
    for dado in dados['clientes']
                 ]
contas = dados['contas']




@app.route('/') #primeira rota - pagina inicial
def inicio():
    return render_template('index.html') #devolve o arquivo html


@app.route('/cadastro', methods=['POST', 'GET'])
def cadastroCliente():
    if request.method == 'GET':                       # so abriu a pagina: mostra o formulario
        return render_template('cadastro.html')

    nome = request.form.get('nome')            # pega os dados digitados
    cpf = request.form.get('cpf')
    telefone = request.form.get('telefone')
    email = request.form.get('email')

    # nome vazio ou so espacos
    if not nome or not nome.strip():          
        return render_template('cadastro.html', erro ='Informe seu nome')

    if not Cliente.validarCpf(cpf):                                # ve se o cpf é valido
        return render_template('cadastro.html', erro ='CPF inválido')

    # deixa o cpf no padrao, o mesmo que o Cliente guarda e que vem no json
    cpf = Cliente.formatarCpf(cpf)

    # telefone precisa ter 10 ou 11 numeros (se for com ddd), ignorando parenteses, espaço e traço
    digitosTelefone = ''.join(c for c in (telefone or '') if c.isdigit())
    if len(digitosTelefone) not in (10, 11):
        return render_template('cadastro.html', erro = 'Telefone inválido')

    if not email or '@' not in email:                        # checagem simples de email
        return render_template('cadastro.html', erro ='E-mail inválido')

    clienteCadastrado = agencia.procurarCliente(cpf)          # procura na agencia (objeto, nao a classe)

    # se o cpf ja existe manda pra tela de login
    if clienteCadastrado:                                          
        return redirect(url_for(
            'entrarConta',
            cpf = cpf,
            mensagem ='Esse CPF já está cadastrado',
            nome = clienteCadastrado.nome
        ))

    # cria o OBJETO Cliente (o init valida o cpf de novo) e coloca na lista da agencia
    novoCliente = Cliente(cpf, nome.strip(), telefone.strip(), email.strip())
    agencia.adicionarCliente(novoCliente)

    # o cadastro so cria o cliente, a conta é criada na tela de nova conta (onde escolhe tipo e senha por la)
    return redirect(url_for('criarNovaConta', cpf = cpf))


@app.route('/login', methods=['GET', 'POST'])
def entrarConta():
    if request.method == 'GET':            # mostra a pagina de login
        return render_template('login.html')

    cpf = request.form.get('cpf')

    # verifica se o cpf segue o padrao certo
    if not Cliente.validarCpf(cpf):         
        return render_template('login.html', erro ='CPF inválido')

    cpf = Cliente.formatarCpf(cpf)    # mesmo padrao guardado no Cliente

    cliente = agencia.procurarCliente(cpf)

    if not cliente:                 # cliente nao esta cadastrado
        return redirect(url_for(
            'cadastroCliente',
            mensagem ='CPF não encontrado. Faça seu cadastro!'
        ))

    # como no json modelo o diagrama nao tem senha na conta
    # entao o login é so pelo cpf nesse momento

    contasCliente = cliente.getContas()       # as contas ficam guardadas no proprio cliente

    if len(contasCliente) == 0:                # cliente sem nenhuma conta ainda
        return redirect(url_for('criarNovaConta', cpf = cpf))

    if len(contasCliente) == 1:           # so uma conta: entra direto nela
        return abrirAreaDaConta(cliente, contasCliente[0])

    # mais de uma conta: a pessoa escolhe qual quer abrir
    return render_template(
        'selecionar_conta.html',
        contas = contasCliente,
        cpf = cpf,
        cliente = cliente
    )


@app.route('/area_cliente')
def areaCliente():
    cpf = request.args.get('cpf')     # pega os dados pela url
    numeroConta = request.args.get('numerodaconta')

    cliente = agencia.procurarCliente(cpf)

    if not cliente:                # se cpf nao existe, entao volta pro login
        return redirect(url_for('entrarConta'))

    for conta in cliente.getContas():                         # percorre so as contas DESSE cliente
        if str(conta.numeroConta) == str(numeroConta):       # str() porque o numero da url vem como texto
            return abrirAreaDaConta(cliente, conta)           # achou: abre a area do tipo certo

    return redirect(url_for('entrarConta'))         # conta nao encontrada: volta pro login


@app.route('/selecionar_conta', methods=['POST'])
def selecionarConta():
    cpf = request.form.get('cpf')
    numeroConta = request.form.get('numeroConta')

    cliente = agencia.procurarCliente(cpf)

    if not cliente:
        return redirect(url_for('entrarConta'))

    # verifica qual conta ele escolheu ao clicar no botao
    for conta in cliente.getContas():              
        if str(conta.numeroConta) == str(numeroConta):
            return abrirAreaDaConta(cliente, conta)

    # se por algum motivo a conta nao for encontrada, recarrega a pagina mostrando as contas
    return render_template(
        'selecionar_conta.html',
        contas = cliente.getContas(),
        cpf = cpf,
        cliente = cliente,
        erro ='Conta inválida ou erro ao selecionar'
    )


@app.route('/excluir_cliente', methods=['POST'])
def excluirCadastro():
    cpf = request.form.get('cpf')

    agencia.excluirCliente(cpf)              # agencia é quem exclui

    return redirect(url_for('inicio'))


@app.route('/editar_cliente', methods=['GET', 'POST'])
def editarNome():
    cpf = request.values.get('cpf')                # values pega tanto da url quanto do formulario
    numeroConta = request.values.get('numerodaconta')

    if request.method == 'POST':
        cliente = agencia.procurarCliente(cpf)

        if cliente:
            # só muda o que vier preenchido: se o formulario nao mandar telefone/email, eles ficam como estavam
            cliente.atualizarCadastro(
                nome=request.form.get('nome'),
                telefone=request.form.get('telefone'),
                email=request.form.get('email')
            )

    # NAO salva no json por aqui, pois ele ele só será gravado quando o programa fechar

    return redirect(url_for(             # fica na pagina do cliente, mas com os dados editados
        'areaCliente',
        cpf = cpf,
        numerodaconta = numeroConta
    ))





# cada tipo de conta aponta pra sua classe
# assim, na hora de criar a conta, nao precisa de um monte de if 
CLASSE_POR_TIPO = {
    'corrente': ContaCorrente,
    'poupanca': ContaPoupanca

}

# FUNÇÕES AUXILIARES

def normalizarTipo(tipo):
    # tipo "Poupança" vira "poupanca"
    tipo = (tipo or '').lower()
    return tipo.replace('á', 'a').replace('ç', 'c')


def lerValor(texto):
    # transforma o que a pessoa digitou em número, tipo '1.250,50' vira 1250.5
    texto = (texto or '').strip().replace('R$', '').replace(' ', '')   # tira o R$ e os espacos

    if ',' in texto:                                  # formato brasileiro
        texto = texto.replace('.', '').replace(',', '.')

    try:
        valor = float(texto)
    except ValueError:                                # digitou letras, por exemplo
        return None

    if not math.isfinite(valor):                      # bloqueia "nan" e "inf"
        return None

    return round(valor, 2)                            # arredonda pra 2 casas decimais, por conta dos centavos


def gerarNumeroConta():  # gera o numero da proxima conta, o maior numero que ja existe + 1
    # default=0 faz funcionar tambem quando ainda nao tem nenhuma conta (ent a primeira vira 1)
    return max((conta.numeroConta for conta in agencia.contas), default=0) + 1


def buscarContaDoCliente(cpf, numeroConta):  # procura, entre as contas daquele cpf, a que tem o número informado
    for c in agencia.procurarContasCliente(cpf):      # percorre as contas da agencia
        if c.cpf == cpf and str(c.numeroConta) == str(numeroConta):   # str() porque o numero da URL vem como texto
            return c                                              # achou: devolve o objeto conta
    return None                                                   # nao achou
    


def valorDisponivel(conta):  # quanto a pessoa pode movimentar na conta (antes era o DISPONIVEL_POR_TIPO)
    # na corrente é saldo + limite (ex: saldo 100 + limite 500 = 600), na poupanca é so o saldo
    if hasattr(conta, 'limite_disponivel'):       # só a ContaCorrente tem esse método
        return conta.limite_disponivel()
    return conta.saldo



def abrirAreaDaConta(cliente, conta):
    # abre a area certa de acordo com a classe da conta (antes era if/elif repetidos em 3 rotas)
    # isinstance pergunta se "esse objeto é uma ContaCorrente?" e nao depende do atributo "tipo"
    if isinstance(conta, ContaCorrente):
        return render_template('area_corrente.html', cliente = cliente, conta = conta)

    if isinstance(conta, ContaPoupanca):
        return render_template('area_poupanca.html', cliente = cliente, conta = conta)

    return redirect(url_for('entrarConta'))         # tipo desconhecido, ent volta pro login



@app.route('/nova_conta', methods=['GET', 'POST'])
def criarNovaConta():
    cpf = request.args.get('cpf')                 # pega o cpf da URL
    cliente = agencia.procurarCliente(cpf)        # devolve o objeto Cliente (ou False se nao achar)


    classeConta = CLASSE_POR_TIPO[tipo]           # pega a classe certa (ContaCorrente ou ContaPoupanca)
    numero = gerarNumeroConta()                   # numero novo pra conta

    # cria o OBJETO da conta já do tipo certo
    #antes eram 2 passos: cadastrarConta e depois criarContaCorrente/criarContaPoupanca
    # a Conta recebe "cliente" e "cpf" separados e imprime o "cliente" como nome
    # por isso aqui passo cliente.nome se a conta passar a guardar o objeto Cliente
    novaConta = classeConta(cliente.nome, cpf, numero, senha=senha)

    agencia.adicionarConta(novaConta)             # coloca a conta na lista de contas da agência


    return redirect(url_for(
        'areaCliente',
        cpf=cpf,                                  # vai para a area do cliente
        numerodaconta=novaConta.numeroConta       # agora é atributo do objeto, nao mais chave de dicionario
    ))


@app.route("/gerente/dashboard")
def dashboard_gerente():
    # NAO carrega mais o json aqui, porque os dados ja estao na agencia, em memória

    # usar agencia.clientes e agencia.contas, também trocar conta['saldo'] por conta.saldo
    indicadores = gerarDashboard(agencia)         # faz os calculos

    # envia os resultados do python para o HTML
    return render_template(
        "dashboard.html",
        dados=indicadores
    )


@app.route('/relatorio')   # rota de relatorio
def pagina_relatorio():

    if agencia.contas:
        montante_banco = agencia.montante()       # soma de todos os saldos
        maior_saldo = agencia.maiorSaldo()        # maior saldo entre as contas
        menor_saldo = agencia.menorSaldo()        # menor saldo entre as contas
    else:
        montante_banco = 0
        maior_saldo = 0
        menor_saldo = 0

    # por enquanto mando vazio so pra nao quebrar o gerente.html
    resultados_agencias = []
    agencia_maior = None

    # manda tudo pro gerente.html desenhar a pagina
    return render_template(
        'gerente.html',
        montante_banco=montante_banco,
        maior_saldo=maior_saldo,
        menor_saldo=menor_saldo,
        total_clientes=agencia.quantidadeClientes(),   # metodo que já existe na agencia
        resultados_agencias=resultados_agencias,
        agencia_maior=agencia_maior
    )



#FUNÇÕES PARA A CONTA POUPANÇA
def aplicarRendimento(conta):
    # na poupança, aplica o rendimento se já passou 30 dias e salva só se algo mudou
    if normalizarTipo(conta.get('tipo')) != 'poupanca':
        return

    antes = conta['ultimoRendimento']   #guarda a data do último rendimento ANTES de verificar,
                                        # pra depois saber se o rendimento foi aplicado ou não
    verificarRendimento(conta)  
    #se ja passou 30 dias, essa funçao soma o rendimento ao saldo
    # e atualiza a data do ultimo rendimento pra hoje


    if conta['ultimoRendimento'] != antes:  
        salvar_dados({'clientes': clientes, 'contas': contas})
#se a data mudou, o rendimento foi aplicado, ent precisa gravar no json
#se nao mudou, naao grava nada, pra evitar salvar o arquivo à toa a cada clique


#ROTA DE DEPOSITO PRA CONTA CORRENTE E POUPANÇA
@app.route('/deposito', methods=['GET', 'POST'])
def depositar():
    #descobre quem é o cliente e qual é a conta
    #vem na URL quando abre a pagina e no formulario quando confirma
    cpf = request.values.get('cpf')
    numeroConta = request.values.get('numerodaconta')
 
    cliente = procurarCliente(clientes, cpf)
    conta = buscarContaDoCliente(cpf, numeroConta)
 
    if not cliente or not conta:                      #se tiver dados invalidos, a pessoa volta pro login
        return redirect(url_for('entrarConta'))
    
    aplicarRendimento(conta) #pra que o rendimento da conta poupança seja aplicado em deposito
 
    erro = None
    valorDigitado = ''
 
    #a pessoa clicou em "Confirmar deposito"
    if request.method == 'POST':
        valorDigitado = request.form.get('valor', '')
        valor = lerValor(valorDigitado)
 
        #escolhe a funçao de deposito de acordo com o tipo da conta
        tipo = normalizarTipo(conta.get('tipo'))
        funcaoDeposito = DEPOSITO_POR_TIPO.get(tipo)
 
        if valor is None or valor <= 0:
            erro = 'Informe um valor maior que zero'
        elif funcaoDeposito is None:
            erro = 'O depósito para este tipo de conta ainda não está disponível'
        elif funcaoDeposito(conta, valor):            # aplica as regras da conta
            salvar_dados({'clientes': clientes, 'contas': contas})
 
            #redireciona pra evitar deposito duplicado se a pagina for atualizada
            return redirect(url_for(
                'depositar',
                cpf=cpf,
                numerodaconta=numeroConta,
                sucesso=1
            ))
        else:
            erro = 'Não foi possível realizar o depósito.'
 
    #mostra a pagina (primeira visita, erro ou depósito feito com sucesso)
    sucesso = 'Depósito realizado com sucesso!' if request.args.get('sucesso') else None
 
    return render_template(
        'deposito.html',
        cliente=cliente,
        conta=conta,
        erro=erro,
        sucesso=sucesso,
        valor_digitado=valorDigitado
    )


#FUNÇÕES PRA CONTA 
    # descobre quanto a conta pode movimentar, usado na tela de saque
    # e nas mensagens de "saldo insuficiente"
def valorDisponivel(conta):
    tipo = normalizarTipo(conta.get('tipo'))
    calcular = DISPONIVEL_POR_TIPO.get(tipo)    # procura a regra do tipo da conta
 
    if calcular:
        return calcular(conta)
    return conta['saldo']    # se o tipo nao tiver regra propria, o disponível é so o saldo
 
 
def apenasDigitos(texto):
    # tira pontos, traços e espaços do cpf pra comparar só os numeros
    # ex: '123.456.789-00' vira '12345678900'
    return ''.join(c for c in str(texto or '') if c.isdigit())
 
 
def mesmoNumero(a, b):
   # compara agencia/numero da conta ignorando zeros à esquerda
    # ex '0001' e '1' contam como iguais (strip tira espaços, lstrip('0') tira os zeros)
    return str(a).strip().lstrip('0') == str(b).strip().lstrip('0')
 
 
def buscarContaDestino(agencia, numeroDestino, cpfDestino):  # procura a conta que vai RECEBER o dinheiro
    # a conta de destino só vale se agência, numero e cpf do titular baterem
    cpfLimpo = apenasDigitos(cpfDestino)
 
    for c in contas:
        if not mesmoNumero(c['agencia'], agencia):       # agencia diferente, pula
            continue
        if not mesmoNumero(c['numerodaconta'], numeroDestino):    # numero diferente, pula
            continue
 # a conta pode ter mais de um titular, ent confere a lista inteira
        titulares = [apenasDigitos(t) for t in c['clientes']]
        if cpfLimpo and cpfLimpo in titulares:
            return c
 
    return None    # nenhuma conta bateu com os tres dados



#ROTA DE SAQUE (CONTA CORRENTE E POUPANÇA)
@app.route('/saque', methods=['GET', 'POST'])
def sacar():
    # descobre quem é o cliente e qual é a conta
    # quem é o cliente e qual é a conta (URL na primeira visita, formulário ao confirmar)
    cpf = request.values.get('cpf')
    numeroConta = request.values.get('numerodaconta')
 
    cliente = procurarCliente(clientes, cpf)
    conta = buscarContaDoCliente(cpf, numeroConta)
 
    if not cliente or not conta:           # dados invalidos, volta pro login
        return redirect(url_for('entrarConta'))
    aplicarRendimento(conta)  #pra que o rendimento da conta poupança tbm seja aplicado em saque
 
    erro = None
    valorDigitado = ''    # guarda oque a pessoa digitou, pra reaparecer no campo se der algum erro
 # POST = a pessoa clicou em "Confirmar saque"
 # GET = só abriu a pagina, aí pula direto pro render_template lá embaixo
    if request.method == 'POST':
        valorDigitado = request.form.get('valor', '')    
        valor = lerValor(valorDigitado)  # transforma '1.250,50' em 1250.5 (ou None ou invalid)

        # escolhe a funçao de saque de acordo com o tipo da conta
        tipo = normalizarTipo(conta.get('tipo'))
        funcaoSaque = SAQUE_POR_TIPO.get(tipo)

 # as verificacoes vão em ordem, ent o primeiro problema encontrado vira a mensagem de erro
        if valor is None or valor <= 0:
            erro = 'Informe um valor maior que zero'

        elif funcaoSaque is None:   # tipo de conta que ainda nao tem saque implementado
            erro = 'O saque para este tipo de conta ainda não está disponível'

        elif funcaoSaque(conta, valor):               # aplica as regras da conta, True = saque feito
            salvar_dados({'clientes': clientes, 'contas': contas})  # grava o novo saldo no json
 
            # redireciona pra evitar saque duplicado se a psgina for atualizada
            return redirect(url_for(
                'sacar',
                cpf=cpf,
                numerodaconta=numeroConta,
                sucesso=1   #avisa que deu certo, pra mostrar a mensagem verde
            ))
        else:   # a funçao devolveu False, ou seja, valor acima do disponível
            erro = f'Saldo insuficiente. Você pode sacar até R$ {brl(valorDisponivel(conta))}'
 
    sucesso = 'Saque realizado com sucesso!' if request.args.get('sucesso') else None
 
    return render_template(
        'saque.html',
        cliente=cliente,
        conta=conta,
        disponivel=valorDisponivel(conta),  # valor mostrado em "Disponível para saque"
        erro=erro,
        sucesso=sucesso,
        valor_digitado=valorDigitado
    )
 



 #ROTA DE TRANFERENCIA (CONTA CORRENTE E POUPANÇA)
@app.route('/transferencia', methods=['GET', 'POST'])
def transferirDinheiro():           # cliente e conta de ORIGEM (quem está transferindo)
    cpf = request.values.get('cpf')
    numeroConta = request.values.get('numerodaconta')
 
    cliente = procurarCliente(clientes, cpf)
    conta = buscarContaDoCliente(cpf, numeroConta)
 
    if not cliente or not conta:        # dados invalidos, volta pro login
        return redirect(url_for('entrarConta'))
    aplicarRendimento(conta)  #pra que o rendimento da conta poupança tbm seja aplicado em tranferencia
 
    erro = None
    # o que que a pessoa digitou, pra não perder se der erro
    campos = {'agencia': '', 'numero_destino': '', 'cpf_destino': '', 'valor': ''}
    # POST = a pessoa clicou em "Confirmar transferência"
    if request.method == 'POST':
        campos = {
            'agencia': request.form.get('agencia', ''),
            'numero_destino': request.form.get('numero_destino', ''),
            'cpf_destino': request.form.get('cpf_destino', ''),
            'valor': request.form.get('valor', ''),
        }
 
        valor = lerValor(campos['valor'])       # procura a conta de destino com os dados digitados (None se nao existir)
        contaDestino = buscarContaDestino(
            campos['agencia'], campos['numero_destino'], campos['cpf_destino']
        )

        # escolhe a funçao de transferencia de acordo com o tipo da conta de origem
        tipo = normalizarTipo(conta.get('tipo'))
        funcaoTransferir = TRANSFERENCIA_POR_TIPO.get(tipo)
 
        if valor is None or valor <= 0:
            erro = 'Informe um valor maior que zero'
        elif funcaoTransferir is None:
            erro = 'A transferência para este tipo de conta ainda não está disponível'
        elif contaDestino is None:                     # agencia/numero/cpf nao bateram com nenhuma conta
            erro = 'Conta de destino não encontrada. Confira agência, número e CPF'
        elif contaDestino is conta:
            erro = 'Você não pode transferir para a própria conta'
        elif funcaoTransferir(conta, contaDestino, valor):   # aplica as regras da conta
            salvar_dados({'clientes': clientes, 'contas': contas})


        # redireciona pra evitar transferencia duplicada se a pagina for atualizada
            return redirect(url_for(
                'transferirDinheiro',
                cpf=cpf,
                numerodaconta=numeroConta,
                sucesso=1
            ))
        else:
            erro = f'Saldo insuficiente. Você pode transferir até R$ {brl(valorDisponivel(conta))}'
 
    sucesso = 'Transferência realizada com sucesso!' if request.args.get('sucesso') else None
 
    return render_template(
        'transferencia.html',
        cliente=cliente,
        conta=conta,
        campos=campos,
        erro=erro,
        sucesso=sucesso
    )


if __name__ == '__main__':
    app.run(debug=True)


