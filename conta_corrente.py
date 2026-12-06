from conta import Conta  #importa a classe Conta


class ContaCorrente(Conta):
    def __init__(self, numero, agencia, saldo=0.0, limiteChequeEspecial=500.0, tarifaMensal=20.0):
        super().__init__(numero, agencia, saldo)               #puxa os atributos da classe Conta
        self.__limiteChequeEspecial = limiteChequeEspecial     #limite de cheque especial é por padrao 500
        self.__tarifaMensal = tarifaMensal                     #valor da tarifa mensal
        self.__chavesPix = []                                  #lista de chaves pix

    def sacar(self, valor):
        disponivel = self._saldo + self.__limiteChequeEspecial   #saldo é somado mais o limite do cheque especial
        if valor <= 0 or valor > disponivel:
            return False
        self._saldo = round(self._saldo - valor, 2)
        self._registrar("saque", valor)                           #só registra quando o saque realmente aconteceu
        return True

    def cobrarTarifaMensal(self):
        self._saldo = round(self._saldo - self.__tarifaMensal, 2)  #desconta a tarifa direto do saldo
        self._registrar("tarifa", self.__tarifaMensal)              #a tarifa tambem aparece no extrato

    def emitirExtrato(self):
        disponivel = self._saldo + self.__limiteChequeEspecial
        return {                                                   #retorna os dados
            "numero": self._numero,
            "saldo": self._saldo,
            "limiteChequeEspecial": self.__limiteChequeEspecial,
            "totalDisponivel": round(disponivel, 2),
            "tarifaMensal": self.__tarifaMensal,
            "chavesPix": list(self.__chavesPix)
        }

    def paraDicionario(self):                                  #junta os dados da conta pai com os da conta corrente pra salvar no json
        dados = super().paraDicionario()
        dados["limiteChequeEspecial"] = self.__limiteChequeEspecial
        dados["tarifaMensal"] = self.__tarifaMensal
        dados["chavesPix"] = list(self.__chavesPix)
        return dados

    def cadastrarChavePix(self, chave):
        if not chave or chave in self.__chavesPix:  #nao aceita chave vazia nem repetida
            return False
        self.__chavesPix.append(chave)
        return True