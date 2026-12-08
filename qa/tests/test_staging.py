import os
import pytest
from pytest_bdd import given, parsers, scenarios, then, when

from qa.pages.staging import Staging

scenarios('../features/staging.feature')


@pytest.fixture
def staging_page(driver, base_url, metrics, request):
    return Staging(driver, base_url, metrics, request.node.case_id)


@given(parsers.parse('un entorno aislado configurado para "{case}"'))
def configured(case):
    for key in Staging.required.get(case, ()):
        if not os.getenv(key):
            pytest.skip(f'BLOQUEADO: falta configurar {key}')


@when(parsers.parse('realizo la operación "{case}" como "{role}"'))
def operation(staging_page, case, role):
    staging_page.authenticate(role)
    staging_page.perform(case)


@then(parsers.parse('compruebo el resultado esperado de "{case}"'))
def verify(staging_page, case):
    staging_page.verify(case)

@given('el caso BB-INV-02 con acceso anonimo')
def given_bb_inv_02():
    configured('BB-INV-02')

@when('Ticket emitido para cuenta sintética')
def when_bb_inv_02(staging_page):
    operation(staging_page, 'BB-INV-02', 'anonimo')

@then('Presenta el formulario de aceptación.')
def then_bb_inv_02(staging_page):
    verify(staging_page, 'BB-INV-02')

@given('el caso BB-USER-01 con acceso admin')
def given_bb_user_01():
    configured('BB-USER-01')

@when('Sesión administrador de pruebas, /users')
def when_bb_user_01(staging_page):
    operation(staging_page, 'BB-USER-01', 'admin')

@then('Muestra inventario y formulario de invitación.')
def then_bb_user_01(staging_page):
    verify(staging_page, 'BB-USER-01')

@given('el caso BB-USER-02 con acceso operator')
def given_bb_user_02():
    configured('BB-USER-02')

@when('Sesión operador de pruebas, /users')
def when_bb_user_02(staging_page):
    operation(staging_page, 'BB-USER-02', 'operator')

@then('Muestra acceso denegado sin formulario de invitación.')
def then_bb_user_02(staging_page):
    verify(staging_page, 'BB-USER-02')

@given('el caso BB-CAM-01 con acceso admin')
def given_bb_cam_01():
    configured('BB-CAM-01')

@when('Nombre de 99 caracteres, fuente HTTPS de prueba')
def when_bb_cam_01(staging_page):
    operation(staging_page, 'BB-CAM-01', 'admin')

@then('El registro válido aparece en inventario.')
def then_bb_cam_01(staging_page):
    verify(staging_page, 'BB-CAM-01')

@given('el caso BB-CAM-02 con acceso admin')
def given_bb_cam_02():
    configured('BB-CAM-02')

@when('Nombre de 100 caracteres, fuente HTTPS de prueba')
def when_bb_cam_02(staging_page):
    operation(staging_page, 'BB-CAM-02', 'admin')

@then('El registro válido aparece en inventario. (BB-CAM-02)')
def then_bb_cam_02(staging_page):
    verify(staging_page, 'BB-CAM-02')

@given('el caso BB-CAM-03 con acceso admin')
def given_bb_cam_03():
    configured('BB-CAM-03')

@when('Nombre de 101 caracteres inyectado en el formulario para probar su validación')
def when_bb_cam_03(staging_page):
    operation(staging_page, 'BB-CAM-03', 'admin')

@then('Rechaza la entrada y conserva el formulario.')
def then_bb_cam_03(staging_page):
    verify(staging_page, 'BB-CAM-03')

@given('el caso BB-CAM-04 con acceso operator')
def given_bb_cam_04():
    configured('BB-CAM-04')

@when('Nombre vacío y URL HTTPS sintética')
def when_bb_cam_04(staging_page):
    operation(staging_page, 'BB-CAM-04', 'operator')

@then('Marca el nombre y vincula un mensaje accesible.')
def then_bb_cam_04(staging_page):
    verify(staging_page, 'BB-CAM-04')

@given('el caso BB-CAM-05 con acceso operator')
def given_bb_cam_05():
    configured('BB-CAM-05')

@when('Fuente HTTP sintética')
def when_bb_cam_05(staging_page):
    operation(staging_page, 'BB-CAM-05', 'operator')

@then('Marca la URL y conserva el formulario.')
def then_bb_cam_05(staging_page):
    verify(staging_page, 'BB-CAM-05')

@given('el caso BB-CAM-06 con acceso operator')
def given_bb_cam_06():
    configured('BB-CAM-06')

@when('URL HTTPS con marcadores ficticios de credenciales')
def when_bb_cam_06(staging_page):
    operation(staging_page, 'BB-CAM-06', 'operator')

@then('Rechaza la URL y vincula el error al campo.')
def then_bb_cam_06(staging_page):
    verify(staging_page, 'BB-CAM-06')

@given('el caso BB-CAM-07 con acceso operator')
def given_bb_cam_07():
    configured('BB-CAM-07')

@when('Nombre con tres espacios y URL HTTPS sintética')
def when_bb_cam_07(staging_page):
    operation(staging_page, 'BB-CAM-07', 'operator')

@then('Al recortar espacios, el campo se marca obligatorio.')
def then_bb_cam_07(staging_page):
    verify(staging_page, 'BB-CAM-07')

@given('el caso BB-CAM-08 con acceso operator')
def given_bb_cam_08():
    configured('BB-CAM-08')

@when('URL HTTPS sin segmento de fuente')
def when_bb_cam_08(staging_page):
    operation(staging_page, 'BB-CAM-08', 'operator')

@then('Error accesible en URL y formulario abierto.')
def then_bb_cam_08(staging_page):
    verify(staging_page, 'BB-CAM-08')

@given('el caso BB-CAM-09 con acceso operator')
def given_bb_cam_09():
    configured('BB-CAM-09')

@when('Segmento de fuente con punto')
def when_bb_cam_09(staging_page):
    operation(staging_page, 'BB-CAM-09', 'operator')

@then('Error accesible en URL y formulario abierto. (BB-CAM-09)')
def then_bb_cam_09(staging_page):
    verify(staging_page, 'BB-CAM-09')

@given('el caso BB-CAM-12 con acceso admin')
def given_bb_cam_12():
    configured('BB-CAM-12')

@when('{"name": "QA", "url": ""}')
def when_bb_cam_12(staging_page):
    operation(staging_page, 'BB-CAM-12', 'admin')

@then('Ingresa una dirección HTTPS válida.')
def then_bb_cam_12(staging_page):
    verify(staging_page, 'BB-CAM-12')

@given('el caso BB-CAM-13 con acceso admin')
def given_bb_cam_13():
    configured('BB-CAM-13')

@when('{"name": "QA", "url": "no-es-una-url"}')
def when_bb_cam_13(staging_page):
    operation(staging_page, 'BB-CAM-13', 'admin')

@then('Ingresa una dirección HTTPS válida. (BB-CAM-13)')
def then_bb_cam_13(staging_page):
    verify(staging_page, 'BB-CAM-13')

@given('el caso BB-CAM-14 con acceso admin')
def given_bb_cam_14():
    configured('BB-CAM-14')

@when('{"name": "QA", "url": "https://media.example.test/aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"}')
def when_bb_cam_14(staging_page):
    operation(staging_page, 'BB-CAM-14', 'admin')

@then('identificador de cámara válido')
def then_bb_cam_14(staging_page):
    verify(staging_page, 'BB-CAM-14')

@given('el caso BB-MON-01 con acceso operator')
def given_bb_mon_01():
    configured('BB-MON-01')

@when('Fuente sintética y worker aislado')
def when_bb_mon_01(staging_page):
    operation(staging_page, 'BB-MON-01', 'operator')

@then('El panel actualiza el estado operativo al iniciar el análisis.')
def then_bb_mon_01(staging_page):
    verify(staging_page, 'BB-MON-01')

@given('el caso BB-DET-01 con acceso operator')
def given_bb_det_01():
    configured('BB-DET-01')

@when('Clase con cero filas en el conjunto sembrado')
def when_bb_det_01(staging_page):
    operation(staging_page, 'BB-DET-01', 'operator')

@then('Muestra estado vacío, sin mensaje de caída.')
def then_bb_det_01(staging_page):
    verify(staging_page, 'BB-DET-01')

@given('el caso BB-ALT-01 con acceso operator')
def given_bb_alt_01():
    configured('BB-ALT-01')

@when('Cámara y estado interrumpido con datos sembrados')
def when_bb_alt_01(staging_page):
    operation(staging_page, 'BB-ALT-01', 'operator')

@then('Cada fila corresponde a cámara y estado; el evento no figura activo.')
def then_bb_alt_01(staging_page):
    verify(staging_page, 'BB-ALT-01')

@given('el caso BB-EVI-01 con acceso operator')
def given_bb_evi_01():
    configured('BB-EVI-01')

@when('Evento sintético con clip preparado')
def when_bb_evi_01(staging_page):
    operation(staging_page, 'BB-EVI-01', 'operator')

@then('Abre el detalle y permite reproducir la evidencia.')
def then_bb_evi_01(staging_page):
    verify(staging_page, 'BB-EVI-01')

@given('el caso BB-LOG-01 con acceso operator')
def given_bb_log_01():
    configured('BB-LOG-01')

@when('Filtro ERROR con registros sembrados')
def when_bb_log_01(staging_page):
    operation(staging_page, 'BB-LOG-01', 'operator')

@then('Solo muestra registros del nivel ERROR.')
def then_bb_log_01(staging_page):
    verify(staging_page, 'BB-LOG-01')

@given('el caso BB-ACC-01 con acceso operator')
def given_bb_acc_01():
    configured('BB-ACC-01')

@when('Diálogo abierto en panel de prueba y tecla Escape')
def when_bb_acc_01(staging_page):
    operation(staging_page, 'BB-ACC-01', 'operator')

@then('Cierra el diálogo y devuelve el foco a su disparador.')
def then_bb_acc_01(staging_page):
    verify(staging_page, 'BB-ACC-01')

@given('el caso BB-NAV-01 con acceso operator')
def given_bb_nav_01():
    configured('BB-NAV-01')

@when('Cambiar a cámaras y regresar al resumen')
def when_bb_nav_01(staging_page):
    operation(staging_page, 'BB-NAV-01', 'operator')

@then('El resumen y su opción de navegación quedan activos.')
def then_bb_nav_01(staging_page):
    verify(staging_page, 'BB-NAV-01')

@given('el caso BB-ACC-02 con acceso operator')
def given_bb_acc_02():
    configured('BB-ACC-02')

@when('Alternar contraste dos veces')
def when_bb_acc_02(staging_page):
    operation(staging_page, 'BB-ACC-02', 'operator')

@then('El control expone y restaura su estado.')
def then_bb_acc_02(staging_page):
    verify(staging_page, 'BB-ACC-02')

@given('el caso BB-DET-02 con acceso operator')
def given_bb_det_02():
    configured('BB-DET-02')

@when('Combinar fecha inicial y clase robo')
def when_bb_det_02(staging_page):
    operation(staging_page, 'BB-DET-02', 'operator')

@then('Conserva ambos filtros y muestra filas coherentes o vacío.')
def then_bb_det_02(staging_page):
    verify(staging_page, 'BB-DET-02')

@given('el caso BB-ALT-02 con acceso operator')
def given_bb_alt_02():
    configured('BB-ALT-02')

@when('Combinar interrumpido y robo')
def when_bb_alt_02(staging_page):
    operation(staging_page, 'BB-ALT-02', 'operator')

@then('Las filas visibles coinciden o se muestra el estado vacío.')
def then_bb_alt_02(staging_page):
    verify(staging_page, 'BB-ALT-02')

@given('el caso BB-LOG-02 con acceso operator')
def given_bb_log_02():
    configured('BB-LOG-02')

@when('Combinar nivel ERROR y una búsqueda sintética')
def when_bb_log_02(staging_page):
    operation(staging_page, 'BB-LOG-02', 'operator')

@then('Muestra el estado vacío conservando el nivel.')
def then_bb_log_02(staging_page):
    verify(staging_page, 'BB-LOG-02')
