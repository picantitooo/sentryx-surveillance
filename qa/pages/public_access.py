from time import perf_counter_ns
from urllib.parse import urlsplit
import pytest
from selenium.common.exceptions import WebDriverException

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait


class PublicAccess:
    def __init__(self, driver, base, evidence, metrics, case_id):
        self.driver, self.base, self.evidence, self.metrics, self.case_id = driver, base, evidence, metrics, case_id
        self.started = None

    def open(self, route):
        self.started = perf_counter_ns()
        with self.metrics.measure(self.case_id, 'navigation'):
            try:
                self.driver.get(self.base + route)
            except WebDriverException as error:
                if any(code in str(error) for code in ('ERR_NAME_NOT_RESOLVED', 'ERR_CONNECTION_REFUSED', 'ERR_INTERNET_DISCONNECTED')):
                    pytest.skip('BLOQUEADO: el navegador no puede alcanzar el entorno.')
                raise

    def _verify(self, operation, condition):
        status = 'failed'
        try:
            WebDriverWait(self.driver, 15).until(condition)
            status = 'passed'
        finally:
            self.metrics.record(self.case_id, operation, perf_counter_ns() - self.started, status)
        self.evidence.capture(self.driver, self.case_id, 'assertion')

    def expect_sign_in(self):
        def redirected(driver):
            return (urlsplit(driver.current_url).path == '/sign-in'
                    and any(e.is_displayed() for e in driver.find_elements(By.CSS_SELECTOR, '[aria-label="Inicio de sesión SentriX"]'))
                    and not driver.find_elements(By.CSS_SELECTOR, 'nav[aria-label="Navegación principal"], table'))
        self._verify('private_route_to_sign_in', redirected)

    def expect_invalid_ticket(self):
        self._verify('invitation_without_ticket', lambda driver: any(
            e.is_displayed() and 'no es válida o ya venció' in e.text
            for e in driver.find_elements(By.CSS_SELECTOR, '[role="alert"]')))
