import csv
import matplotlib.pyplot as plt
import os

# Константы
T = 300                     # K
k = 1.38e-23                # Дж/К
q = 1.6e-19                  # Кл

# Подвижности материалов (см^2/(В·с)) – остаются неизменными
mobilities = {
    'Si': 1000,
    'Ge': 4000,
    'GaAs': 7000,
    'InSb': 77000
}

# Цвета для графика
colors = {'Si': 'blue', 'Ge': 'green', 'GaAs': 'red', 'InSb': 'purple'}

def load_variant_data(variant_number):
    """
    Считывает файл variants.csv и возвращает словарь с данными для указанного варианта.
    Ожидается, что файл находится в той же директории.
    """
    filename = 'variants.csv'
    if not os.path.exists(filename):
        raise FileNotFoundError(f"Файл {filename} не найден в текущей директории.")

    data = {mat: {} for mat in mobilities.keys()}
    found = False

    with open(filename, mode='r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            if int(row['variant']) == variant_number:
                found = True
                mat = row['semiconductor']
                if mat not in data:
                    continue  # на случай, если в CSV есть неизвестные материалы
                data[mat]['nx1'] = float(row['nx1_cm3'])
                data[mat]['nx2'] = float(row['nx2_cm3'])
                data[mat]['delta_x'] = float(row['delta_x_cm'])

    if not found:
        raise ValueError(f"Вариант {variant_number} не найден в файле.")

    # Проверка, что все четыре материала присутствуют
    missing = [mat for mat in mobilities if not data[mat]]
    if missing:
        raise ValueError(f"Для варианта {variant_number} отсутствуют данные по материалам: {missing}")

    return data

def print_results_table(results):
    """Красивый вывод таблицы результатов в консоль."""
    header = (f"{'Материал':<8} | {'nx1, см⁻³':>12} | {'nx2, см⁻³':>12} | {'Δx, см':>10} | "
              f"{'Δn, см⁻³':>12} | {'Dn, м²/с':>12} | {'jn, А/м²':>12}")
    separator = '-' * len(header)
    print(separator)
    print(header)
    print(separator)
    for r in results:
        print(f"{r['material']:<8} | {r['nx1']:>12.3e} | {r['nx2']:>12.3e} | {r['delta_x']:>10.3e} | "
              f"{r['delta_n']:>12.3e} | {r['Dn']:>12.3e} | {r['jn']:>12.3e}")
    print(separator)

def save_results_to_csv(results, variant_number):
    """Сохраняет таблицу результатов в CSV-файл."""
    filename = f"results_variant_{variant_number}.csv"
    with open(filename, mode='w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['Материал', 'nx1, см⁻³', 'nx2, см⁻³', 'Δx, см', 'Δn, см⁻³', 'Dn, м²/с', 'jn, А/м²'])
        for r in results:
            writer.writerow([r['material'], r['nx1'], r['nx2'], r['delta_x'],
                             r['delta_n'], r['Dn'], r['jn']])
    print(f"\nРезультаты сохранены в файл: {filename}")

def main():
    # Запрашиваем номер варианта
    try:
        variant = int(input("Введите номер варианта: "))
    except ValueError:
        print("Ошибка: номер варианта должен быть целым числом.")
        return

    # Загружаем данные из CSV
    try:
        var_data = load_variant_data(variant)
    except Exception as e:
        print(f"Ошибка при загрузке данных: {e}")
        return

    # Списки для накопления данных для графика
    dn_list = []
    jn_list = []
    material_list = []
    results = []          # для таблицы

    # Расчёт для каждого материала
    for material in ['Si', 'Ge', 'GaAs', 'InSb']:
        Mn = mobilities[material]
        n1 = var_data[material]['nx1']
        n2 = var_data[material]['nx2']
        dx = var_data[material]['delta_x']

        delta_n = n1 - n2                         # см⁻³

        Dn = k * T * Mn / q / 10000                # м²/с
        jn = q * Dn * delta_n / 10000 / dx / 100   # А/м²

        # Вывод в консоль (как в исходном коде)
        print(f"\nDn({material}) = {Dn:.3e} м²/с")
        print(f"jn({material}) = {jn:.3e} А/м²")

        # Сохраняем для графика
        dn_list.append(Dn)
        jn_list.append(jn)
        material_list.append(material)

        # Сохраняем для таблицы
        results.append({
            'material': material,
            'nx1': n1,
            'nx2': n2,
            'delta_x': dx,
            'delta_n': delta_n,
            'Dn': Dn,
            'jn': jn
        })

    # Вывод общей таблицы
    print("\n" + "="*60)
    print("Сводная таблица результатов")
    print_results_table(results)

    # Предложение сохранить в файл
    save_choice = input("\nСохранить результаты в CSV-файл? (д/н): ").strip().lower()
    if save_choice in ('д', 'да', 'y', 'yes'):
        save_results_to_csv(results, variant)

    # Построение точечной диаграммы
    plt.figure(figsize=(10, 8))

    # Наносим точки и подписи
    for i, material in enumerate(material_list):
        plt.scatter(dn_list[i], jn_list[i],
                    color=colors.get(material, 'black'),
                    s=100, label=material if material not in plt.gca().get_legend_handles_labels()[1] else "")
        plt.annotate(material,
                     (dn_list[i], jn_list[i]),
                     xytext=(5, 5), textcoords='offset points',
                     fontsize=10, bbox=dict(boxstyle='round,pad=0.3', facecolor='white', alpha=0.8))

    # Оформление
    plt.xlabel('Коэффициент диффузии Dn (м²/с)', fontsize=12)
    plt.ylabel('Плотность диффузионного тока jn (A/м²)', fontsize=12)
    plt.title(f'Зависимость jn от Dn для различных полупроводников n-типа (вариант {variant})', fontsize=14)
    plt.grid(True, alpha=0.3)

    # Легенда (уникальные материалы)
    handles = [plt.Line2D([0], [0], marker='o', color='w', markerfacecolor=colors[mat], markersize=10, label=mat)
               for mat in set(material_list)]
    plt.legend(handles=handles, loc='best')

    plt.tight_layout()
    plt.show()

if __name__ == "__main__":
    main()