import pulp
from itertools import product
import time
import json
from datetime import datetime

def solve_apartment_problem():
    """
    Решает задачу оптимизации распределения квартир по этажам и типам домов
    Возвращает несколько лучших решений
    """
    # Целевые значения (правые части уравнений 6-14)
    targets = {
        'a': 290,   # студии
        'b1': 387,  # 1-комнатные тип 1
        'b2': 193,  # 1-комнатные тип 2
        'b3': 97,   # 1-комнатные тип 3
        'c1': 387,  # 2-комнатные тип 1
        'c2': 193,  # 2-комнатные тип 2
        'c3': 193,  # 2-комнатные тип 3
        'd1': 116,  # 3-комнатные тип 1
        'd2': 77    # 3-комнатные тип 2
    }
    
    # Диапазоны этажности
    eb_min, eb_max = 50, 150
    es_min, es_max = 50, 150
    
    # Сохраняем несколько лучших решений
    best_solutions = []  # будем хранить до 10 лучших решений
    max_solutions = 2200
    solutions_found = 0
    
    print("Начинаем поиск оптимального решения...")
    print("=" * 60)
    print(f"Сохраним до {max_solutions} лучших решений")
    
    # Перебираем возможные этажности
    for eb, es in product(range(eb_min, eb_max + 1), range(es_min, es_max + 1)):
        # Пропускаем нереалистичные комбинации
        if eb > es:  # слишком большая разница в этажности
            continue
            
        # Создаем модель оптимизации для текущей пары (eb, es)
        model = pulp.LpProblem("Apartment_Optimization", pulp.LpMinimize)
        
        # Переменные для количества квартир на этаже в башне
        xa = pulp.LpVariable('xa', 0, 6, cat='Integer')
        xb1 = pulp.LpVariable('xb1', 0, 6, cat='Integer')
        xb2 = pulp.LpVariable('xb2', 0, 6, cat='Integer')
        xb3 = pulp.LpVariable('xb3', 0, 6, cat='Integer')
        xc1 = pulp.LpVariable('xc1', 0, 6, cat='Integer')
        xc2 = pulp.LpVariable('xc2', 0, 6, cat='Integer')
        xc3 = pulp.LpVariable('xc3', 0, 6, cat='Integer')
        xd1 = pulp.LpVariable('xd1', 0, 6, cat='Integer')
        xd2 = pulp.LpVariable('xd2', 0, 6, cat='Integer')
        
        # Переменные для количества квартир на этаже в секционнике
        ya = pulp.LpVariable('ya', 0, 6, cat='Integer')
        yb1 = pulp.LpVariable('yb1', 0, 6, cat='Integer')
        yb2 = pulp.LpVariable('yb2', 0, 6, cat='Integer')
        yb3 = pulp.LpVariable('yb3', 0, 6, cat='Integer')
        yc1 = pulp.LpVariable('yc1', 0, 6, cat='Integer')
        yc2 = pulp.LpVariable('yc2', 0, 6, cat='Integer')
        yc3 = pulp.LpVariable('yc3', 0, 6, cat='Integer')
        yd1 = pulp.LpVariable('yd1', 0, 6, cat='Integer')
        yd2 = pulp.LpVariable('yd2', 0, 6, cat='Integer')
        
        # Переменные отклонений (недовыполнение плана)
        dev_a = pulp.LpVariable('dev_a', 0, None, cat='Integer')
        dev_b1 = pulp.LpVariable('dev_b1', 0, None, cat='Integer')
        dev_b2 = pulp.LpVariable('dev_b2', 0, None, cat='Integer')
        dev_b3 = pulp.LpVariable('dev_b3', 0, None, cat='Integer')
        dev_c1 = pulp.LpVariable('dev_c1', 0, None, cat='Integer')
        dev_c2 = pulp.LpVariable('dev_c2', 0, None, cat='Integer')
        dev_c3 = pulp.LpVariable('dev_c3', 0, None, cat='Integer')
        dev_d1 = pulp.LpVariable('dev_d1', 0, None, cat='Integer')
        dev_d2 = pulp.LpVariable('dev_d2', 0, None, cat='Integer')
        
        # Ограничения на количество квартир на этаже
        # Башня: всего 9 квартир на этаже (уравнение 2)
        model += xa + xb1 + xb2 + xb3 + xc1 + xc2 + xc3 + xd1 + xd2 == 9
        
        # Секционник: всего 14 квартир на этаже (уравнение 3)
        model += ya + yb1 + yb2 + yb3 + yc1 + yc2 + yc3 + yd1 + yd2 ==14
        
        # Ограничения на целевые значения с отклонениями
        model += xa * eb + ya * es + dev_a == targets['a']
        model += xb1 * eb + yb1 * es + dev_b1 == targets['b1']
        model += xb2 * eb + yb2 * es + dev_b2 == targets['b2']
        model += xb3 * eb + yb3 * es + dev_b3 == targets['b3']
        model += xc1 * eb + yc1 * es + dev_c1 == targets['c1']
        model += xc2 * eb + yc2 * es + dev_c2 == targets['c2']
        model += xc3 * eb + yc3 * es + dev_c3 == targets['c3']
        model += xd1 * eb + yd1 * es + dev_d1 == targets['d1']
        model += xd2 * eb + yd2 * es + dev_d2 == targets['d2']
        
        # Целевая функция: минимизировать суммарное отклонение
        model += (dev_a + dev_b1 + dev_b2 + dev_b3 + dev_c1 + 
                 dev_c2 + dev_c3 + dev_d1 + dev_d2)
        
        # Решаем задачу
        model.solve(pulp.PULP_CBC_CMD(msg=0))  # msg=0 для подавления вывода
        
        if model.status == pulp.LpStatusOptimal:
            total_deviation = sum([
                pulp.value(dev_a), pulp.value(dev_b1), pulp.value(dev_b2),
                pulp.value(dev_b3), pulp.value(dev_c1), pulp.value(dev_c2),
                pulp.value(dev_c3), pulp.value(dev_d1), pulp.value(dev_d2)
            ])
            
            # Создаем объект решения
            solution = {
                'eb': eb,
                'es': es,
                'x_vars': {
                    'xa': pulp.value(xa), 'xb1': pulp.value(xb1), 'xb2': pulp.value(xb2),
                    'xb3': pulp.value(xb3), 'xc1': pulp.value(xc1), 'xc2': pulp.value(xc2),
                    'xc3': pulp.value(xc3), 'xd1': pulp.value(xd1), 'xd2': pulp.value(xd2)
                },
                'y_vars': {
                    'ya': pulp.value(ya), 'yb1': pulp.value(yb1), 'yb2': pulp.value(yb2),
                    'yb3': pulp.value(yb3), 'yc1': pulp.value(yc1), 'yc2': pulp.value(yc2),
                    'yc3': pulp.value(yc3), 'yd1': pulp.value(yd1), 'yd2': pulp.value(yd2)
                },
                'deviations': {
                    'a': pulp.value(dev_a), 'b1': pulp.value(dev_b1), 'b2': pulp.value(dev_b2),
                    'b3': pulp.value(dev_b3), 'c1': pulp.value(dev_c1), 'c2': pulp.value(dev_c2),
                    'c3': pulp.value(dev_c3), 'd1': pulp.value(dev_d1), 'd2': pulp.value(dev_d2)
                },
                'total_deviation': total_deviation
            }
            
            # Добавляем решение в список лучших
            best_solutions.append(solution)
            solutions_found += 1
            
            # Сортируем по отклонению и оставляем только лучшие
            best_solutions.sort(key=lambda x: x['total_deviation'])
            if len(best_solutions) > max_solutions:
                best_solutions = best_solutions[:max_solutions]
            
            if solutions_found % 100 == 0:
                print(f"Найдено решений: {solutions_found}, Лучшее отклонение: {best_solutions[0]['total_deviation']}")
            
            # Если нашли идеальное решение (отклонение = 0), можно остановиться
            if total_deviation == 0:
                print("Найдено идеальное решение!")
                break
    
    print(f"\nПоиск завершен. Найдено {solutions_found} решений.")
    return best_solutions

def save_detailed_report(solutions, filename=None):
    """Сохраняет детальный отчет в файл"""
    if filename is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"apartment_solutions_{timestamp}.txt"
    
    targets = {
        'a': 290, 'b1': 387, 'b2': 193, 'b3': 97,
        'c1': 387, 'c2': 193, 'c3': 193, 'd1': 116, 'd2': 77
    }
    
    with open(filename, 'w', encoding='utf-8') as f:
        f.write("=" * 100 + "\n")
        f.write("ДЕТАЛЬНЫЙ ОТЧЕТ ПО РЕШЕНИЮ ЗАДАЧИ РАСПРЕДЕЛЕНИЯ КВАРТИР\n")
        f.write("=" * 100 + "\n\n")
        
        f.write(f"Время генерации отчета: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"Всего найдено решений: {len(solutions)}\n\n")
        
        for i, solution in enumerate(solutions, 1):
            f.write(f"РЕШЕНИЕ #{i} (отклонение: {solution['total_deviation']} квартир)\n")
            f.write("-" * 80 + "\n")
            
            eb, es = solution['eb'], solution['es']
            x_vars = solution['x_vars']
            y_vars = solution['y_vars']
            deviations = solution['deviations']
            
            f.write(f"Этажность: Башня = {eb} этажей, Секционник = {es} этажей\n")
            f.write(f"Суммарное отклонение: {solution['total_deviation']} квартир\n\n")
            
            f.write("РАСПРЕДЕЛЕНИЕ ПО ЭТАЖАМ:\n")
            
            f.write("\nБашня (всего 14 квартир на этаже):\n")
            total_x = sum(x_vars.values())
            for key, value in x_vars.items():
                if value > 0:
                    f.write(f"  {key}: {int(value)} квартир\n")
            f.write(f"  ИТОГО: {total_x} квартир\n")
            
            f.write("\nСекционник:\n")
            total_y = sum(y_vars.values())
            for key, value in y_vars.items():
                if value > 0:
                    f.write(f"  {key}: {int(value)} квартир\n")
            f.write(f"  ИТОГО: {total_y} квартир\n")
            
            f.write("\nДЕТАЛЬНЫЙ АНАЛИЗ ОТКЛОНЕНИЙ:\n")
            f.write("Тип |  План  | Факт  | Отклонение | Корректировка\n")
            f.write("-" * 60 + "\n")
            
            for apt_type in ['a', 'b1', 'b2', 'b3', 'c1', 'c2', 'c3', 'd1', 'd2']:
                x_val = x_vars[f'x{apt_type}']
                y_val = y_vars[f'y{apt_type}']
                actual = x_val * eb + y_val * es
                target = targets[apt_type]
                dev = deviations[apt_type]
                
                f.write(f"{apt_type:3} | {target:5} | {actual:5.0f} | {dev:10.0f} | Уменьшить на {int(dev)}\n")
            
            f.write("\nРЕКОМЕНДАЦИИ ПО КОРРЕКТИРОВКЕ ПЛАНА:\n")
            adjustments = []
            for apt_type, dev in deviations.items():
                if dev > 0:
                    adjustments.append(f"Уменьшить цель для {apt_type} на {int(dev)}")
            
            if adjustments:
                for adj in adjustments:
                    f.write(f"  • {adj}\n")
            else:
                f.write("  Корректировка не требуется - точное решение!\n")
            
            f.write(f"\nОТВЕТ НА ВОПРОС (xb1 и xb2):\n")
            f.write(f"xb1 = {int(x_vars['xb1'])}, xb2 = {int(x_vars['xb2'])}\n")
            f.write(f"xb1 и xb2 тогда составят {{{int(x_vars['xb1'])}, {int(x_vars['xb2'])}}}\n")
            
            f.write("\n" + "="*80 + "\n\n")
        
        # Сводная таблица всех решений
        f.write("СВОДНАЯ ТАБЛИЦА РЕШЕНИЙ\n")
        f.write("-" * 80 + "\n")
        f.write("№  | Этажность | Отклонение | xb1 | xb2 | Корректировка\n")
        f.write("-" * 80 + "\n")
        
        for i, solution in enumerate(solutions, 1):
            eb, es = solution['eb'], solution['es']
            xb1, xb2 = int(solution['x_vars']['xb1']), int(solution['x_vars']['xb2'])
            deviation = solution['total_deviation']
            
            # Краткое описание корректировок
            major_adjustments = []
            for apt_type, dev in solution['deviations'].items():
                if dev > 10:  # только значительные корректировки
                    major_adjustments.append(f"{apt_type}(-{int(dev)})")
            
            adjustments_str = ", ".join(major_adjustments) if major_adjustments else "незначительные"
            
            f.write(f"{i:2} | {eb:3}/{es:3} | {deviation:10} | {xb1:3} | {xb2:3} | {adjustments_str}\n")
    
    return filename

def print_summary(solutions):
    """Выводит краткую сводку в консоль"""
    if not solutions:
        print("Решения не найдены!")
        return
    
    print("\n" + "="*80)
    print("КРАТКАЯ СВОДКА ЛУЧШИХ РЕШЕНИЙ")
    print("="*80)
    
    for i, solution in enumerate(solutions[:5], 1):  # показываем топ-5
        print(f"\nРЕШЕНИЕ #{i}:")
        print(f"Этажность: башня={solution['eb']}, секционник={solution['es']}")
        print(f"Отклонение: {solution['total_deviation']} квартир")
        print(f"xb1 = {int(solution['x_vars']['xb1'])}, xb2 = {int(solution['x_vars']['xb2'])}")
        print(f"Ответ: {{{int(solution['x_vars']['xb1'])}, {int(solution['x_vars']['xb2'])}}}")
        
        # Показываем основные корректировки
        major_adjustments = []
        for apt_type, dev in solution['deviations'].items():
            if dev > 5:
                major_adjustments.append(f"{apt_type}(-{int(dev)})")
        
        if major_adjustments:
            print(f"Основные корректировки: {', '.join(major_adjustments)}")

# Целевые значения (глобальные для функций)
targets = {
    'a': 290, 'b1': 387, 'b2': 193, 'b3': 97,
    'c1': 387, 'c2': 193, 'c3': 193, 'd1': 116, 'd2': 77
}

if __name__ == "__main__":
    start_time = time.time()
    
    solutions = solve_apartment_problem()
    
    end_time = time.time()
    
    # Сохраняем детальный отчет в файл
    if solutions:
        report_filename = save_detailed_report(solutions)
        print(f"\nДетальный отчет сохранен в файл: {report_filename}")
    
    # Выводим краткую сводку в консоль
    print_summary(solutions)
    
    print(f"\nОбщее время выполнения: {end_time - start_time:.2f} секунд")