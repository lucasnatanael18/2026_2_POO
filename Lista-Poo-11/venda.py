from datetime import datetime, date
from excecoes import RegraNegocioException

class Venda:
    def __init__(self, id, id_cliente, data, total):
        self.id = id
        self.id_cliente = id_cliente
        self.data = data
        self.total = total

    @property
    def id(self): return self.__id
    @id.setter
    def id(self, valor): self.__id = valor

    @property
    def id_cliente(self): return self.__id_cliente
    @id_cliente.setter
    def id_cliente(self, valor): self.__id_cliente = valor

    @property
    def data(self): return self.__data
    @data.setter
    def data(self, valor):
        if isinstance(valor, datetime): data_obj = valor
        elif isinstance(valor, date): data_obj = datetime.combine(valor, datetime.min.time())
        elif isinstance(valor, str):
            data_obj = None
            for formato in ("%d/%m/%Y %H:%M:%S", "%d/%m/%Y", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d"):
                try: data_obj = datetime.strptime(valor, formato); break
                except ValueError: pass
            if data_obj is None: raise RegraNegocioException("A data da venda está em formato inválido.")
        else: raise RegraNegocioException("A data da venda é inválida.")
        if data_obj > datetime.now(): raise RegraNegocioException("A data da venda não pode estar no futuro.")
        self.__data = valor

    @property
    def total(self): return self.__total
    @total.setter
    def total(self, valor):
        try: valor = float(valor)
        except (TypeError, ValueError): raise RegraNegocioException("O total da venda é inválido.")
        if valor < 0: raise RegraNegocioException("O total da venda não pode ser negativo.")
        self.__total = valor

    def __str__(self):
        return f"Venda: {self.id} | Cliente: {self.id_cliente} | Data: {self.data} | Total: R$ {self.total:.2f}"
