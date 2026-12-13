import csv
import matplotlib.pyplot as plt
import numpy as np
import os

# Константа
q = 1.6e-19  # Кл - заряд электрона

# Функции расчёта (без изменений)
def sigmaCount(n, Mn, Mp):
    return q * n * (Mn + Mp)

def rhoCount(sigma):
    return 1 / sigma if sigma != 0 else float('inf')

def main():
    # Запрос номера варианта
    try:
        variant = int(input("Введите номер варианта: "))
    except ValueError:
        print("Ошибка: номер варианта должен быть целым числом.")
        return

    filename = "variants.csv"
    if not os.path.exists(filename):
        print(f"Файл {filename} не найден в текущей директории.")
        return

    # Считываем данные из CSV
    data_by_material = []  # список кортежей (материал, T1, Mn1, Mp1, n1, T2, Mn2, Mp2, n2)
    with open(filename, mode='r', encoding='utf-8') as f:
        reader = csv.reader(f, delimiter=',')
        header = next(reader)  # пропускаем заголовок
        for row in reader:
            if not row:
                continue
            try:
                row_variant = int(row[0].strip())
            except ValueError:
                continue
            if row_variant == variant:
                material = row[1].strip()
                T1 = float(row[2].strip())
                Mn1 = float(row[3].strip())
                Mp1 = float(row[4].strip())
                n1 = float(row[5].strip().replace(',', ''))  # на случай, если запятая как разделитель тысяч (в файле её нет)
                T2 = float(row[6].strip())
                Mn2 = float(row[7].strip())
                Mp2 = float(row[8].strip())
                n2 = float(row[9].strip().replace(',', ''))
                data_by_material.append((material, T1, Mn1, Mp1, n1, T2, Mn2, Mp2, n2))

    if not data_by_material:
        print(f"Вариант {variant} не найден в файле.")
        return

    # Списки для хранения данных графика
    temperatures = []
    resistivities = []
    labels = []

    # Словарь для накопления результатов (для вывода таблицы)
    results = []

    print("\n" + "="*70)
    print(f"РЕЗУЛЬТАТЫ РАСЧЁТА ДЛЯ ВАРИАНТА {variant}")
    print("="*70)

    # Обрабатываем каждый материал
    for (material, T1, Mn1, Mp1, n1, T2, Mn2, Mp2, n2) in data_by_material:
        # Расчёт при T1
        sigma1 = sigmaCount(n1, Mn1, Mp1)
        rho1 = rhoCount(sigma1)
        # Расчёт при T2
        sigma2 = sigmaCount(n2, Mn2, Mp2)
        rho2 = rhoCount(sigma2)

        # Сохраняем для графика
        temperatures.extend([T1, T2])
        resistivities.extend([rho1, rho2])
        labels.extend([material, material])

        # Сохраняем в таблицу результатов
        results.append({
            'Материал': material,
            'T1, K': T1,
            'σ1, См/см': sigma1,
            'ρ1, Ом·см': rho1,
            'T2, K': T2,
            'σ2, См/см': sigma2,
            'ρ2, Ом·см': rho2
        })

        # Вывод на экран построчно
        print(f"\n{material}:")
        print(f"  {T1} K: σ = {sigma1:.6e} См/см, ρ = {rho1:.6e} Ом·см")
        print(f"  {T2} K: σ = {sigma2:.6e} См/см, ρ = {rho2:.6e} Ом·см")

    # Вывод сводной таблицы
    print("\n" + "-"*70)
    print("СВОДНАЯ ТАБЛИЦА")
    print("-"*70)
    header = f"{'Материал':<8} | {'T1, K':<6} | {'σ1, См/см':<15} | {'ρ1, Ом·см':<15} | {'T2, K':<6} | {'σ2, См/см':<15} | {'ρ2, Ом·см':<15}"
    print(header)
    print("-"*70)
    for r in results:
        line = (f"{r['Материал']:<8} | {r['T1, K']:<6} | {r['σ1, См/см']:<15.6e} | {r['ρ1, Ом·см']:<15.6e} | "
                f"{r['T2, K']:<6} | {r['σ2, См/см']:<15.6e} | {r['ρ2, Ом·см']:<15.6e}")
        print(line)
    print("="*70)

    # Построение графика
    plt.figure(figsize=(12, 8))

    # Цвета для материалов
    colors = {'Si': 'blue', 'Ge': 'green', 'GaAs': 'red', 'InSb': 'purple'}

    for i in range(len(temperatures)):
        material = labels[i]
        color = colors.get(material, 'black')
        plt.scatter(temperatures[i], resistivities[i], color=color, s=100, zorder=5)
        plt.annotate(f'{material}',
                     (temperatures[i], resistivities[i]),
                     xytext=(5, 5), textcoords='offset points',
                     fontsize=10, fontweight='bold',
                     bbox=dict(boxstyle='round,pad=0.3', facecolor='white', alpha=0.8))

    plt.xlabel('Температура (K)', fontsize=12)
    plt.ylabel('Удельное сопротивление (Ом·см)', fontsize=12)
    plt.title(f'Зависимость удельного сопротивления полупроводников от температуры (вариант {variant})', fontsize=14)
    plt.yscale('log')
    plt.grid(True, which='both', alpha=0.3)

    # Легенда
    from matplotlib.lines import Line2D
    legend_elements = [Line2D([0], [0], marker='o', color='w', markerfacecolor=color,
                              label=material, markersize=10)
                       for material, color in colors.items() if material in labels]
    plt.legend(handles=legend_elements, loc='best')

    plt.tight_layout()
    plt.show()

    # Сохранение таблицы в CSV
    save_table = input("\nСохранить таблицу результатов в файл? (y/n): ").strip().lower()
    if save_table == 'y':
        csv_filename = f"results_variant_{variant}.csv"
        with open(csv_filename, mode='w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f, delimiter=';')
            writer.writerow(['Материал', 'T1, K', 'σ1, См/см', 'ρ1, Ом·см', 'T2, K', 'σ2, См/см', 'ρ2, Ом·см'])
            for r in results:
                writer.writerow([r['Материал'], r['T1, K'], r['σ1, См/см'], r['ρ1, Ом·см'],
                                 r['T2, K'], r['σ2, См/см'], r['ρ2, Ом·см']])
        print(f"Таблица сохранена в файл {csv_filename}")

    # Сохранение графика
    save_plot = input("Сохранить график в PNG? (y/n): ").strip().lower()
    if save_plot == 'y':
        plot_filename = f"plot_variant_{variant}.png"
        plt.savefig(plot_filename, dpi=300, bbox_inches='tight')
        print(f"График сохранён в файл {plot_filename}")

    print("\nДля печати вы можете открыть сохранённые файлы и отправить их на принтер.")

if __name__ == "__main__":
    main()