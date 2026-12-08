from __future__ import annotations

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as conditions
from selenium.webdriver.support.ui import WebDriverWait


class SignInPage:
    """POM de la interfaz pública. No conoce servicios ni capas internas."""

    CARD = (By.CSS_SELECTOR, '[aria-label="Inicio de sesión SentriX"]')
    INTRO = (By.CSS_SELECTOR, '.intro')
    ERROR = (By.CSS_SELECTOR, '[role="alert"]')

    def __init__(self, driver, base_url: str, evidence, metrics) -> None:
        self.driver, self.base_url, self.evidence, self.metrics = driver, base_url.rstrip('/'), evidence, metrics

    def open(self, case_id: str) -> None:
        with self.metrics.measure(case_id, 'page_load_sign_in'):
            self.driver.get(f'{self.base_url}/sign-in')
            WebDriverWait(self.driver, 20).until(conditions.visibility_of_element_located(self.CARD))
        self.evidence.capture(self.driver, case_id, 'initial')

    def has_expected_shell(self) -> bool:
        return 'Ingresar — SentriX' in self.driver.title and 'Ingresa con tu cuenta' in self.driver.find_element(*self.INTRO).text

    def visible_error(self) -> str | None:
        matches = self.driver.find_elements(*self.ERROR)
        return matches[0].text if matches else None
