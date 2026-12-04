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
            if cliente.cpf == cpf:
                return cliente

        return False

    #procura as contas do cliente
    def procurarPorConta(self, cpf): #procura uma determinada conta
        contasAgencia = self.listarContas()
        contasCliente = [] 
        for conta in contasAgencia:                  
            if cpf == conta.cpf: 
                contasCliente.append(conta)

        return contasCliente
