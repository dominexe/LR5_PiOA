import sys
from typing import List, Tuple, Union

# ========================
# Вспомогательная функция: расстояние Левенштейна
# ========================
def levenshtein(s1,s2):
    # вычисление расстояния Левенштейна
    if len(s1) < len(s2):
        return levenshtein(s2, s1)
    if len(s2) == 0:
        return len(s1)

    prev_row = list(range(len(s2) + 1))
    for i, c1 in enumerate(s1):
        curr_row = [i + 1]
        for j, c2 in enumerate(s2):
            insertions = prev_row[j + 1] + 1
            deletions = curr_row[j] + 1
            substitutions = prev_row[j] + (c1 != c2)
            curr_row.append(min(insertions, deletions, substitutions))
        prev_row = curr_row
    return prev_row[-1]


# ========================
# 1. ИСХОДНЫЙ АЛГОРИТМ (строго по КР)
# ========================
def fuzzy_search_original(query,products):
    # Шаг 1. Взять строку запроса как есть
    q = query

    # Шаг 2. Расчёт расстояния Левенштейна до каждого товара
    candidates = []
    for pid, pname in products:
        dist = levenshtein(q, pname)
        # Шаг 3. Фильтрация по порогу
        if dist <= 2:
            candidates.append((pid, pname, dist))

    # Шаг 4. Сортировка по возрастанию расстояния
    candidates.sort(key=lambda x: x[2])

    # Шаг 5. Возврат результата
    exact_matches = [c for c in candidates if c[2] == 0]
    if exact_matches:
        return exact_matches[0][0]  # вернуть только его id

    if not candidates:
        return []  # ничего не найдено

    return candidates  # вернуть список (id, название, расстояние)


# ========================
# 2. ИСПРАВЛЕННЫЙ АЛГОРИТМ
# ========================
def normalize(text):
    # Нормализация
    import re
    text = text.lower().strip()
    text = re.sub(r'[\s\-_]+', '', text)  # удаляем пробелы, дефисы, подчёркивания
    return text

def levenshtein_bounded(s1, s2, max_dist):
    if abs(len(s1) - len(s2)) > max_dist:
        return max_dist + 1
    # Стандартный DP с ранним выходом
    return levenshtein(s1, s2)

def fuzzy_search_fixed(query,products,base_threshold):
    q_norm = normalize(query)

    # Адаптивный порог: зависит от длины запроса (короткие строки строже, длинные мягче)
    threshold = max(1, min(base_threshold, len(q_norm) // 3))

    candidates = []
    for pid, pname in products:
        # Ранний выход при точном совпадении (оптимизация)
        if normalize(pname) == q_norm:
            return [{"id": pid, "name": pname, "distance": 0, "is_exact": True}]

        # Быстрая отсечка по длине
        if abs(len(q_norm) - len(normalize(pname))) > threshold:
            continue

        dist = levenshtein_bounded(q_norm, normalize(pname), threshold)
        if dist <= threshold:
            candidates.append({"id": pid, "name": pname, "distance": dist})


    candidates.sort(key=lambda x: x["distance"])
    return candidates

if __name__ == "__main__":
    # Таблица товаров: (id, название)
    PRODUCTS = [
        (101, "эл-18"),
        (102, "Эл 18"),
        (103, "эл18"),
        (104, "эл-18 PRO"),
        (105, "ноутбук ASUS"),
        (106, "смартфон Xiaomi"),
        (107, "мышь Logitech")
    ]

    # Таблица запросов
    QUERIES = [
        "эл-18",       # точное совпадение
        "эл18",        # без дефиса
        "Эл 18",       # пробел + регистр
        "эл-18 ",      # лишний пробел
        "эл-19",       # одна цифра отличается
        "ноутбук asus", # регистр
        "xyz-abc"      # ничего не найдено
    ]

    print("РЕЗУЛЬТАТЫ ИСХОДНОГО АЛГОРИТМА")
    for q in QUERIES:
        res = fuzzy_search_original(q, PRODUCTS)
        print(f"Запрос: '{q}' → {res}")

    print("\nРЕЗУЛЬТАТЫ ИСПРАВЛЕННОГО АЛГОРИТМА")
    for q in QUERIES:
        res = fuzzy_search_fixed(q, PRODUCTS, 2)
        print(f"Запрос: '{q}' → {res}")