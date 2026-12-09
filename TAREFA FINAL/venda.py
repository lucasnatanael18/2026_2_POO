from datetime import datetime, date
from excecoes import RegraNegocioException


class Venda:
    def __init__(self, id, id_cliente, data, total, situacao="Pedido realizado", id_entregador=None):
        self.id = id
        self.id_cliente = id_cliente
        self.data = data
        self.total = float(total)
        self.situacao = situacao
        self.id_entregador = int(id_entregador) if id_entregador is not None else None

    @property
    def data(self): return self.__data
    @data.setter
    def data(self, valor):
        if isinstance(valor, datetime):
            data_obj = valor
        elif isinstance(valor, date):
            data_obj = datetime.combine(valor, datetime.min.time())
        else:
            try:
                data_obj = datetime.strptime(str(valor), "%d/%m/%Y %H:%M:%S")
            except ValueError:
                try: data_obj = datetime.strptime(str(valor), "%Y-%m-%d %H:%M:%S")
                except ValueError:
                    raise RegraNegocioException("A data da venda é inválida.")
        if data_obj > datetime.now():
            raise RegraNegocioException("A data da venda não pode estar no futuro.")
        self.__data = valor.strftime("%d/%m/%Y %H:%M:%S") if isinstance(valor, datetime) else str(valor)

    def __str__(self):
        return f"Venda {self.id} | Cliente {self.id_cliente} | {self.data} | R$ {self.total:.2f}"
