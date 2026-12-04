import math


class Retangulo:
    def __init__(self, b: float, h: float):
        self.__b = float(b)
        self.__h = float(h)

    def GetBase(self) -> float:
        return self.__b

    def GetAltura(self) -> float:
        return self.__h

    def CalcArea(self) -> float:
        return self.__b * self.__h

    def CalcDiagonal(self) -> float:
        return math.sqrt(self.__b ** 2 + self.__h ** 2)

    def ToString(self) -> str:
        return (
            f"Retângulo | Base: {self.__b:g} | Altura: {self.__h:g} | "
            f"Área: {self.CalcArea():.2f} | Diagonal: {self.CalcDiagonal():.2f}"
        )

    def __str__(self):
        return self.ToString()


class Quadrado(Retangulo):
    def __init__(self, lado: float):
        super().__init__(lado, lado)

    def ToString(self) -> str:
        return (
            f"Quadrado | Lado: {self.GetBase():g} | "
            f"Área: {self.CalcArea():.2f} | Diagonal: {self.CalcDiagonal():.2f}"
        )
