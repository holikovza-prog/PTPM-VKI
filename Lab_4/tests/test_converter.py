"""Юнит-тесты для Converter.do.

Покрывают все диапазоны из задания, граничные значения,
положительные/отрицательные сценарии и исключение при x == 0.0.
"""

import unittest

from src.converter import Converter


class TestConverterDo(unittest.TestCase):
    """Тесты статического метода Converter.do."""

    # --- Верхний диапазон: [100.7; +∞) -> 1000 ---

    def test_upper_boundary_returns_1000(self):
        # Граница включена: 100.7 должен дать 1000.
        self.assertEqual(Converter.do(100.7), 1000)

    def test_values_above_upper_boundary_return_1000(self):
        for x in [100.8, 150.0, 9999.9]:
            with self.subTest(x=x):
                self.assertEqual(Converter.do(x), 1000)

    # --- Диапазон (0; 100.7): целая часть, дробь отбрасывается ---

    def test_positive_fractional_value_truncates(self):
        # Пример из задания: 65.7 -> 65.
        self.assertEqual(Converter.do(65.7), 65)

    def test_positive_small_value_truncates_to_zero(self):
        # 0.1 > 0, поэтому не исключение, а int(0.1) == 0.
        self.assertEqual(Converter.do(0.1), 0)

    def test_positive_values_just_below_upper_boundary(self):
        self.assertEqual(Converter.do(100.6), 100)

    def test_positive_integer_like_float(self):
        self.assertEqual(Converter.do(1.0), 1)
        self.assertEqual(Converter.do(99.9), 99)

    # --- Ноль: x == 0.0 -> ValueError ---

    def test_zero_raises_value_error(self):
        with self.assertRaises(ValueError):
            Converter.do(0.0)

    # --- Диапазон [-30.4; 0): int(x) - 5 ---

    def test_negative_boundary_included(self):
        # -30.4 входит в диапазон: int(-30.4) == -30, -30 - 5 == -35.
        self.assertEqual(Converter.do(-30.4), -35)

    def test_negative_values_inside_range(self):
        # int(-10.2) == -10, результат -15.
        self.assertEqual(Converter.do(-10.2), -15)
        # int(-0.1) == 0 (отбрасывание дробной части к нулю), результат -5.
        self.assertEqual(Converter.do(-0.1), -5)
        # int(-1.9) == -1, результат -6.
        self.assertEqual(Converter.do(-1.9), -6)

    # --- Нижний диапазон: (-∞; -30.5] -> -2000 ---

    def test_lower_boundary_returns_minus_2000(self):
        self.assertEqual(Converter.do(-30.5), -2000)

    def test_values_below_lower_boundary_return_minus_2000(self):
        # Пример из задания: -94.5.
        self.assertEqual(Converter.do(-94.5), -2000)
        self.assertEqual(Converter.do(-1000.0), -2000)

    # --- Проверка, что метод статический и вызывается через класс ---

    def test_do_is_static_and_callable(self):
        # Метод можно вызывать без создания экземпляра.
        self.assertEqual(Converter.do(5.5), 5)
        # И через экземпляр тоже — поведение то же.
        self.assertEqual(Converter().do(5.5), 5)


if __name__ == "__main__":
    unittest.main()
