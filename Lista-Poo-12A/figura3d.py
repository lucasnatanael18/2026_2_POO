from abc import ABC, abstractmethod
import math


class Figura3D(ABC):
    @abstractmethod
    def GetVolume(self) -> float:
        """Retorna o volume da figura tridimensional."""
        raise NotImplementedError


class Esfera(Figura3D):
    def __init__(self, raio: float):
        self.__raio = float(raio)

    def GetVolume(self) -> float:
        return (4 / 3) * math.pi * self.__raio ** 3

    def __str__(self):
        return f"Esfera | Raio: {self.__raio:g} | Volume: {self.GetVolume():.2f}"


class Cubo(Figura3D):
    def __init__(self, lado: float):
        self.__lado = float(lado)

    def GetVolume(self) -> float:
        return self.__lado ** 3

    def __str__(self):
        return f"Cubo | Lado: {self.__lado:g} | Volume: {self.GetVolume():.2f}"
