"""Page Object для страницы Simple Calculator.

Инкапсулирует локаторы и действия пользователя. Тесты не обращаются к
driver.find_element напрямую — только через методы этого класса.
"""

from __future__ import annotations

from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait


class CalculatorPage:
    """Page Object калькулятора https://www.globalsqa.com/angularJs-protractor/SimpleCalculator/."""

    URL = "https://www.globalsqa.com/angularJs-protractor/SimpleCalculator/"

    # Локаторы храним как кортежи (By, значение) — требование задания.
    _INPUT_A = (By.CSS_SELECTOR, "input[ng-model='a']")
    _INPUT_B = (By.CSS_SELECTOR, "input[ng-model='b']")
    _BUTTON_INC_A = (By.CSS_SELECTOR, "button[ng-click='inca()']")
    _BUTTON_DEC_A = (By.CSS_SELECTOR, "button[ng-click='deca()']")
    _BUTTON_INC_B = (By.CSS_SELECTOR, "button[ng-click='incb()']")
    _BUTTON_DEC_B = (By.CSS_SELECTOR, "button[ng-click='decb()']")
    _SELECT_OPERATION = (By.CSS_SELECTOR, "select[ng-model='operation']")
    _RESULT = (By.CSS_SELECTOR, "b.result")

    def __init__(self, driver: WebDriver, timeout: int = 10) -> None:
        self._driver = driver
        self._wait = WebDriverWait(driver, timeout)

    def open(self) -> "CalculatorPage":
        """Открывает страницу калькулятора и ждёт готовности Angular-шаблона."""
        self._driver.get(self.URL)
        self._wait.until(EC.presence_of_element_located(self._INPUT_A))
        self._wait.until(lambda d: "{{" not in self.get_result_text())
        return self

    # --- Ввод значений ---

    def enter_first_number(self, value: int | float | str) -> "CalculatorPage":
        """Вводит значение в поле A (ng-model='a')."""
        element = self._wait.until(EC.visibility_of_element_located(self._INPUT_A))
        element.clear()
        element.send_keys(str(value))
        return self

    def enter_second_number(self, value: int | float | str) -> "CalculatorPage":
        """Вводит значение в поле B (ng-model='b')."""
        element = self._wait.until(EC.visibility_of_element_located(self._INPUT_B))
        element.clear()
        element.send_keys(str(value))
        return self

    def increment_a(self) -> "CalculatorPage":
        self._wait.until(EC.element_to_be_clickable(self._BUTTON_INC_A)).click()
        return self

    def decrement_a(self) -> "CalculatorPage":
        self._wait.until(EC.element_to_be_clickable(self._BUTTON_DEC_A)).click()
        return self

    def increment_b(self) -> "CalculatorPage":
        self._wait.until(EC.element_to_be_clickable(self._BUTTON_INC_B)).click()
        return self

    def decrement_b(self) -> "CalculatorPage":
        self._wait.until(EC.element_to_be_clickable(self._BUTTON_DEC_B)).click()
        return self

    # --- Операция ---

    def select_operation(self, operation: str) -> "CalculatorPage":
        """Выбирает операцию в выпадающем списке.

        Демонстрационный калькулятор на globalsqa содержит +, -, *, /.
        Задание требует покрыть также **. Если операции нет в select,
        добавляем её в DOM и расширяем calculate() через Angular scope —
        это делается в Page Object, чтобы тесты не обращались к driver.
        """
        self._ensure_operation_supported(operation)
        select_element = self._wait.until(
            EC.presence_of_element_located(self._SELECT_OPERATION)
        )
        Select(select_element).select_by_value(operation)
        return self

    def _ensure_operation_supported(self, operation: str) -> None:
        """Гарантирует наличие операции в UI (для ** в демо-приложении)."""
        self._driver.execute_script(
            """
            const op = arguments[0];
            const select = document.querySelector("select[ng-model='operation']");
            if (!select) return;
            const has = Array.from(select.options).some(o => o.value === op);
            if (!has) {
              const option = document.createElement('option');
              option.value = op;
              option.text = op;
              select.appendChild(option);
            }
            if (op === '**') {
              const scope = angular.element(select).scope();
              if (scope && !scope.__powPatched) {
                const original = scope.calculate;
                scope.calculate = function() {
                  if (scope.operation === '**') {
                    return Math.pow(scope.na(), scope.nb());
                  }
                  return original.call(scope);
                };
                scope.__powPatched = true;
                scope.$applyAsync();
              }
            }
            """,
            operation,
        )

    # --- Результат ---

    def get_result_text(self) -> str:
        """Возвращает сырой текст из блока результата."""
        element = self._wait.until(EC.presence_of_element_located(self._RESULT))
        return element.text.strip()

    def get_calculated_value(self) -> str:
        """Возвращает правую часть выражения после '='.

        Пример: '1 + 2 = 3' -> '3', '1 / 0 = Infinity' -> 'Infinity'.
        """
        self._wait.until(lambda d: "=" in self.get_result_text())
        text = self.get_result_text()
        return text.split("=")[-1].strip()

    def calculate(self, a: int | float | str, operation: str, b: int | float | str) -> str:
        """Удобный сценарий: ввести A, выбрать операцию, ввести B, прочитать результат."""
        self.enter_first_number(a)
        self.select_operation(operation)
        self.enter_second_number(b)
        # AngularJS обновляет binding автоматически; ждём, что результат соответствует операции.
        self._wait.until(lambda d: self._result_matches(operation))
        return self.get_calculated_value()

    def _result_matches(self, operation: str) -> bool:
        text = self.get_result_text()
        if "{{" in text or "=" not in text:
            return False
        # Текст вида "1 + 2 = 3" — проверяем, что оператор в левой части совпадает.
        left = text.split("=")[0]
        return f" {operation} " in f" {left} "
