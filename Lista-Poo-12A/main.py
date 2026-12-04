from retangulo import Retangulo, Quadrado
from frete import Frete, FreteExpresso
from figura3d import Esfera, Cubo


def main():
    print("=== 1. Retângulos e quadrados ===")
    figuras_planas = [Retangulo(5, 3), Quadrado(4)]
    for figura in figuras_planas:
        print(figura.ToString())

    print("\n=== 2. Cálculo de frete ===")
    fretes = [Frete(100, 20), FreteExpresso(100, 20, 500)]
    for frete in fretes:
        print(frete.ToString())

    print("\n=== 3. Figuras 3D ===")
    figuras_3d = [Esfera(3), Cubo(4)]
    for figura in figuras_3d:
        print(figura)


if __name__ == "__main__":
    main()
