# Программа расчета собственной концентрации свободных носителей заряда в кремнии Si,
# германии Ge, арсениде галлия GaAs и антимониде индия InSb при различных температурах.
# Модифицированная версия: диапазоны температур для графиков берутся из файла variants.csv
# в соответствии с выбранным вариантом.

# Импортируем библиотеки
import numpy as np
import matplotlib.pyplot as plt
import pandas as pd

# Константы
m0 = 9.1e-31  # кг - Масса покоя электрона
k = 1.38e-23  # Дж/К - Постоянная Больцмана
h = 6.63e-34  # Дж*с - Постоянная Планка

# Функции расчёта (без изменений)
def calcValues(mz_e, mz_p, Eg0, a, T):
    """
    Расчёт величин Nc, Nv, Eg, n для заданной температуры T.
    Возвращает список [Nc, Nv, Eg, n].
    """
    Nc = 2 * (np.sqrt(((2 * np.pi * m0 * mz_e * k * T) / h ** 2) ** 3)) / 1e6
    Nv = 2 * (np.sqrt(((2 * np.pi * m0 * mz_p * k * T) / h ** 2) ** 3)) / 1e6
    Eg = Eg0 - a * T
    n = np.sqrt(Nc * Nv) * np.exp(-Eg * 1.6e-19 / (2 * k * T))
    return [Nc, Nv, Eg, n]

def concentrationCalc(mz_e, mz_p, Eg0, a, t):
    """
    Расчёт концентрации носителей для массива температур t.
    Возвращает массив концентраций.
    """
    y1 = 2 * (np.sqrt(((2 * np.pi * m0 * mz_e * k * t) / h ** 2) ** 3)) / 1e6
    y2 = 2 * (np.sqrt(((2 * np.pi * m0 * mz_p * k * t) / h ** 2) ** 3)) / 1e6
    y3 = Eg0 - a * t
    z = np.sqrt(y1 * y2) * np.exp(-y3 * 1.6e-19 / (2 * k * t))
    return z

# --- Чтение данных из variants.csv ---
try:
    # Файл содержит две строки заголовка. Используем вторую строку как имена столбцов.
    df = pd.read_csv('variants.csv', header=1, encoding='utf-8')
except FileNotFoundError:
    print("Ошибка: файл variants.csv не найден в текущей директории.")
    exit()

# Переименуем столбцы для удобства
df.columns = [
    'variant',          # № п/п
    'Si_min', 'Si_max', # Диапазон для Si
    'Ge_min', 'Ge_max', # Диапазон для Ge
    'GaAs_min', 'GaAs_max', # Диапазон для GaAs
    'InSb_min', 'InSb_max'  # Диапазон для InSb
]

# Запрос номера варианта у пользователя
try:
    var_num = int(input("Введите номер варианта: "))
except ValueError:
    print("Ошибка: необходимо ввести целое число.")
    exit()

# Поиск строки с заданным номером варианта
row = df[df['variant'] == var_num]
if row.empty:
    print(f"Вариант с номером {var_num} не найден в таблице.")
    exit()

# Извлекаем значения температур (преобразуем в int)
Si_min = int(row['Si_min'].iloc[0])
Si_max = int(row['Si_max'].iloc[0])
Ge_min = int(row['Ge_min'].iloc[0])
Ge_max = int(row['Ge_max'].iloc[0])
GaAs_min = int(row['GaAs_min'].iloc[0])
GaAs_max = int(row['GaAs_max'].iloc[0])
InSb_min = int(row['InSb_min'].iloc[0])
InSb_max = int(row['InSb_max'].iloc[0])

# --- Исходные данные и константы (без изменений) ---
T1 = 77          # К - Первая температура
T2 = 300         # К - Вторая температура
mz_eSi = 1.08    # Эффективная масса электрона для Si
mz_pSi = 0.56    # Эффективная масса дырки для Si
mz_eGe = 0.56    # Эффективная масса электрона для Ge
mz_pGe = 0.35    # Эффективная масса дырки для Ge
mz_eGaAs = 0.068 # Эффективная масса электрона для GaAs
mz_pGaAs = 0.45  # Эффективная масса дырки для GaAs
mz_eInSb = 0.013 # Эффективная масса электрона для InSb
mz_pInSb = 0.6   # Эффективная масса дырки для InSb
Eg0Si = 1.21     # эВ - Ширина запрещенной зоны Si при 0К
Eg0Ge = 0.8      # эВ - Ширина запрещенной зоны Ge при 0К
Eg0GaAs = 1.56   # эВ - Ширина запрещенной зоны GaAs при 0К
Eg0InSb = 0.23   # эВ - Ширина запрещенной зоны InSb при 0К
aSi = 2.4e-4     # эВ/К - Температурный коэффициент Si
aGe = 5.8e-4     # эВ/К - Температурный коэффициент Ge
aGaAs = 5.8e-4   # эВ/К - Температурный коэффициент GaAs
aInSb = 5.1e-4   # эВ/К - Температурный коэффициент InSb

# --- Расчёт и вывод значений для T1 в формате таблицы ---
data_T1 = {
    'Величина': ["Nc", "Nv", "Eg", "n"],
    'Si': calcValues(mz_eSi, mz_pSi, Eg0Si, aSi, T1),
    'Ge': calcValues(mz_eGe, mz_pGe, Eg0Ge, aGe, T1),
    'GaAs': calcValues(mz_eGaAs, mz_pGaAs, Eg0GaAs, aGaAs, T1),
    'InSb': calcValues(mz_eInSb, mz_pInSb, Eg0InSb, aInSb, T1)
}
df_T1 = pd.DataFrame(data_T1)
print(f"\nT = {T1} K")
print(df_T1.to_string(index=False))

print()

# --- Расчёт и вывод значений для T2 в формате таблицы ---
data_T2 = {
    'Величина': ["Nc", "Nv", "Eg", "n"],
    'Si': calcValues(mz_eSi, mz_pSi, Eg0Si, aSi, T2),
    'Ge': calcValues(mz_eGe, mz_pGe, Eg0Ge, aGe, T2),
    'GaAs': calcValues(mz_eGaAs, mz_pGaAs, Eg0GaAs, aGaAs, T2),
    'InSb': calcValues(mz_eInSb, mz_pInSb, Eg0InSb, aInSb, T2)
}
df_T2 = pd.DataFrame(data_T2)
print(f"T = {T2} K")
print(df_T2.to_string(index=False))

# --- Построение графиков в диапазонах, соответствующих варианту ---
# Создаём массивы температур с шагом 1 К от min до max включительно
t_Si = np.arange(Si_min, Si_max + 1, 1)
t_Ge = np.arange(Ge_min, Ge_max + 1, 1)
t_GaAs = np.arange(GaAs_min, GaAs_max + 1, 1)
t_InSb = np.arange(InSb_min, InSb_max + 1, 1)

# Вычисляем концентрации для каждого материала
zSi = concentrationCalc(mz_eSi, mz_pSi, Eg0Si, aSi, t_Si)
zGe = concentrationCalc(mz_eGe, mz_pGe, Eg0Ge, aGe, t_Ge)
zGaAs = concentrationCalc(mz_eGaAs, mz_pGaAs, Eg0GaAs, aGaAs, t_GaAs)
zInSb = concentrationCalc(mz_eInSb, mz_pInSb, Eg0InSb, aInSb, t_InSb)

# Создаём фигуру с 4 подграфиками
plt.figure(figsize=(10, 8))

plt.subplot(2, 2, 1)
plt.plot(t_Si, zSi)
plt.xlabel('Температура, К')
plt.ylabel('Концентрация, $см^{-3}$')
plt.title(f'Si (диапазон {Si_min}-{Si_max} K)')
plt.grid(True)

plt.subplot(2, 2, 2)
plt.plot(t_Ge, zGe)
plt.xlabel('Температура, К')
plt.ylabel('Концентрация, $см^{-3}$')
plt.title(f'Ge (диапазон {Ge_min}-{Ge_max} K)')
plt.grid(True)

plt.subplot(2, 2, 3)
plt.plot(t_GaAs, zGaAs)
plt.xlabel('Температура, К')
plt.ylabel('Концентрация, $см^{-3}$')
plt.title(f'GaAs (диапазон {GaAs_min}-{GaAs_max} K)')
plt.grid(True)

plt.subplot(2, 2, 4)
plt.plot(t_InSb, zInSb)
plt.xlabel('Температура, К')
plt.ylabel('Концентрация, $см^{-3}$')
plt.title(f'InSb (диапазон {InSb_min}-{InSb_max} K)')
plt.grid(True)

plt.tight_layout()
plt.show()