import allure
import pytest
from pytest_bdd import given, parsers, scenarios, then, when

from qa.pages.public_access import PublicAccess

scenarios('../features/public_access.feature')


@pytest.fixture
def public_page(driver, base_url, evidence, metrics, request):
    return PublicAccess(driver, base_url, evidence, metrics, request.node.case_id)


@given('un navegador nuevo sin sesión')
def fresh_browser(public_page):
    assert public_page.driver.current_url in {'about:blank', 'data:,'}


@when(parsers.parse('solicito el área privada "{route}"'))
def request_private(public_page, route):
    public_page.open(route)


@then('el navegador me lleva al ingreso sin mostrar datos privados')
def confirm_gate(public_page):
    with allure.step('Verificar destino y superficie de ingreso'):
        public_page.expect_sign_in()


@when('abro una invitación sin ticket')
def no_ticket(public_page):
    public_page.open('/accept-invitation')


@then('se explica que la invitación no es válida o venció')
def confirm_rejection(public_page):
    with allure.step('Verificar el rechazo visible de la invitación'):
        public_page.expect_invalid_ticket()
