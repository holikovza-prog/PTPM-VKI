"""UI-тесты Simple Calculator с использованием Page Object Model.

Запуск:
    python -m unittest discover -s tests

Требования: установлен Google Chrome и пакет selenium.
Selenium Manager (встроен в Selenium 4.6+) сам скачает подходящий драйвер.
"""

import unittest

from selenium import webdriver
from selenium.webdriver.chrome.options import Options

from pages.calculator_page import CalculatorPage


class TestSimpleCalculator(unittest.TestCase):
    """Тесты калькулятора. Каждый тест независим: свой браузер в setUp/tearDown."""

    def setUp(self):
        options = Options()
        # headless=new — современный headless-режим Chrome, удобен для CI/лабы.
        options.add_argument("--headless=new")
        options.add_argument("--window-size=1280,900")
        options.add_argument("--disable-gpu")
        options.add_argument("--no-sandbox")
        self.driver = webdriver.Chrome(options=options)
        self.driver.implicitly_wait(2)
        self.page = CalculatorPage(self.driver).open()

    def tearDown(self):
        # Закрываем сессию браузера даже при падении теста.
        self.driver.quit()

    def assertNumericResult(self, actual: str, expected: float):
        """Сравнивает числовой результат, допуская формат '3' или '3.0'."""
        self.assertAlmostEqual(float(actual), float(expected), places=5)

    # --- Арифметические операции (+, -, *, /, **) ---

    def test_addition(self):
        result = self.page.calculate(2, "+", 3)
        self.assertNumericResult(result, 5)

    def test_subtraction(self):
        result = self.page.calculate(10, "-", 4)
        self.assertNumericResult(result, 6)

    def test_multiplication(self):
        result = self.page.calculate(6, "*", 7)
        self.assertNumericResult(result, 42)

    def test_division(self):
        result = self.page.calculate(20, "/", 4)
        self.assertNumericResult(result, 5)

    def test_power(self):
        # Операция ** в демо-странице отсутствует; Page Object добавляет её
        # в select и расширяет calculate() через Angular scope.
        result = self.page.calculate(2, "**", 3)
        self.assertNumericResult(result, 8)

    # --- Граничные значения ---

    def test_addition_with_zero(self):
        result = self.page.calculate(0, "+", 5)
        self.assertNumericResult(result, 5)

    def test_subtraction_negative_result(self):
        result = self.page.calculate(3, "-", 10)
        self.assertNumericResult(result, -7)

    def test_multiplication_by_zero(self):
        result = self.page.calculate(999, "*", 0)
        self.assertNumericResult(result, 0)

    def test_power_zero_exponent(self):
        result = self.page.calculate(9, "**", 0)
        self.assertNumericResult(result, 1)

    # --- Деление на ноль ---

    def test_division_by_zero_returns_infinity(self):
        # В JavaScript 1/0 == Infinity, Angular выводит это значение в binding.
        result = self.page.calculate(1, "/", 0)
        self.assertEqual(result, "Infinity")

    def test_zero_divided_by_zero_returns_nan(self):
        # В JavaScript 0/0 == NaN — тоже важный граничный случай деления.
        result = self.page.calculate(0, "/", 0)
        self.assertEqual(result, "NaN")

    # --- Дополнительная проверка UI через кнопки inc/dec ---

    def test_increment_and_decrement_buttons_change_result(self):
        self.page.enter_first_number(1)
        self.page.select_operation("+")
        self.page.enter_second_number(1)
        self.page.increment_a()  # A стало 2
        self.page.increment_b()  # B стало 2
        self.page.increment_b()  # B стало 3
        result = self.page.get_calculated_value()
        self.assertNumericResult(result, 5)


if __name__ == "__main__":
    unittest.main()
