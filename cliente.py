class Cliente:
    def __init__(self, cpf, nome,  telefone="", email=""): 
         # aqui pergunta ao validarCpf se o cpf é válido (com ou sem pontuaçao)
        if not Cliente.validarCpf(cpf):
            raise ValueError("CPF inválido")     # nenhum cliente é criado com cpf inválido

        # só chega aqui se o cpf passou na validaçao
        self.cpf = Cliente.formatarCpf(cpf) # formatarCpf deixa no padrão 000.000.000-00, igual ao json do modelo
        self.nome = nome
        self.telefone = telefone
        self.email = email    

        # pra cada cliente ter a sua propria lista 
        self.contas = []


     # atualiza os dados do cadastro, precisa do self porque muda os dados DESTE cliente
    def atualizarCadastro(self, nome=None, telefone=None, email=None):
        if nome and nome.strip():             # se veio um nome (e nao é so espaco)
            self.nome = nome.strip()
        if telefone and telefone.strip():
            self.telefone = telefone.strip()
        if email and email.strip():
            self.email = email.strip()

    # continua existindo já que editarCliente da Agencia chama cliente.editarNome
    # aqui ele repassa pro atualizarCadastro, mudando apenas o nome
    def editarNome(self, novoNome):
        self.atualizarCadastro(nome=novoNome)


    # coloca uma conta na lista de contas desse cliente
    def adicionarConta(self, conta):
        self.contas.append(conta)

    # remove a conta que tem o numero informado
    # devolve True se removeu e False se nao achou 
    def removerConta(self, numeroConta):
        for conta in self.contas:
            if str(conta.numero) == str(numeroConta):   #str() nos dois lados pra comparar como texto
                self.contas.remove(conta)
                return True
        return False


    # devolve a lista de contas do cliente
    def getContas(self):
        return self.contas
          

        # de objeto PARA dicionário (usado ao SALVAR)
    # usa self porque converte ESTE cliente específico
    def paraDicionario(self):
        return {
            "nome": self.nome,
            "cpf": self.cpf, 
            "telefone": self.telefone,
            "email": self.email,
            "contas": [conta.paraDicionario() for conta in self.contas]
             # nesse caso cada conta teria um metodo paraDicionario()
            # para assim devolver os campos do json (tipo, numero, saldo e agencia)
        }


        # de dicionário PARA objeto (usado ao CARREGAR)
    # @classmethod porque ainda não existe objeto quando chamamos
    @classmethod
    def deDicionario(cls, dados):  # "cls" é no caso a própria classe 
        return cls(
            dados["cpf"],
            dados["nome"],
            dados.get("telefone", ""),   #get() pra nao dar erro se o campo nao existir no json
            dados.get("email", "")
        )




    # aqui tira tudo que nao é numero, 100.000.000-85 vira 100000000085
    @staticmethod
    def limparCpf(cpf):
        return "".join(c for c in cpf if "0" <= c <= "9")

    # coloca o cpf no padrao 000.000.000-00 (usa so depois de validar, entao tem 11 numeros)
    @staticmethod
    def formatarCpf(cpf):
        n = Cliente.limparCpf(cpf)
        return f"{n[0:3]}.{n[3:6]}.{n[6:9]}-{n[9:11]}"

    # compara o cpf desse cliente com outro, ignorando a pontuação dele
    def mesmoCpf(self, outroCpf):
        return Cliente.limparCpf(self.cpf) == Cliente.limparCpf(outroCpf or "")
    # serve pra busca, já que quem digita "10000001686" 
    # consegue achar o cliente guardado como "100.000.016-86"



    @staticmethod 
    def validarCpf(cpf): # ja que nao depende de nenhum cliente, não precisa do self
        # aqui embaixo são os códigos de antes, que ja existia na validação
        # esses do inicio sao os que precisaram ser adicionados 
        
        # cpf que nao é texto (None, numero) é invalido
        if not isinstance(cpf, str):
            return False
    # só aceita numeros, ponto e traço (ja que no modelo do json tá assim)
        for caractere in cpf:
            if (caractere < "0" or caractere > "9") and caractere not in ".-":
                return False
         
    # aqui tira a pontuação e daqui pra frente trabalha só com os 11 numeros
        cpf = Cliente.limparCpf(cpf)
         
    # Verifica se o cpf tem 11 caracteres ou se possui todos os dígitos iguais
        if len(cpf) != 11 or cpf == cpf[0] * 11:
                return False
            
    # Acumuladores inicializados
        soma1 = 0
        soma2 = 0
        
    # Verificação do penúltimo dígito
        for i in range(0, 9):
            soma1 += int(cpf[i]) * (10 - i)
        
        resto1 = soma1 % 11
        if resto1 == 0 or resto1 == 1:
            digito1 = 0
        else:
            digito1 = 11 - resto1
        
    # Verificação do último dígito
        for i in range(0, 10):
            soma2 += int(cpf[i]) * (11 - i)
        
        resto2 = soma2 % 11
        if resto2 == 0 or resto2 == 1:
            digito2 = 0
        else:
            digito2 = 11 - resto2
        
        return digito1 == int(cpf[9]) and digito2 == int(cpf[10])





