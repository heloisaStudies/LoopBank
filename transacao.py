from datetime import date

#basicamente, um registro com os três dados

class Transacao:
    def __init__(self, tipo, valor, data=None):
        self._tipo = tipo
        self._valor = valor
        if not data:                     #se não veio data, usa a de hoje
            data = str(date.today())      # fica como texto, exemplo "2026-12-06"
        self._data = data                  #se veio data (carregada do JSON), mantém a que veio

    @property
    def tipo(self):
        return self._tipo

    @property
    def valor(self):
        return self._valor

    @property
    def data(self):
        return self._data

    def ehEntrada(self):                 #a porta de entrada que será usado no grafico de barras
        return self._tipo == "deposito" or self._tipo == "rendimento"

    def paraDicionario(self):
        return {"tipo": self._tipo, "valor": self._valor, "data": self._data}

    @classmethod                            #já que ainda não existe objeto quando chamamos
    def deDicionario(cls, dados):
        return cls(dados["tipo"], dados["valor"], dados["data"])