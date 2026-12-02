from datetime import date

class Conta:

    def __init__(self, cliente, cpf, numeroConta, senha=None, saldo=0.0, agencia=""): #construcao da classe com poo
        self.cliente = cliente
        self.cpf = cpf
        self.titular = cpf                                                #mesmo valor do cpf para funcionar com a classe Agencia
        self.numeroConta = numeroConta
        self.numero = numeroConta                                         #mesmo valor para funcionar com o removerConta do Cliente
        self.agencia = agencia                                            #numero ou nome da agencia para salvar no json
        self.__senha = senha
        self.saldo = saldo
        self.transacoes = []

    def exibirInfo(self):                             #metodo para exibir as info sem exibir a senha
        print(f"Nome:{self.cliente}")
        print(f"Cpf:{self.cpf}")
        print(f"Numero da Conta:{self.numeroConta}")
        print(f"Saldo: R${self.saldo:.2f}")

    def getSaldo(self):                               #metodo para consultar o saldo
        return self.saldo

    def podeExcluir(self):                            #verifica se a conta tem saldo zerado para poder excluir
        return self.saldo == 0

    def paraDicionario(self):                         #converte a conta para dicionario para salvar no json
        return {
            "tipo": getattr(self, "tipo", "conta"),
            "numero": self.numero,
            "saldo": self.saldo,
            "agencia": self.agencia
        }

    def sacar(self, valorSaque):
        if self.saldo < valorSaque or valorSaque <= 0: #retorna False se o valor do saque for maior que o saldo ou saque = 0
            return False
        else:
            self.saldo = round(self.saldo - valorSaque, 2)
            self.transacoes.append({                               #diminui o valor da conta a partir do saque 
                "tipo": "Saque",
                "valor": valorSaque,
                "data": date.today().strftime("%d/%m/%Y")
            })
            return True

    def depositar(self, valorDeposito):
        if valorDeposito < 0.01:                     #valor minimo para deposito é de 1 centavo, caso seja menor retorna False
            return False
        else:
            self.saldo = round(self.saldo + valorDeposito, 2)     #aumenta o valor da conta a partir do deposito
            self.transacoes.append({
                "tipo": "Depósito",
                "valor": valorDeposito,
                "data": date.today().strftime("%d/%m/%Y")
            })
            return True

    def transferir(self, contaDestino, valor):
        if self.sacar(valor):                        #utiliza o metodo sacar como forma de reduzir o saldo
            contaDestino.depositar(valor)            #utiliza o metodo de depositar para poder transferir para a conta destino
            return True
        return False

    def autenticar(self, senhaDigitada):             #verifica se a senha digitada esta correta
        return self.__senha == senhaDigitada