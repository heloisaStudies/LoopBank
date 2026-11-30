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