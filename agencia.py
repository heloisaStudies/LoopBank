from cliente import Cliente

class Agencia:

    def __init__(self, numero, nome, endereco, clientes):
        self.numero = numero
        self.nome = nome
        self.endereco = endereco
        self.clientes = clientes
    
    def adicionarCliente(self, cliente : Cliente): #(cliente : Cliente) -> objeto (cliente) da classe (Cliente) 
       self.clientes.append(cliente) #adiciona a lista clientes

    def getClientes(self): #método para poder consultar/visualizar a lista de clientes
        return self.clientes #apenas devolve a lista

    def listarContas(self): #lista contas
        contasAgencia = []
        for cliente in self.clientes:   
            contasAgencia.extend(cliente.contas) #adiciona cada conta de cada cliente na lista, se o cliente tiver +1 conta são adicionada separadas

        return contasAgencia

    def listar_ContasPositivas(self, contasAgencia):
        contasPositivas = list(filter(lambda conta: conta.saldo > 0, contasAgencia)) #filtra as contas com saldo positivo e armazena numa lista

        return contasPositivas

    def procurarCliente(self, cpf): #procura um determinado cliente
        for cliente in self.clientes:
            if cliente.mesmoCpf(cpf):
                return cliente

        return False


    def removerCliente(self, cpf):  #exclui cliente da lista de cadastros
        for cliente in self.clientes:
            if cliente.mesmoCpf (cpf):
                self.clientes.remove(cliente)
                return True
        return False

    def buscarClientes(self, termo): #busca o cliente a partir do que foi digitado
        #termo é o que a pessoa digitar
        termo = termo.strip().lower() #para a pesquisa nao depender de letras maiusculas ou minusculas
        digitos = Cliente.limparCpf(termo)

        return [c for c in self.clientes
            if termo in c.nome.lower()
            or (digitos and digitos in Cliente.limparCpf(c.cpf))]
    

    #procura as contas do cliente
    def procurarPorCpf(self, cpf):
        contasAgencia = self.listarContas() 
        contasCliente = [] 
        for conta in contasAgencia:                  
            if cpf == conta.cpf: 
                contasCliente.append(conta)

        return contasCliente

    def procurarPorConta(self, numeroConta): #procura o cliente da conta(conta especifica)
        contas = self.listarContas()
        for conta in contas:
            if conta.numeroConta == numeroConta:
                cliente = conta.cliente

                return cliente

        return False

    @staticmethod #não precisa acessar a instãncia, nem a classe
    def procurarAgencia(agencias, numero): #procura uma agencia especifica
        for agencia in agencias:
            if agencia.numero == numero:
                return agencia

        return False
    
    @staticmethod
    def listarAgencias(agencias):
        return agencias
    
    @staticmethod
    def listarClientesAgencias(agencias): #para cada agencia, pega a lista a de clientes
        clientesAgencia = list(map(lambda agencia: agencia.clientes, agencias)) 

        return clientesAgencia




