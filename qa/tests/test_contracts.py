import json
import os
from pathlib import Path
from time import perf_counter_ns
from urllib.parse import urlsplit
from uuid import uuid4

import pytest
from pytest_bdd import given, parsers, scenarios, then, when
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import Select

from qa.pages.staging import Staging

scenarios('../features/contracts.feature')
CATALOG = {row['id']: row for row in json.loads(
    (Path(__file__).parents[1] / 'specifications/campaign.json').read_text(encoding='utf-8'))}


READ_ONLY_ADMIN_CASES = {'BB-USR-03', 'BB-USR-04', 'BB-USR-05', 'BB-USR-06', 'BB-USR-07'}

@given(parsers.parse('el navegador preparado para la precondición de "{case}"'), target_fixture='contract')
def prepare(case, request, base_url):
    row = CATALOG[case]
    environment = row['environment']
    isolated = (
        os.getenv('SENTRIX_ENV') == 'staging'
        and urlsplit(base_url).hostname == os.getenv('SENTRIX_STAGING_HOST')
        and urlsplit(base_url).hostname not in {
            'www.sentrixsurveillance.tech', 'sentrixsurveillance.tech',
            'sentryx-surveillance.vercel.app'
        }
    )
    readonly = os.getenv('QA_DEPLOYED_READONLY') == '1'
    if environment == 'admin':
        if not isolated and case not in READ_ONLY_ADMIN_CASES:
            pytest.skip('BLOQUEADO: requiere administrador de QA aislado.')
        if not isolated and not readonly:
            pytest.skip('BLOQUEADO: falta autorización de solo lectura.')
    elif environment != 'public' and not readonly:
        pytest.skip('BLOQUEADO: falta sesión autorizada de solo lectura.')
    driver = request.getfixturevalue('driver')
    panel = Staging(driver, base_url, request.getfixturevalue('metrics'), case)
    if row['environment'] != 'public':
        panel.authenticate('admin' if row['environment'] == 'admin' else 'operator')
    return panel


@when(parsers.parse('ejecuto la interacción definida para "{case}"'))
def action(contract, case):
    row = CATALOG[case]
    panel, driver = contract, contract.driver
    view, kind, selector, expected = (row[key] for key in ('view', 'action', 'selector', 'expected'))
    panel.started = perf_counter_ns()
    if view.startswith('/'):
        panel.navigate(view)
    else:
        panel.menu(view)
    if kind == 'reload':
        panel.find(selector)
        driver.refresh()
    elif kind == 'link':
        panel.find(selector).click()
    elif kind == 'native':
        control = panel.find(selector)
        if expected == 'typeMismatch':
            control.send_keys('correo-invalido')
        else:
            control.clear()
    elif kind in {'cancel', 'maxlength', 'modal_focus'}:
        panel.find('main .page-head button').click()
        panel.find('[role="dialog"]')
        if kind == 'cancel':
            panel.words(expected, 'h2')
            panel.find('[role="dialog"] button[aria-label="Cerrar"]').click()
        elif kind == 'maxlength':
            panel.find(selector).send_keys('a' * 101)
    elif kind in {'toggle', 'cycle', 'close_a11y'}:
        panel.words('Accesibilidad', 'button').click()
        if kind == 'close_a11y':
            panel.find(selector)
            panel.find(f'button[aria-label="{expected}"]').click()
        else:
            button = panel.words(selector, 'button')
            if kind == 'toggle':
                panel.previous = button.get_attribute('aria-pressed')
                button.click()
            else:
                panel.observed_sizes = []
                for _ in range(3):
                    button.click()
                    panel.observed_sizes.append(button.text.splitlines()[-1])
    elif kind == 'focuslink':
        link = panel.wait.until(
            EC.presence_of_element_located((By.CSS_SELECTOR, selector)),
            message=f'{case}: no existe el enlace para saltar al contenido'
        )
        assert urlsplit(link.get_attribute('href') or '').fragment == expected, (
            f'{case}: destino del enlace incorrecto'
        )
        for _ in range(30):
            if driver.switch_to.active_element == link:
                break
            ActionChains(driver).send_keys(Keys.TAB).perform()
        assert driver.switch_to.active_element == link, (
            f'{case}: el enlace no recibe foco mediante Tab'
        )
        assert link.is_displayed(), f'{case}: enlace invisible al recibir foco'
        link.send_keys(Keys.ENTER)
    elif kind == 'dates':
        controls = driver.find_elements(By.CSS_SELECTOR, selector)
        values = expected.split(';')
        assert len(controls) == len(values) == 2
        for control, value in zip(controls, values, strict=True):
            driver.execute_script("arguments[0].value=arguments[1]; arguments[0].dispatchEvent(new Event('input',{bubbles:true}))", control, value)
        driver.execute_script("arguments[0].dispatchEvent(new Event('change',{bubbles:true}))", controls[-1])
        assert [x.get_attribute('value') for x in controls] == values
    elif kind == 'empty_search':
        panel.find(selector).send_keys('QA-' + uuid4().hex)
    elif kind == 'player':
        authorized = os.getenv('QA_CAMERA_URL', 'https://184.194.94.182/camera02/')
        frames = driver.find_elements(By.CSS_SELECTOR, '.camera-wall iframe')
        frame = next((item for item in frames if item.get_attribute('src').rstrip('/') == authorized.rstrip('/')), None)
        if frame is None:
            pytest.skip('BLOQUEADO: fuente autorizada ausente del monitor visible.')
        frame.find_element(By.XPATH, './ancestor::section').find_element(By.XPATH, './/button[normalize-space()="Ampliar"]').click()
        panel.authorized = authorized.rstrip('/')
        if expected in {'Ocultar', 'Mostrar'}:
            panel.words('Ocultar', 'button').click()
            if expected == 'Mostrar':
                panel.words('Reproductor oculto')
                panel.words('Mostrar', 'button').click()


@then(parsers.parse('se satisface el contrato funcional de "{case}"'))
def verify(contract, case):
    panel, driver = contract, contract.driver
    kind, selector, expected = (CATALOG[case][key] for key in ('action', 'selector', 'expected'))
    result = 'failed'
    try:
        if kind == 'title':
            panel.wait.until(lambda d: d.title == expected)
        elif kind == 'notice':
            assert expected in panel.find(selector).text
        elif kind in {'redirect', 'reload', 'link'}:
            panel.wait.until(lambda d: panel.same_origin(d.current_url) and urlsplit(d.current_url).path == expected)
            panel.find("nav[aria-label='Navegación principal']")
        elif kind == 'native':
            assert driver.execute_script('return arguments[0].validity[arguments[1]]', panel.find(selector), expected) is True
        elif kind == 'value':
            assert panel.find(selector).get_attribute('value') == expected
        elif kind in {'options', 'has_options'}:
            options = [option.get_attribute('value') for option in Select(panel.find(selector)).options]
            if kind == 'options':
                assert options == expected.split(';')
            else:
                assert set(expected.split(';')) <= set(options)
        elif kind in {'cancel', 'close_a11y'}:
            hidden = '[role="dialog"]' if kind == 'cancel' else selector
            panel.wait.until(lambda d: not any(e.is_displayed() for e in d.find_elements(By.CSS_SELECTOR, hidden)))
        elif kind == 'maxlength':
            assert len(panel.find(selector).get_attribute('value')) == int(expected)
        elif kind == 'modal_focus':
            assert panel.find(selector) == driver.switch_to.active_element
            panel.words(expected, 'h2')
        elif kind == 'cycle':
            assert panel.observed_sizes == expected.split(';')
        elif kind == 'toggle':
            panel.wait.until(lambda d: panel.words(selector, 'button').get_attribute('aria-pressed') != panel.previous)
        elif kind == 'focuslink':
            panel.wait.until(
                lambda d: d.switch_to.active_element.get_attribute('id') == expected,
                message=f'{case}: Enter no trasladó el foco a {expected}'
            )
        elif kind == 'dates':
            panel.words('La fecha final debe ser igual o posterior a la inicial.', 'td')
        elif kind == 'empty_search':
            panel.words(expected, 'h3' if case.startswith('BB-ALT') else 'td')
        elif kind == 'player':
            if expected == 'Ocultar':
                panel.words('Reproductor oculto')
                assert not driver.find_elements(By.CSS_SELECTOR, '.stream-surface iframe')
            else:
                target = '.stream-surface iframe' if expected == 'Mostrar' else '.stream-actions a.external'
                attr = 'src' if expected == 'Mostrar' else 'href'
                assert panel.find(target).get_attribute(attr).rstrip('/') == panel.authorized
        else:
            pytest.fail('Contrato sin aserción: ' + case)
        result = 'passed'
    finally:
        panel.metrics.record(case, 'observable_contract', perf_counter_ns() - panel.started, result)

@given('el caso BB-AUTH-03 con acceso public', target_fixture='contract')
def given_bb_auth_03(request, base_url):
    return prepare('BB-AUTH-03', request, base_url)

@when('/sign-in · title · Ingresar — SentriX')
def when_bb_auth_03(contract):
    action(contract, 'BB-AUTH-03')

@then('Ingresar — SentriX')
def then_bb_auth_03(contract):
    verify(contract, 'BB-AUTH-03')

@given('el caso BB-INV-03 con acceso public', target_fixture='contract')
def given_bb_inv_03(request, base_url):
    return prepare('BB-INV-03', request, base_url)

@when('/accept-invitation?__clerk_ticket= · notice · [role=alert]')
def when_bb_inv_03(contract):
    action(contract, 'BB-INV-03')

@then('no es válida o ya venció')
def then_bb_inv_03(contract):
    verify(contract, 'BB-INV-03')

@given('el caso BB-INV-04 con acceso public', target_fixture='contract')
def given_bb_inv_04(request, base_url):
    return prepare('BB-INV-04', request, base_url)

@when('/accept-invitation?lang=es · notice · [role=alert]')
def when_bb_inv_04(contract):
    action(contract, 'BB-INV-04')

@then('no es válida o ya venció (BB-INV-04)')
def then_bb_inv_04(contract):
    verify(contract, 'BB-INV-04')

@given('el caso BB-AUTH-04 con acceso readonly', target_fixture='contract')
def given_bb_auth_04(request, base_url):
    return prepare('BB-AUTH-04', request, base_url)

@when("/sign-in · redirect · nav[aria-label='Navegación principal']")
def when_bb_auth_04(contract):
    action(contract, 'BB-AUTH-04')

@then('/')
def then_bb_auth_04(contract):
    verify(contract, 'BB-AUTH-04')

@given('el caso BB-AUTH-05 con acceso readonly', target_fixture='contract')
def given_bb_auth_05(request, base_url):
    return prepare('BB-AUTH-05', request, base_url)

@when("/ · reload · nav[aria-label='Navegación principal']")
def when_bb_auth_05(contract):
    action(contract, 'BB-AUTH-05')

@then('/ (BB-AUTH-05)')
def then_bb_auth_05(contract):
    verify(contract, 'BB-AUTH-05')

@given('el caso BB-USR-03 con acceso admin', target_fixture='contract')
def given_bb_usr_03(request, base_url):
    return prepare('BB-USR-03', request, base_url)

@when("/users · link · a[href='/']")
def when_bb_usr_03(contract):
    action(contract, 'BB-USR-03')

@then('/ (BB-USR-03)')
def then_bb_usr_03(contract):
    verify(contract, 'BB-USR-03')

@given('el caso BB-USR-04 con acceso admin', target_fixture='contract')
def given_bb_usr_04(request, base_url):
    return prepare('BB-USR-04', request, base_url)

@when('/users · native · input[type=email]')
def when_bb_usr_04(contract):
    action(contract, 'BB-USR-04')

@then('typeMismatch')
def then_bb_usr_04(contract):
    verify(contract, 'BB-USR-04')

@given('el caso BB-USR-05 con acceso admin', target_fixture='contract')
def given_bb_usr_05(request, base_url):
    return prepare('BB-USR-05', request, base_url)

@when('/users · native · form input[maxlength]')
def when_bb_usr_05(contract):
    action(contract, 'BB-USR-05')

@then('valueMissing')
def then_bb_usr_05(contract):
    verify(contract, 'BB-USR-05')

@given('el caso BB-USR-06 con acceso admin', target_fixture='contract')
def given_bb_usr_06(request, base_url):
    return prepare('BB-USR-06', request, base_url)

@when('/users · value · form select')
def when_bb_usr_06(contract):
    action(contract, 'BB-USR-06')

@then('operator')
def then_bb_usr_06(contract):
    verify(contract, 'BB-USR-06')

@given('el caso BB-USR-07 con acceso admin', target_fixture='contract')
def given_bb_usr_07(request, base_url):
    return prepare('BB-USR-07', request, base_url)

@when('/users · options · form select')
def when_bb_usr_07(contract):
    action(contract, 'BB-USR-07')

@then('operator;admin')
def then_bb_usr_07(contract):
    verify(contract, 'BB-USR-07')

@given('el caso BB-CAM-10 con acceso readonly', target_fixture='contract')
def given_bb_cam_10(request, base_url):
    return prepare('BB-CAM-10', request, base_url)

@when('Cámaras · cancel · main .page-head button')
def when_bb_cam_10(contract):
    action(contract, 'BB-CAM-10')

@then('Registrar cámara')
def then_bb_cam_10(contract):
    verify(contract, 'BB-CAM-10')

@given('el caso BB-CAM-11 con acceso readonly', target_fixture='contract')
def given_bb_cam_11(request, base_url):
    return prepare('BB-CAM-11', request, base_url)

@when('Cámaras · maxlength · #name')
def when_bb_cam_11(contract):
    action(contract, 'BB-CAM-11')

@then('100')
def then_bb_cam_11(contract):
    verify(contract, 'BB-CAM-11')

@given('el caso BB-ACC-03 con acceso readonly', target_fixture='contract')
def given_bb_acc_03(request, base_url):
    return prepare('BB-ACC-03', request, base_url)

@when('/ · cycle · Agrandar texto')
def when_bb_acc_03(contract):
    action(contract, 'BB-ACC-03')

@then('Grande;Muy grande;Normal')
def then_bb_acc_03(contract):
    verify(contract, 'BB-ACC-03')

@given('el caso BB-ACC-04 con acceso readonly', target_fixture='contract')
def given_bb_acc_04(request, base_url):
    return prepare('BB-ACC-04', request, base_url)

@when('/ · toggle · Separar letras')
def when_bb_acc_04(contract):
    action(contract, 'BB-ACC-04')

@then('true')
def then_bb_acc_04(contract):
    verify(contract, 'BB-ACC-04')

@given('el caso BB-ACC-05 con acceso readonly', target_fixture='contract')
def given_bb_acc_05(request, base_url):
    return prepare('BB-ACC-05', request, base_url)

@when('/ · toggle · Lectura para dislexia')
def when_bb_acc_05(contract):
    action(contract, 'BB-ACC-05')

@then('true (BB-ACC-05)')
def then_bb_acc_05(contract):
    verify(contract, 'BB-ACC-05')

@given('el caso BB-ACC-06 con acceso readonly', target_fixture='contract')
def given_bb_acc_06(request, base_url):
    return prepare('BB-ACC-06', request, base_url)

@when('/ · toggle · Alinear lectura')
def when_bb_acc_06(contract):
    action(contract, 'BB-ACC-06')

@then('true (BB-ACC-06)')
def then_bb_acc_06(contract):
    verify(contract, 'BB-ACC-06')

@given('el caso BB-ACC-07 con acceso readonly', target_fixture='contract')
def given_bb_acc_07(request, base_url):
    return prepare('BB-ACC-07', request, base_url)

@when('/ · toggle · Reducir movimiento')
def when_bb_acc_07(contract):
    action(contract, 'BB-ACC-07')

@then('true (BB-ACC-07)')
def then_bb_acc_07(contract):
    verify(contract, 'BB-ACC-07')

@given('el caso BB-ACC-08 con acceso readonly', target_fixture='contract')
def given_bb_acc_08(request, base_url):
    return prepare('BB-ACC-08', request, base_url)

@when('/ · focuslink · a.skip-link')
def when_bb_acc_08(contract):
    action(contract, 'BB-ACC-08')

@then('main-content')
def then_bb_acc_08(contract):
    verify(contract, 'BB-ACC-08')

@given('el caso BB-ACC-09 con acceso readonly', target_fixture='contract')
def given_bb_acc_09(request, base_url):
    return prepare('BB-ACC-09', request, base_url)

@when('/ · close_a11y · #accessibility-panel')
def when_bb_acc_09(contract):
    action(contract, 'BB-ACC-09')

@then('Cerrar menú de accesibilidad')
def then_bb_acc_09(contract):
    verify(contract, 'BB-ACC-09')

@given('el caso BB-ACC-10 con acceso readonly', target_fixture='contract')
def given_bb_acc_10(request, base_url):
    return prepare('BB-ACC-10', request, base_url)

@when('Cámaras · modal_focus · #name')
def when_bb_acc_10(contract):
    action(contract, 'BB-ACC-10')

@then('Registrar cámara (BB-ACC-10)')
def then_bb_acc_10(contract):
    verify(contract, 'BB-ACC-10')

@given('el caso BB-DET-03 con acceso readonly', target_fixture='contract')
def given_bb_det_03(request, base_url):
    return prepare('BB-DET-03', request, base_url)

@when('Detecciones · dates · .filters input[type=date]')
def when_bb_det_03(contract):
    action(contract, 'BB-DET-03')

@then('2026-12-07;2026-12-06')
def then_bb_det_03(contract):
    verify(contract, 'BB-DET-03')

@given('el caso BB-DET-04 con acceso readonly', target_fixture='contract')
def given_bb_det_04(request, base_url):
    return prepare('BB-DET-04', request, base_url)

@when('Detecciones · empty_search · .filters input[placeholder]')
def when_bb_det_04(contract):
    action(contract, 'BB-DET-04')

@then('No hay detecciones para los filtros seleccionados.')
def then_bb_det_04(contract):
    verify(contract, 'BB-DET-04')

@given('el caso BB-ALT-03 con acceso readonly', target_fixture='contract')
def given_bb_alt_03(request, base_url):
    return prepare('BB-ALT-03', request, base_url)

@when('Eventos y alertas · empty_search · .event-filters input')
def when_bb_alt_03(contract):
    action(contract, 'BB-ALT-03')

@then('No hay eventos para estos filtros')
def then_bb_alt_03(contract):
    verify(contract, 'BB-ALT-03')

@given('el caso BB-LOG-03 con acceso readonly', target_fixture='contract')
def given_bb_log_03(request, base_url):
    return prepare('BB-LOG-03', request, base_url)

@when('Registros del servicio · has_options · .log-filters select')
def when_bb_log_03(contract):
    action(contract, 'BB-LOG-03')

@then('all;INFO;WARNING;ERROR')
def then_bb_log_03(contract):
    verify(contract, 'BB-LOG-03')

@given('el caso BB-ALT-04 con acceso readonly', target_fixture='contract')
def given_bb_alt_04(request, base_url):
    return prepare('BB-ALT-04', request, base_url)

@when('Eventos y alertas · options · .event-filters label:nth-child(2) select')
def when_bb_alt_04(contract):
    action(contract, 'BB-ALT-04')

@then('all;active;closed;interrupted')
def then_bb_alt_04(contract):
    verify(contract, 'BB-ALT-04')

@given('el caso BB-MON-02 con acceso camera', target_fixture='contract')
def given_bb_mon_02(request, base_url):
    return prepare('BB-MON-02', request, base_url)

@when('Monitoreo en vivo · player · Ocultar')
def when_bb_mon_02(contract):
    action(contract, 'BB-MON-02')

@then('Ocultar')
def then_bb_mon_02(contract):
    verify(contract, 'BB-MON-02')

@given('el caso BB-MON-03 con acceso camera', target_fixture='contract')
def given_bb_mon_03(request, base_url):
    return prepare('BB-MON-03', request, base_url)

@when('Monitoreo en vivo · player · Mostrar')
def when_bb_mon_03(contract):
    action(contract, 'BB-MON-03')

@then('Mostrar')
def then_bb_mon_03(contract):
    verify(contract, 'BB-MON-03')

@given('el caso BB-MON-04 con acceso camera', target_fixture='contract')
def given_bb_mon_04(request, base_url):
    return prepare('BB-MON-04', request, base_url)

@when('Monitoreo en vivo · player · Abrir original')
def when_bb_mon_04(contract):
    action(contract, 'BB-MON-04')

@then('Abrir original')
def then_bb_mon_04(contract):
    verify(contract, 'BB-MON-04')
