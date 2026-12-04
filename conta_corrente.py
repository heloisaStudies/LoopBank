from datetime import date
from conta import Conta  # importa a classe Conta


class ContaExterna:  # classe simples so pra representar a conta de outro banco
    def __init__(self, banco, agencia, numero_conta):
        self.banco = banco
        self.agencia = agencia
        self.numero_conta = numero_conta
        self.saldo = 0.0

class ContaCorrente(Conta):
    def __init__(self, cliente, cpf, numeroConta, saldo=0.0, limite=500.0, tarifaMensal=20.0):
        super().__init__(cliente, cpf, numeroConta, saldo=saldo)  # puxa os atributos da classe Conta
        self.tipo = "ContaCorrente"
        self.limite = limite                          #limite de cheque especial, por padrao vem 500
        self.limiteChequeEspecial = limite          #mesmo valor do limite so pra bater com o nome do diagrama
        self.tarifaMensal = tarifaMensal                #valor da taxa mensal da conta
        self.chavesPix = []                             #lista vazia pra guardar as chaves pix cadastradas
        self.historico = []                               #guarda as movimentacoes pra mostrar no extrato

    def exibirInfo(self):
        super().exibirInfo()
        print(f"Tipo: {self.tipo}")
        print(f"Limite: R${self.limite:.2f}")
        print(f"Total Disponível: R${self.limite_disponivel():.2f}")

    def saldo_atual(self):
        return self.saldo  #retorna so o saldo atual

    def limite_disponivel(self):
        return round(self.saldo + self.limite, 2)           #junta o saldo que tem com o limite pra saber o total q da pra gastar

    def credito(self, valor):
        if valor <= 0 or valor > self.limite_disponivel():  #ve se tem limite disponivel pra usar
            return False
        self.saldo = round(self.saldo - valor, 2)
        self.historico.append(f"Credito: -R${valor:.2f}")  #salva no historico do extrato
        return True

    def depositar(self, valorDeposito):
        if super().depositar(valorDeposito):                             #usa o depositar da classe conta e registra no historico
            self.historico.append(f"Deposito: +R${valorDeposito:.2f}")
            return True
        return False

    def sacar(self, valorSaque):
        if valorSaque <= 0 or valorSaque > self.limite_disponivel():  #sobrescreve o sacar da classe conta pq precisa considerar o limite junto
            return False
        self.saldo = round(self.saldo - valorSaque, 2)
        self.transacoes.append({
            "tipo": "Saque",
            "valor": valorSaque,
            "data": date.today().strftime("%d/%m/%Y")
        })
        self.historico.append(f"Saque: -R${valorSaque:.2f}")  #salva o saque no historico
        return True

    def transferir(self, contaDestino, valor):
        if self.sacar(valor):                                 #usa o sacar dessa classe que olha o limite
            contaDestino.depositar(valor)
            return True
        return False

    def cobrarTarifaMensal(self):
        self.saldo = round(self.saldo - self.tarifaMensal, 2)                            #desconta o valor da tarifa direto do saldo
        self.historico.append(f"Tarifa mensal: -R${self.tarifaMensal:.2f}")                #registra a cobranca no extrato

    def cadastrarChavePix(self, chave):
        if not chave or chave in self.chavesPix:                                      #nao deixa cadastrar chave vazia nem repetida
            return False
        self.chavesPix.append(chave)                                                     #adiciona a chave na lista
        return True

    def emitirExtrato(self):
        return {                                                                       #retorna os dados e o historico da conta sem usar print
            "numeroConta": self.numeroConta,
            "titular": self.cliente,
            "historico": list(self.historico),
            "saldo": self.saldo,
            "limiteDisponivel": self.limite_disponivel()
        }

    def criar_conta_destino(self, banco, agencia, numero_conta):
        return ContaExterna(banco, agencia, numero_conta)                                   #cria o objeto da conta externa

    def transferir_outro_banco(self, banco_destino, agencia_destino, numero_conta_destino, valor):
        conta_destino = self.criar_conta_destino(
            banco_destino,
            agencia_destino,
            numero_conta_destino
        )
        if not self.sacar(valor):  
            return False
        conta_destino.saldo = round(conta_destino.saldo + valor, 2)                           #soma o valor direto no saldo do objeto
        return conta_destino                                                                  # retorna o objeto da conta externa ja atualizado


    def paraDicionario(self):
        dados = super().paraDicionario()
        dados["limiteChequeEspecial"] = self.limiteChequeEspecial
        dados["tarifaMensal"] = self.tarifaMensal
        dados["chavesPix"] = self.chavesPix

        return dados