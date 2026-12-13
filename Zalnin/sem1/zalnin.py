import csv
import numpy as np
import matplotlib.pyplot as plt

# Исходные данные и константы
e = 1.6e-19 # Кл - Заряд электрона
h = 6.63e-34 # Дж*с - Постоянная Планка
m = 9.11e-31 # кг - Масса электрона
k = 1.38e-23 # Дж*К^-1 - Постоянная Больцмана
alpha = 10 # Коэффициент
a1 = 2 # нм - Толщина перехода
S = 1e-7 # м^2 - Площадь перехода
T = 300 # К - Температура в градусах Кельвина
n = 8e25 # M^-3 - Концентрация электронов и дырок
Eg = 0.67 # ЭВ - Энергия запрещенной зоны
a2 = 1.9e-9 # м - Ширина барьера

def find_by_key(filename, key):
    with open(filename, 'r', encoding="utf-8") as file:
        reader=csv.reader(file)
        header=next(reader)
        for row in reader:
            if row[0]==key:
                return row[1:]
        return None
        

var = input()
list = find_by_key("./variants.csv", var)
n=float(list[0])
Eg=float(list[1])
a2=float(list[2])

# Расчёт
# Разность Ef и Ec
Ef_Ec = ((h / np.pi / 2) ** 2 * (3 * n * (np.pi ** 2)) ** (2 / 3)) / 2 / m
# Разность Ef и Em
Ef_Em = 1.1 * k * T
# Umax и Umin в Вольтах
Umax = alpha * Ef_Em / e
Umin = alpha * Ef_Ec / e
# Энергия частицы E в Джоулях
E = Ef_Ec - Ef_Em
# Высота барьера U в Джоулях
U = 2 * Ef_Ec + Eg * 1.6e-19
# Коэффициент прохождения D
D0 = (16 * E / U) * (1 - E / U)
D = D0 * np.exp((-2 * a2) / (h / (2 * np.pi)) * np.sqrt(2 * m * (U -E)))
print(f"D = {D}")
# Ток в максимальной точке ВАХ Imax в Амперах
Imax = e * S * n * D * np.sqrt(E / 2 / m)
print(f"Imax = {Imax} А")
# Зададим изменение ширины барьера от 1.6 нм до 2 нм с шагом 0.02 нм
a2 = np.arange(1.6e-9, 2.02e-9, 0.02e-9)

# Начертим график зависимости коэффициента прохождения от ширины барьера
D = D0 * np.exp((-2 * a2) / (h / (2 * np.pi)) * np.sqrt(2 * m * (U -E)))
plt.subplot(2, 1, 1)
plt.plot(a2, D)
plt.xlabel('Ширина барьера, М')
plt.ylabel('Коэффициент прохождения')
# Нарисуем график зависимости тока от ширины барьера
I = e * S * n * D * np.sqrt(E / 2 / m)
plt.subplot(2, 1, 2)
plt.plot(a2, I)
plt.xlabel('Ширина барьера, М')
plt.ylabel(r'$I_{\text{max}}$, A')
# Отобразим графики в отдельном окне
plt.savefig('plot.png')
