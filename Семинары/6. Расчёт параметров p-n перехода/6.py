# Программа расчёта основных параметров p-n перехода
# Модифицировано: данные берутся из variants.csv по номеру варианта

import numpy as np
import matplotlib.pyplot as plt
import pandas as pd

# ===== Чтение данных из файла по номеру варианта =====
# Задаём имена столбцов (по порядку следования в CSV)
columns = ['№', 'Material', 'Na', 'Nd', 'Something', 'Uobr', 'ni', 'ep', 'mp', 'mn']

try:
    # Читаем файл, пропуская первую строку с исходными заголовками ("№,,,,,,,,")
    df = pd.read_csv('variants.csv', names=columns, skiprows=1)
except FileNotFoundError:
    print("Ошибка: файл 'variants.csv' не найден в текущей директории.")
    exit(1)

# Запрашиваем номер варианта
while True:
    try:
        var_num = int(input("Введите номер варианта (целое число от 1 до 30): "))
        break
    except ValueError:
        print("Пожалуйста, введите целое число.")

# Ищем строку с нужным номером
row = df[df['№'] == var_num]
if row.empty:
    print(f"Вариант с номером {var_num} не найден в таблице.")
    exit(1)

# Извлекаем значения (берём первую строку, если номер уникален)
Na = float(row['Na'].values[0])        # м⁻³
Nd = float(row['Nd'].values[0])        # м⁻³
Uobr = float(row['Uobr'].values[0])    # В (обратное напряжение)
ni = float(row['ni'].values[0])        # м⁻³
ep = float(row['ep'].values[0])        # относительная диэлектрическая проницаемость
mp = float(row['mp'].values[0])        # см²/(В·с)
mn = float(row['mn'].values[0])        # см²/(В·с)
material = row['Material'].values[0]

print(f"\nВыбран вариант {var_num}: материал {material}")
print(f"Na = {Na:.2e} м⁻³, Nd = {Nd:.2e} м⁻³, Uобр = {Uobr} В, ni = {ni:.2e} м⁻³")
print(f"ε = {ep}, μp = {mp} см²/В·с, μn = {mn} см²/В·с\n")

# ===== Исходные константы (не зависят от варианта) =====
S = 4e-6          # м² - площадь перехода
T = 300           # K - температура
q = 1.6e-19       # Кл - заряд электрона
k = 1.38e-23      # Дж/К - постоянная Больцмана
ep0 = 8.8541878128e-12   # Ф/м - диэлектрическая постоянная
Lp = 1e-3         # м - диффузионная длина дырок
Ln = 1e-3         # м - диффузионная длина электронов

# ===== Расчёты (без изменений) =====
Uk = (k * T / q) * np.log(((Na * Nd) / ni) / ni)   # В - контактная разность потенциалов
print(f"Uk = {Uk} В\n")

# Ширина p-n перехода при 300 К без внешнего напряжения
d = np.sqrt((2 * ep * ep0 * Uk * (Na + Nd)) / (q * Na * Nd))
dp = d * Nd / (Na + Nd)      # ширина n-области
dn = d * Na / (Na + Nd)      # ширина p-области
dp_max = dp
dn_max = dn

# Таблица значений
data = {
    "Величины": ['d', 'dp', 'dn', 'dp+dn'],
    "Значения": [d, dp, dn, dp + dn]
}
df_table = pd.DataFrame(data)
print(df_table)

# График изменения напряженности поля
# p-область
Ep = -(q * Na * dn_max / ep) / ep0   # максимальная напряжённость
step_dn = dn_max / 20
dn_vals = np.arange(0, dn_max + step_dn, step_dn)
Ep_vals = -(q * Na * dn_vals / ep) / ep0
plt.plot(dn_vals, Ep_vals, label='p-область')

# n-область
step_dp = dp_max / 20
dp_vals = np.arange(0, -dp_max - step_dp, -step_dp)
En_vals = -(q * Nd * dp_vals / ep) / ep0
plt.plot(dp_vals, En_vals, label='n-область')

plt.title('Изменение напряжённости поля Е на p-n переходе')
plt.xlabel('Координата, м (справа от 0 – n-область)')
plt.ylabel('Напряжённость Е, В/м')
plt.grid(True)
plt.legend()
plt.show()

# Барьерная ёмкость
Uobr0 = 0
Cbar0 = S * np.sqrt((q * ep * ep0 * Na * Nd) / (2 * (Uk - Uobr0) * (Na + Nd)))
Cbar_Uobr = S * np.sqrt((q * ep * ep0 * Na * Nd) / (2 * (Uk - Uobr) * (Na + Nd)))
delta_Cbar = Cbar0 - Cbar_Uobr

# График зависимости ёмкости от обратного напряжения
Uobr_range = np.arange(0, Uobr - 1, -1)   # от 0 до заданного Uobr с шагом -1
Cbar_vals = S * np.sqrt((q * ep * ep0 * Na * Nd) / (2 * (Uk - Uobr_range) * (Na + Nd)))
plt.plot(Uobr_range, Cbar_vals)
plt.title(r'Барьерная ёмкость $C_{\text{бар}}$ p-n перехода')
plt.xlabel(r'Обратное напряжение $U_{\text{обр}}$, В')
plt.ylabel(r'Емкость $C_{\text{бар}}$, Ф')
plt.grid(True)
plt.show()

# Плотность обратного тока насыщения
Dp = (k * T * mp / q) / 10000   # перевод подвижности из см²/В·с в м²/В·с
Dn = (k * T * mn / q) / 10000
I0 = q * S * ((Dp / Lp) * Nd + (Dn / Ln) * Na)   # А
print(f"\nПлотность обратного тока насыщения: {I0:.3e} А")

# Дополнительные выводы
print(f"Максимальная напряжённость Ep = {Ep:.3e} В/м")
print(f"Максимальная напряжённость En = {-(q * Nd * dp_max / ep) / ep0:.3e} В/м")
print(f"Cбар(0) = {Cbar0:.3e} Ф")
print(f"Cбар(Uобр={Uobr}) = {Cbar_Uobr:.3e} Ф")
print(f"ΔCбар = {delta_Cbar:.3e} Ф")
print(f"Dp = {Dp:.3e} м²/с")
print(f"Dn = {Dn:.3e} м²/с")