class Frete:
    def __init__(self, d: float, p: float):
        self._distancia = float(d)
        self._peso = float(p)

    def ValorFrete(self) -> float:
        return self._distancia * self._peso * 0.01

    def ToString(self) -> str:
        return (
            f"Frete | Distância: {self._distancia:g} km | "
            f"Peso: {self._peso:g} kg | Valor: R$ {self.ValorFrete():.2f}"
        )

    def __str__(self):
        return self.ToString()


class FreteExpresso(Frete):
    def __init__(self, d: float, p: float, s: float):
        super().__init__(d, p)
        self.__seguro = float(s)

    def ValorFrete(self) -> float:
        return 2 * super().ValorFrete() + 0.01 * self.__seguro

    def ToString(self) -> str:
        return (
            f"Frete expresso | Distância: {self._distancia:g} km | "
            f"Peso: {self._peso:g} kg | Seguro: R$ {self.__seguro:.2f} | "
            f"Valor: R$ {self.ValorFrete():.2f}"
        )
