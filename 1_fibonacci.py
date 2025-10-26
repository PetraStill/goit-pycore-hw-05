# Імпортуємо тип для анотації функцій.

from typing import Callable 

def caching_fibonacci() -> Callable[[int], int]:
    # Створюємо порожній словник cache для збереження вже обчислених значень.
    cache = {}

    # Внутрішня функція fibonacci(n) обчислює n-те число Фібоначчі з використанням кешу.
    def fibonacci(n: int) -> int:
        if n <= 0:
            return 0
        if n == 1:
            return 1
        # Якщо значення вже є в кеші, повертаємо його без повторного обчислення.
        if n in cache:
            return cache[n]

        # Інакше обчислюємо нове значення рекурсивно та додаємо до кешу.
        cache[n] = fibonacci(n - 1) + fibonacci(n - 2)
        return cache[n]

    # Повертаємо внутрішню функцію fibonacci, яка "пам’ятає" свій кеш.
    return fibonacci


# Отримуємо функцію fibonacci із власним кешем.
fib = caching_fibonacci()

# Використовуємо функцію fibonacci для обчислення чисел Фібоначчі.
print(fib(10))  # Виведе 55
print(fib(15))  # Виведе 610
