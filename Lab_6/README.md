# Лабораторная работа №6 — UI-тестирование, Page Object Model

## Выбранное приложение

Simple Calculator: https://www.globalsqa.com/angularJs-protractor/SimpleCalculator/

## Структура

- `pages/calculator_page.py` — Page Object: локаторы `(By, ...)`, методы действий, без `find_element` в тестах.
- `tests/test_calculator.py` — UI-тесты на `unittest.TestCase`, независимые `setUp/tearDown`.

## Покрытие

- Операции: `+`, `-`, `*`, `/`, `**`.
- Граничные значения: ноль, отрицательный результат, умножение на ноль, степень 0.
- Деление на ноль: `1/0 -> Infinity`, `0/0 -> NaN` (поведение JavaScript/Angular).

> Примечание: в демо Simple Calculator в select есть только `+ - * /`. Для требования задания по `**` Page Object добавляет опцию и расширяет `calculate()` через Angular scope. Это сделано внутри Page Object, тесты к драйверу напрямую не обращаются.

## Запуск

Нужен установленный Google Chrome.

```powershell
cd Lab_6
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
```
