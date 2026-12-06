class Dashboard:
    #junta os numeros da visao geral do gerente (nao mexe na classe Agencia)

    def __init__(self, agencias):
        self.agencias = agencias                         #lista com todas as agencias do sistema

    def listarClientes(self):
        clientes = []
        for agencia in self.agencias:
            clientes.extend(agencia.getClientes())       #junta os clientes de cada agencia
        return clientes

    def listarContas(self):
        contas = []
        for agencia in self.agencias:
            contas.extend(agencia.listarContas())        #a Agencia ja devolve as contas de todos os clientes
        return contas

    def quantidadeClientes(self):
        return len(self.listarClientes())

    def quantidadeContas(self):
        return len(self.listarContas())

    def saldoTotal(self):                                #soma o saldo de todas as contas do banco
        total = 0.0
        for conta in self.listarContas():
            total += conta.getSaldo()
        return round(total, 2)

    def maiorSaldo(self):
        saldos = [conta.getSaldo() for conta in self.listarContas()]
        if not saldos:                                   #sem contas, nao existe maior saldo
            return 0.0
        return max(saldos)

    def saldoMedio(self):
        quantidade = self.quantidadeContas()
        if quantidade == 0:                              #evita dividir por zero
            return 0.0
        return round(self.saldoTotal() / quantidade, 2)

    def gerarDashboard(self):                            #junta tudo em um dicionario so, que vai pro html
        return {
            "totalClientes": self.quantidadeClientes(),
            "totalContas": self.quantidadeContas(),
            "totalSaldo": self.saldoTotal(),
            "maiorSaldo": self.maiorSaldo(),
            "saldoMedio": self.saldoMedio()
        }