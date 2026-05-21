"""
Домашнє завдання 2 — Модуль «Основи аналізу та алгоритмічні стратегії»
Завдання 1: Пошук max/min методом «розділяй і володарюй»
Завдання 2: Оптимізація черги 3D-принтера (жадібний алгоритм)
"""

# Завдання 1: find_min_max — розділяй і володарюй

def find_min_max(arr: list, left: int = None, right: int = None) -> tuple:
    """
    Знаходить мінімальний та максимальний елементи масиву
    методом «розділяй і володарюй».

    Args:
        arr:   масив чисел довільної довжини
        left:  лівий індекс поточного підмасиву (за замовчуванням 0)
        right: правий індекс поточного підмасиву (за замовчуванням len-1)

    Returns:
        Кортеж (мінімум, максимум)

    Складність: O(n)
    """
    if not arr:
        raise ValueError("Масив не може бути порожнім")

    # Ініціалізуємо межі при першому виклику
    if left is None:
        left = 0
    if right is None:
        right = len(arr) - 1

    # Базовий випадок: один елемент
    if left == right:
        return arr[left], arr[left]

    # Базовий випадок: два елементи
    if right == left + 1:
        if arr[left] < arr[right]:
            return arr[left], arr[right]
        return arr[right], arr[left]

    # Рекурсивний поділ навпіл
    mid = (left + right) // 2
    left_min,  left_max  = find_min_max(arr, left,    mid)
    right_min, right_max = find_min_max(arr, mid + 1, right)

    return min(left_min, right_min), max(left_max, right_max)


# Завдання 2: optimize_printing — жадібний алгоритм

from typing import List, Dict
from dataclasses import dataclass


@dataclass
class PrintJob:
    id: str
    volume: float
    priority: int
    print_time: int


@dataclass
class PrinterConstraints:
    max_volume: float
    max_items: int


def optimize_printing(print_jobs: List[Dict], constraints: Dict) -> Dict:
    """
    Оптимізує чергу 3D-друку згідно з пріоритетами та обмеженнями принтера.

    Алгоритм (жадібний):
      1. Перетворюємо вхідні дані на dataclass-об'єкти.
      2. Сортуємо завдання за пріоритетом (1 — найвищий → найперший).
      3. Жадібно формуємо групи: додаємо завдання до поточної групи,
         поки не перевищено max_items або max_volume.
      4. Час групи = max(print_time) серед її елементів.
      5. Повертаємо порядок ID та загальний час.

    Args:
        print_jobs:  список словників із завданнями
        constraints: словник з обмеженнями принтера

    Returns:
        Dict {"print_order": [...], "total_time": int}
    """
    # Перетворення вхідних даних 
    jobs: List[PrintJob] = [
        PrintJob(
            id=j["id"],
            volume=j["volume"],
            priority=j["priority"],
            print_time=j["print_time"],
        )
        for j in print_jobs
    ]

    printer = PrinterConstraints(
        max_volume=constraints["max_volume"],
        max_items=constraints["max_items"],
    )

    # Сортування: спочатку вищий пріоритет (менше число)
    sorted_jobs = sorted(jobs, key=lambda j: j.priority)

    # Жадібне групування
    print_order: List[str] = []
    total_time: int = 0

    i = 0
    while i < len(sorted_jobs):
        group: List[PrintJob] = []
        current_volume = 0.0

        # Набираємо групу з підряд-ідучих (однопріоритетних або будь-яких)
        # завдань, що вміщуються в обмеження
        while i < len(sorted_jobs):
            job = sorted_jobs[i]

            # Перевіряємо обмеження ПЕРЕД додаванням
            if (len(group) < printer.max_items and
                    current_volume + job.volume <= printer.max_volume):
                group.append(job)
                current_volume += job.volume
                i += 1
            else:
                # Якщо група порожня — завдання саме по собі перевищує ліміт,
                # друкуємо його окремо (примусово)
                if not group:
                    group.append(job)
                    i += 1
                break

        # Фіксуємо групу
        for job in group:
            print_order.append(job.id)

        total_time += max(job.print_time for job in group)

    return {
        "print_order": print_order,
        "total_time": total_time,
    }

# Тестування

def test_find_min_max():
    print("ЗАВДАННЯ 1 — find_min_max (розділяй і володарюй)")

    cases = [
        ([3, 1, 4, 1, 5, 9, 2, 6],        (1, 9)),
        ([42],                              (42, 42)),
        ([-7, -3, -15, 0],                 (-15, 0)),
        ([5, 5, 5],                         (5, 5)),
        (list(range(1000, 0, -1)),          (1, 1000)),
    ]

    for arr, expected in cases:
        result = find_min_max(arr)
        status = "✓" if result == expected else "✗"
        print(f"  {status} arr={arr[:6]}{'...' if len(arr)>6 else ''}  "
              f"→ {result}  (очікувалось {expected})")

    print()


def test_printing_optimization():
    print("ЗАВДАННЯ 2 — optimize_printing (жадібний алгоритм)")

    constraints = {"max_volume": 300, "max_items": 2}

    # Тест 1: Моделі однакового пріоритету
    test1_jobs = [
        {"id": "M1", "volume": 100, "priority": 1, "print_time": 120},
        {"id": "M2", "volume": 150, "priority": 1, "print_time": 90},
        {"id": "M3", "volume": 120, "priority": 1, "print_time": 150},
    ]

    # Тест 2: Моделі різних пріоритетів
    test2_jobs = [
        {"id": "M1", "volume": 100, "priority": 2, "print_time": 120},
        {"id": "M2", "volume": 150, "priority": 1, "print_time": 90},
        {"id": "M3", "volume": 120, "priority": 3, "print_time": 150},
    ]

    # Тест 3: Перевищення обмежень об'єму
    test3_jobs = [
        {"id": "M1", "volume": 250, "priority": 1, "print_time": 180},
        {"id": "M2", "volume": 200, "priority": 1, "print_time": 150},
        {"id": "M3", "volume": 180, "priority": 2, "print_time": 120},
    ]

    tests = [
        ("Тест 1 (однаковий пріоритет)",   test1_jobs, ["M1", "M2", "M3"], 270),
        ("Тест 2 (різні пріоритети)",       test2_jobs, ["M2", "M1", "M3"], 270),
        ("Тест 3 (перевищення обмежень)",   test3_jobs, ["M1", "M2", "M3"], 450),
    ]

    for name, jobs, exp_order, exp_time in tests:
        result = optimize_printing(jobs, constraints)
        ok_order = result["print_order"] == exp_order
        ok_time  = result["total_time"]  == exp_time
        status   = "✓" if (ok_order and ok_time) else "✗"
        print(f"\n{name}:")
        print(f"  Порядок друку : {result['print_order']}  "
              f"{'✓' if ok_order else f'✗ (очікувалось {exp_order})'}")
        print(f"  Загальний час : {result['total_time']} хв  "
              f"{'✓' if ok_time else f'✗ (очікувалось {exp_time})'}")
        print(f"  Підсумок: {status}")


if __name__ == "__main__":
    test_find_min_max()
    test_printing_optimization()
