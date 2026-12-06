from conta import Conta  # importa a classe Conta


class ContaPoupanca(Conta):
    def __init__(self, numero, agencia, saldo=0.0, taxaRendimento=0.005):
        super().__init__(numero, agencia, saldo)                         #puxa os atributos da classe Conta
        self.__taxaRendimento = taxaRendimento                           #taxa mensal

    def sacar(self, valor):
        if valor <= 0 or valor > self._saldo:  #poupanca nao tem limite, so pode sacar o valor que tem disponivel 
            return False
        self._saldo = round(self._saldo - valor, 2)
        self._registrar("saque", valor)   #registra o saque
        return True

    def paraDicionario(self):                                          #junta os dados da conta pai com a taxa da poupanca pra salvar no json
        dados = super().paraDicionario()
        dados["taxaRendimento"] = self.__taxaRendimento
        return dados

    def aplicarRendimento(self):
        aumento = round(self._saldo * self.__taxaRendimento, 2)   #arredonda antes de calcular, pro historico bater com o saldo
        self._saldo = round(self._saldo + aumento, 2)
        self._registrar("rendimento", aumento)                     #o rendimento do mês entra como entrada


    def consultarProjecaoRendimento(self, meses):
        if meses <= 0:
            return self._saldo
        projecao = self._saldo * ((1 + self.__taxaRendimento) ** meses)  #calcula a projecao de juros compostos
        return round(projecao, 2)

    def resgateTotal(self):
        valor = self._saldo  #guarda o que tinha na conta
        self._saldo = 0.0    #zera a poupanca

        if valor > 0:                                    #não registra resgate de zero
            self._registrar("resgate", valor)
        return valor