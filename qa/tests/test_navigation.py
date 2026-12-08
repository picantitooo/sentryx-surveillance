import pytest
from pytest_bdd import given, parsers, scenarios, then, when

from qa.pages.staging import Staging

scenarios('../features/navigation.feature')


@pytest.fixture
def panel(driver, base_url, metrics, request):
    return Staging(driver, base_url, metrics, request.node.case_id)


@given(parsers.parse('un panel autenticado para "{case}"'))
def authenticated(panel, case):
    assert panel.case == case
    panel.authenticate('operator')


@when(parsers.parse('abro la vista "{view}"'))
def open_view(panel, view):
    from time import perf_counter_ns
    panel.started = perf_counter_ns()
    panel.menu(view)


@then(parsers.parse('veo el encabezado "{heading}" y la superficie "{selector}" de "{view}"'))
def verify_view(panel, heading, selector, view):
    from time import perf_counter_ns
    status = 'failed'
    try:
        panel.words(heading, 'h2' if view != 'Monitoreo en vivo' else 'h1')
        assert panel.find('nav button[aria-current="page"]').get_attribute('aria-label') == view
        assert panel.find(selector).is_displayed()
        status = 'passed'
    finally:
        panel.metrics.record(panel.case, 'navigation_to_visible_view', perf_counter_ns() - panel.started, status)
