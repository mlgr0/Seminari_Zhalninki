# Программа рассчёта тунельного диода
# Модифицировано: чтение данных из variants.csv по номеру варианта

import csv
import numpy as np
import matplotlib.pyplot as plt

# --- Чтение данных из CSV ---
def get_variant_data(variant_number):
    """
    Считывает файл variants.csv и возвращает кортеж (n, Eg, a2)
    для заданного номера варианта.
    """
    with open('variants.csv', mode='r', encoding='utf-8') as file:
        reader = csv.reader(file, delimiter=',')
        next(reader)  # пропускаем заголовок
        for row in reader:
            if not row:  # пропускаем пустые строки
                continue
            # В столбцах: номер варианта, n, Eg, a2
            var_num = int(row[0].strip())
            if var_num == variant_number:
                n = float(row[1].strip())   # концентрация, м⁻³
                Eg = float(row[2].strip())  # ширина запрещённой зоны, эВ
                a2 = float(row[3].strip())  # ширина барьера, м
                return n, Eg, a2
    # Если вариант не найден
    raise ValueError(f"Вариант {variant_number} не найден в файле variants.csv")

# Запрос номера варианта у пользователя
try:
    var = int(input("Введите номер варианта (1-28): "))
    n, Eg, a2 = get_variant_data(var)
except ValueError as e:
    print(f"Ошибка: {e}")
    exit(1)
except FileNotFoundError:
    print("Файл variants.csv не найден в текущей директории.")
    exit(1)

# --- Исходные данные и константы (неизменная часть) ---
e = 1.6e-19       # Кл – заряд электрона
h = 6.63e-34      # Дж·с – постоянная Планка
m = 9.11e-31      # кг – масса электрона
k = 1.38e-23      # Дж·К⁻¹ – постоянная Больцмана
alpha = 10        # коэффициент
a1 = 2            # нм – толщина перехода (не используется в расчётах)
S = 1e-7          # м² – площадь перехода
T = 300           # К – температура

# --- Расчёт ---
# Разность Ef и Ec
Ef_Ec = ((h / np.pi / 2) ** 2 * (3 * np.pi ** 2 * n) ** (2 / 3)) / 2 / m
# Разность Ef и Em
Ef_Em = 1.1 * k * T
# Umax и Umin в вольтах
Umax = alpha * Ef_Em / e
Umin = alpha * Ef_Ec / e
# Энергия частицы E в джоулях
E = Ef_Ec - Ef_Em
# Высота барьера U в джоулях
U = 2 * Ef_Ec + Eg * 1.6e-19
# Коэффициент прохождения D для заданной ширины барьера a2
D0 = (16 * E / U) * (1 - E / U)
D = D0 * np.exp((-2 * a2) / (h / (2 * np.pi)) * np.sqrt(2 * m * (U - E)))
print(f"D = {D}")

# Ток в максимальной точке ВАХ Imax в амперах
Imax = e * S * n * D * np.sqrt(E / 2 / m)
print(f"Imax = {Imax} А")

# --- Построение графиков зависимости от ширины барьера ---
# Создаём массив значений ширины барьера от 1.6 нм до 2 нм с шагом 0.02 нм
a2_range = np.arange(1.6e-9, 2.02e-9, 0.02e-9)

# График коэффициента прохождения
D_range = D0 * np.exp((-2 * a2_range) / (h / (2 * np.pi)) * np.sqrt(2 * m * (U - E)))
plt.subplot(2, 1, 1)
plt.plot(a2_range, D_range)
plt.xlabel('Ширина барьера, м')
plt.ylabel('Коэффициент прохождения')

# График тока
I_range = e * S * n * D_range * np.sqrt(E / 2 / m)
plt.subplot(2, 1, 2)
plt.plot(a2_range, I_range)
plt.xlabel('Ширина барьера, м')
plt.ylabel(r'$I_{\text{max}}$, А')

plt.show()