#métodos antigos da classe Agencia

#RELATORIO 

    #soma todos os saldos
    def montante(self): #como temos apenas 1 agência, correponde ao saldo de todas as contas da agencia/banco
        montante = 0
        for conta in self.contas: #soma o saldo de cada conta
            montante += conta.saldo

        return montante

    def maiorSaldo(self):
        saldos = list(map(lambda conta: conta.saldo, self.contas)) #pega o saldo de cada conta da lista de contas(self.contas)

        return max(saldos) #retorna o maior dos saldos

    def menorSaldo(self):
        saldos = list(map(lambda conta: conta.saldo, self.contas)) #pega o saldo de cada conta da lista de contas(self.contas)

        return min(saldos) #retorna o menor dos saldos

    def quantidadeClientes(self):
        return len(self.clientes) #quantidade de clientes na lista de clientes

    def quantidadeContas(self): 
        return len(self.contas) #quantidade de contas na lista de contas

    def saldoMedio(self):
        if not self.contas:
            return 0
        
        return self.montante / self.quantidadeContas #basicamente uma média total/quantidade


#DASHBOARD

    def gerarDashboard(self): #junta todas as informações dos métodos em um lugar só
        dashboard = { 
            'totalClientes': self.quantidadeClientes(),
            'totalContas': self.quantidadeContas(),
            'totalSaldo': self.montante(),
            'maiorSaldo': self.maiorSaldo(),
            'saldoMedio': self.saldoMedio()
            }

        return dashboard