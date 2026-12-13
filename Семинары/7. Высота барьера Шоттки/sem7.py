import math
import matplotlib.pyplot as plt
import csv
import numpy as np

def find_by_key(filename, key):
    with open(filename, 'r', encoding="utf-8") as file:
        reader=csv.reader(file)
        header=next(reader)
        for row in reader:
            if row[0]==key:
                return row[1:]
        return None

# Температура
var = input()
list = find_by_key("./variants.csv", var)
list = [int(x) for x in list]
T = list[0]

# Исходные данные и константы
semiconductors_list = [
    {"num":0, "material": "Si", "Eg": 1.12, "chi": 4.05, "rho": 4.5, "mu_n": 1500, "n_i": 1.6e10},
    {"num":1, "material": "Ge", "Eg": 0.61, "chi": 4.0, "rho": 1.0, "mu_n": 3900, "n_i": 2.5e13},
    {"num":2, "material": "GaAs", "Eg": 1.43, "chi": 4.07, "rho": 2.5e-3, "mu_n": 8500, "n_i": 1.1e7},
    {"num":3, "material": "InSb", "Eg": 0.18, "chi": 4.6, "rho": 5e-3, "mu_n": 78000, "n_i": 2e16}
]

metals_list = [
    {"num":0, "material": "Al", "F": 4.1},
    {"num":1, "material": "Cu", "F": 4.4},
    {"num":2, "material": "Au", "F": 5.0},
    {"num":3, "material": "Pt", "F": 5.3}
]

k = 8.6173303e-5 # эВ/К
q = 1.6e-19 # Кл

results = [[0, 0, 0, 0] for _ in range(4)]

# Словари для хранения данных для графиков
work_functions = [metal["F"] for metal in metals_list]  # Работы выхода металлов
semiconductor_data = {}  # Для хранения результатов по каждому полупроводнику

for element in semiconductors_list:
    ND = 1 / (q * element["mu_n"] * element["rho"])  # см^-3
    Fi_0 = k * T * math.log(ND / element["n_i"])
    
    # Сохраняем результаты для этого полупроводника
    semiconductor_results = []
    
    for elem in metals_list:
        Delta_Fi = elem["F"] - element["chi"] - element["Eg"] / 2 + Fi_0
        results[elem["num"]][element["num"]] = Delta_Fi
        semiconductor_results.append(Delta_Fi)
    
    semiconductor_data[element["material"]] = semiconductor_results

# Вывод результатов в консоль
print(f"Результаты при T = {T} K:")
print("=" * 50)

for elem in semiconductors_list:
    print(f"\n{elem['material']}:")
    for i, element in enumerate(metals_list):
        print(f"  {element['material']} (F={element['F']} эВ): {results[element['num']][elem['num']]:.4f} эВ")

# ============================================
# ПОСТРОЕНИЕ ТОЧЕЧНОГО ГРАФИКА
# ============================================

plt.figure(figsize=(12, 8))

# Определяем цвета для разных полупроводников
colors = ['blue', 'green', 'red', 'purple']
markers = ['o', 's', '^', 'D']  # Разные маркеры для наглядности

# Построение точек для каждого полупроводника
for idx, (semiconductor, values) in enumerate(semiconductor_data.items()):
    plt.scatter(work_functions, values, 
                color=colors[idx], 
                marker=markers[idx],
                s=100,  # размер точек
                label=semiconductor,
                alpha=0.7,
                edgecolors='black',
                linewidth=1)

    # Добавляем подписи к точкам (названия металлов)
    for i, (wf, val) in enumerate(zip(work_functions, values)):
        plt.annotate(metals_list[i]['material'], 
                    (wf, val),
                    xytext=(5, 5), 
                    textcoords='offset points',
                    fontsize=9,
                    fontweight='bold')

# Настройка графика
plt.xlabel('Работа выхода металла (эВ)', fontsize=12, fontweight='bold')
plt.ylabel('Контактная разность потенциалов (эВ)', fontsize=12, fontweight='bold')
plt.title(f'Зависимость контактной разности потенциалов от работы выхода металла\nT = {T} K', 
          fontsize=14, fontweight='bold')
plt.grid(True, linestyle='--', alpha=0.7)
plt.legend(loc='best', fontsize=10)

# Добавляем горизонтальную линию на уровне y=0 для наглядности
plt.axhline(y=0, color='gray', linestyle='-', linewidth=0.5, alpha=0.5)

# Настройка пределов осей для лучшей визуализации
all_values = [val for values in semiconductor_data.values() for val in values]
y_min, y_max = min(all_values), max(all_values)
y_range = y_max - y_min
plt.ylim(y_min - 0.1*y_range, y_max + 0.1*y_range)

plt.xlim(4.0, 5.4)  # Работа выхода металлов от 4.0 до 5.4 эВ

plt.tight_layout()
plt.show()

# ============================================
# ДОПОЛНИТЕЛЬНО: Отдельные графики для каждого полупроводника
# ============================================

fig, axes = plt.subplots(2, 2, figsize=(14, 10))
axes = axes.flatten()

for idx, (semiconductor, values) in enumerate(semiconductor_data.items()):
    ax = axes[idx]
    
    # Точки
    ax.scatter(work_functions, values, 
               color=colors[idx], 
               marker=markers[idx],
               s=150,
               edgecolors='black',
               linewidth=1.5,
               zorder=5)
    
    # Подписи к точкам
    for i, (wf, val) in enumerate(zip(work_functions, values)):
        ax.annotate(metals_list[i]['material'], 
                   (wf, val),
                   xytext=(5, 5), 
                   textcoords='offset points',
                   fontsize=10)
    
    # Линия тренда (для наглядности)
    z = np.polyfit(work_functions, values, 1)
    p = np.poly1d(z)
    ax.plot(work_functions, p(work_functions), 
            color=colors[idx], 
            linestyle='--', 
            alpha=0.5,
            label=f'Тренд: {z[0]:.2f}·F + {z[1]:.2f}')
    
    ax.set_xlabel('Работа выхода (эВ)', fontsize=10)
    ax.set_ylabel('Δφ (эВ)', fontsize=10)
    ax.set_title(f'{semiconductor} при T = {T} K', fontsize=12, fontweight='bold')
    ax.grid(True, linestyle='--', alpha=0.5)
    ax.axhline(y=0, color='gray', linestyle='-', linewidth=0.5, alpha=0.3)
    ax.set_xlim(4.0, 5.4)
    ax.legend(loc='best', fontsize=8)

plt.tight_layout()
plt.savefig("plot.png")




