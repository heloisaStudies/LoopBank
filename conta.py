from abc import ABC, abstractmethod                                  #importa abc pra criar a classe abstrata
from transacao import Transacao          

class Conta(ABC):                                                    #classe base abstrata de conta

    def __init__(self, numero, agencia, saldo=0.0):                  #construtor da classe conta
        self._numero = numero
        self._saldo = saldo
        self._agencia = agencia                                      #recebe o objeto da agencia

        self._transacoes = []                                         #lista do histórico, cada conta tem a sua 

    def adicionarTransacao(self, transacao):     #só guarda, nao mexe no saldo
        self._transacoes.append(transacao)

    def _registrar(self, tipo, valor):           #cria a transação e guarda
        self.adicionarTransacao(Transacao(tipo, valor))

    def getTransacoes(self):                     #devolve uma cópia
        return list(self._transacoes)            #assim quem usa de fora nao chega a estraga o histórico 

    def depositar(self, valor):
        if valor < 0.01:                                             #valor minimo pra deposito e de 1 centavo
            raise ValueError("valor minimo para deposito e 0.01")
        self._saldo = round(self._saldo + valor, 2)                  #aumenta o saldo e arredonda o valor
        self._registrar("deposito", round(valor, 2))                 #anota no histórico depois de mudar o saldo


    @abstractmethod
    def sacar(self, valor):                                          #cada tipo de conta implementa o saque do seu jeito
        pass

    def getSaldo(self):                                              #retorna o saldo atual
        return self._saldo

    @property
    def saldo(self):                                                 #pra funcionar com a classe Agencia
        return self._saldo

    @property
    def numero(self):                                                #pra funcionar com o removerConta do Cliente
        return self._numero

    def paraDicionario(self):                                        #prepara os dados da conta pra salvar no json
        return {
            "tipo": type(self).__name__,                             #pega o nome da classe igual o app.py espera
            "numero": self._numero,
            "saldo": self._saldo,
            "agencia": getattr(self._agencia, "numero", self._agencia),  #salva so o numero da agencia
            "transacoes": [t.paraDicionario() for t in self._transacoes] #cada transaçao se converte em dicionario (antes era [])                                    
        }


    