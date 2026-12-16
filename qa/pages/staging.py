import os
from time import perf_counter_ns
from urllib.parse import urlsplit
from uuid import uuid4

import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import Select, WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import StaleElementReferenceException, TimeoutException


class Staging:
    required = {
        'BB-INV-02': ('SENTRIX_TEST_INVITE_URL',),
        'BB-CAM-01': ('SENTRIX_TEST_CAMERA_URL',),
        'BB-CAM-02': ('SENTRIX_TEST_CAMERA_URL',),
        'BB-CAM-03': ('SENTRIX_TEST_CAMERA_URL',),
        'BB-MON-01': ('SENTRIX_TEST_CAMERA_LABEL',),
        'BB-ALT-01': ('SENTRIX_TEST_CAMERA_ID',),
        'BB-EVI-01': ('SENTRIX_TEST_EVENT_LABEL',),
        'BB-DET-01': ('SENTRIX_TEST_EMPTY_CLASS',),
    }

    def __init__(self, driver, base, metrics, case):
        self.driver, self.base, self.metrics, self.case = driver, base, metrics, case
        self.wait = WebDriverWait(driver, 20)

    def find(self, selector):
        return self.wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, selector)), message=f'{self.case}: elemento visible requerido: {selector}')

    def words(self, text, tag='*'):
        return self.wait.until(EC.visibility_of_element_located(
            (By.XPATH, f'//{tag}[contains(normalize-space(.), {self.literal(text)})]')))

    @staticmethod
    def literal(text):
        if "'" not in text:
            return "'" + text + "'"
        return 'concat(' + ', "\'", '.join("'" + part + "'" for part in text.split("'")) + ')'

    def origin(self, url):
        parsed = urlsplit(url)
        return parsed.scheme, parsed.hostname, parsed.port

    def same_origin(self, url):
        return self.origin(url) == self.origin(self.base)

    def navigate(self, path):
        with self.metrics.measure(self.case, 'navigation'):
            self.driver.get(self.base + path)

    def authenticate(self, role):
        if role == 'anonimo':
            return
        if os.getenv('QA_LOCAL_FIXTURES') == '1' and urlsplit(self.base).hostname == '127.0.0.1':
            if role != 'admin':
                pytest.skip('BLOQUEADO: el fixture local solo representa al administrador.')
            self.navigate('/')
            self.find('nav[aria-label="Navegación principal"]')
            self.find('a[href="/users"]')
            return
        prefix = 'SENTRIX_TEST_' + role.upper()
        email, password = (os.getenv(prefix + suffix) for suffix in ('_EMAIL', '_PASSWORD'))
        readonly = os.getenv('QA_DEPLOYED_READONLY') == '1' and self.base.rstrip('/') == 'https://www.sentrixsurveillance.tech'
        if readonly:
            email = os.getenv('QA_' + role.upper() + '_EMAIL')
            password = os.getenv('QA_' + role.upper() + '_PASSWORD')
            if role == 'operator':
                email = email or os.getenv('QA_EMAIL')
                password = password or os.getenv('QA_PASSWORD')
        if not email or not password:
            pytest.skip(f'BLOQUEADO: faltan credenciales exclusivas para {role}')

        if readonly and getattr(self.driver, 'sentrix_qa_authenticated', False):
            if getattr(self.driver, 'sentrix_qa_role', None) != role:
                pytest.skip('BLOQUEADO: se requiere un navegador separado para este rol.')
            self.navigate('/')
            try:
                self.wait.until(lambda d: self.same_origin(d.current_url) and (
                    urlsplit(d.current_url).path == '/sign-in' or
                    d.find_elements(By.CSS_SELECTOR, 'nav[aria-label="Navegación principal"]')))
            except TimeoutException:
                self.driver.sentrix_qa_authenticated = False
                raise
            if urlsplit(self.driver.current_url).path != '/sign-in':
                self.find('nav[aria-label="Navegación principal"]')
                self.verify_readonly_role(role)
                return
            self.driver.sentrix_qa_authenticated = False

        self.navigate('/sign-in')
        with self.metrics.measure(self.case, 'sign_in'):
            identity = self.find('input[name="identifier"], input[type="email"]')
            if not self.same_origin(self.driver.current_url):
                pytest.skip('BLOQUEADO: el ingreso cambió a un origen no autorizado.')
            identity.clear()
            identity.send_keys(email, Keys.ENTER)
            password_input = self.find('input[type="password"]')
            if not self.same_origin(self.driver.current_url):
                pytest.skip('BLOQUEADO: el formulario de contraseña cambió de origen.')
            password_input.send_keys(password, Keys.ENTER)
            self.wait.until(lambda d: self.same_origin(d.current_url) and (
                urlsplit(d.current_url).path == '/' or
                d.find_elements(By.CSS_SELECTOR, 'input[autocomplete="one-time-code"]')))
            if urlsplit(self.driver.current_url).path != '/':
                print('Completa la verificación de Clerk en el navegador.')
                try:
                    WebDriverWait(self.driver, 180).until(lambda d: self.same_origin(d.current_url)
                                                         and urlsplit(d.current_url).path == '/')
                except TimeoutException:
                    pytest.skip('BLOQUEADO: no se completó la verificación manual.')
            self.find('nav[aria-label="Navegación principal"]')
            if readonly:
                self.verify_readonly_role(role)
                self.driver.sentrix_qa_role = role
                self.driver.sentrix_qa_authenticated = True

    def verify_readonly_role(self, role):
        actual = 'admin' if self.driver.find_elements(By.CSS_SELECTOR, 'a[href="/users"]') else 'operator'
        if actual != role:
            pytest.skip(f'BLOQUEADO: el rol visible de la cuenta no corresponde al escenario ({role}).')

    def menu(self, name):
        self.find(f'nav[aria-label="Navegación principal"] button[aria-label="{name}"]').click()

    def perform(self, case):
        if case != 'BB-INV-02' and not self.same_origin(self.driver.current_url):
            pytest.skip('BLOQUEADO: la operación quedó fuera del origen aislado.')
        if case in {'BB-INV-02', 'BB-MON-01', 'BB-CAM-01', 'BB-CAM-02', 'BB-CAM-03',
                    'BB-CAM-04', 'BB-CAM-05', 'BB-CAM-06', 'BB-CAM-07', 'BB-CAM-08',
                    'BB-CAM-09', 'BB-CAM-12', 'BB-CAM-13', 'BB-CAM-14'}:
            host = urlsplit(self.base).hostname
            if not (os.getenv('SENTRIX_ENV', '').lower() == 'staging'
                    and os.getenv('SENTRIX_ENABLE_MUTATIONS') == '1'
                    and host and host == os.getenv('SENTRIX_STAGING_HOST')
                    and host not in {'www.sentrixsurveillance.tech', 'sentrixsurveillance.tech',
                                     'sentryx-surveillance.vercel.app'}):
                pytest.skip('BLOQUEADO: operación reservada a QA aislado.')
        self.started = perf_counter_ns()
        if case == 'BB-INV-02':
            url = os.environ['SENTRIX_TEST_INVITE_URL']
            if not self.same_origin(url) or urlsplit(url).path != '/accept-invitation':
                pytest.skip('BLOQUEADO: invitación fuera del origen aislado.')
            self.driver.get(url)
        elif case.startswith('BB-USER'):
            self.navigate('/users')
        elif case == 'BB-NAV-01':
            self.menu('Cámaras')
            self.words('Inventario de cámaras', 'h2')
            self.menu('Resumen general')
        elif case == 'BB-ACC-02':
            self.words('Accesibilidad', 'button').click()
            self.contrast = self.find('button[aria-label*="contraste reforzado"]')
            self.previous = self.contrast.get_attribute('aria-pressed')
            self.contrast.click()
        elif case == 'BB-DET-02':
            self.menu('Detecciones')
            Select(self.find('main select')).select_by_value('robo')
            self.find('input[type="date"]').send_keys('12012026')
        elif case == 'BB-ALT-02':
            self.menu('Eventos y alertas')
            Select(self.find('.event-filters label:nth-child(2) select')).select_by_value('interrupted')
            self.find('.event-filters input').send_keys('robo')
        elif case == 'BB-LOG-02':
            self.menu('Registros del servicio')
            Select(self.find('.log-filters select')).select_by_value('ERROR')
            self.find('.log-filters input').send_keys('QA-sin-coincidencia-' + uuid4().hex)
        elif case.startswith('BB-CAM') or case == 'BB-ACC-01':
            self.menu('Cámaras')
            self.trigger = self.find('main .page-head button')
            self.trigger.click()
            if case == 'BB-ACC-01':
                self.find('#name').send_keys(Keys.ESCAPE)
                return
            negative = {
                'BB-CAM-04': ('', 'https://media.example.test/source'),
                'BB-CAM-05': ('QA', 'http://media.example.test/source'),
                'BB-CAM-06': ('QA', 'https://fixture:fixture@media.example.test/source'),
                'BB-CAM-07': ('   ', 'https://media.example.test/source'),
                'BB-CAM-08': ('QA', 'https://media.example.test/'),
                'BB-CAM-09': ('QA', 'https://media.example.test/source.invalid'),
                'BB-CAM-12': ('QA', ''),
                'BB-CAM-13': ('QA', 'no-es-una-url'),
                'BB-CAM-14': ('QA', 'https://media.example.test/' + 'a' * 65),
            }
            if case in negative:
                name, url = negative[case]
                self.find('#name').send_keys(name)
                if url:
                    self.find('#url').send_keys(url)
                self.find('form button[type="submit"]').click()
                return
            count = {'BB-CAM-01': 99, 'BB-CAM-02': 100, 'BB-CAM-03': 101}[case]
            self.name = ('QA-' + uuid4().hex).ljust(count, 'x')
            field = self.find('#name')
            if count == 101:
                # The native limit normally stops typing. Exercise Svelte validation
                # with a pasted value supplied by the browser automation harness.
                self.driver.execute_script("arguments[0].value=arguments[1]; arguments[0].dispatchEvent(new Event('input',{bubbles:true}));", field, self.name)
            else:
                field.send_keys(self.name)
            self.find('#url').send_keys(os.environ['SENTRIX_TEST_CAMERA_URL'])
            self.find('form button[type="submit"]').click()
        elif case == 'BB-MON-01':
            self.menu('Cámaras')
            self.find(f'button[aria-label="Reintentar IA en {os.environ["SENTRIX_TEST_CAMERA_LABEL"]}"]').click()
        elif case == 'BB-DET-01':
            self.menu('Detecciones')
            Select(self.find('select')).select_by_value(os.environ['SENTRIX_TEST_EMPTY_CLASS'])
        elif case in {'BB-ALT-01', 'BB-EVI-01'}:
            self.menu('Eventos y alertas')
            if case == 'BB-ALT-01':
                selectors = self.wait.until(lambda d: d.find_elements(By.CSS_SELECTOR, '.event-filters select') or False)
                Select(selectors[0]).select_by_value(os.environ['SENTRIX_TEST_CAMERA_ID'])
                Select(selectors[1]).select_by_value('interrupted')
            else:
                title = self.words(os.environ['SENTRIX_TEST_EVENT_LABEL'], 'h3')
                title.find_element(By.XPATH, './ancestor::article').find_element(By.TAG_NAME, 'button').click()
        elif case == 'BB-LOG-01':
            self.menu('Registros del servicio')
            Select(self.find('.log-filters select')).select_by_value('ERROR')

    def verify(self, case):
        status = 'failed'
        try:
            self._verify(case)
            status = 'passed'
        finally:
            self.metrics.record(case, 'functional_operation', perf_counter_ns() - self.started, status)

    def _stable_log_levels(self):
        """Read a fresh post-filter snapshot; Reactivity can replace log rows."""
        try:
            levels = [element.text for element in self.driver.find_elements(By.CSS_SELECTOR, '.log-level')]
            return levels or None
        except StaleElementReferenceException:
            return None

    def _verify(self, case):
        if case == 'BB-NAV-01':
            self.words('Resumen general', 'h1')
            assert self.find('nav button[aria-current="page"]').get_attribute('aria-label') == 'Resumen general'
        elif case == 'BB-ACC-02':
            self.wait.until(lambda _: self.contrast.get_attribute('aria-pressed') != self.previous)
            self.contrast.click()
            self.wait.until(lambda _: self.contrast.get_attribute('aria-pressed') == self.previous)
        elif case == 'BB-DET-02':
            assert Select(self.find('main select')).first_selected_option.get_attribute('value') == 'robo'
            assert self.find('input[type="date"]').get_attribute('value')
            def snapshot(d):
                try:
                    body = d.find_element(By.CSS_SELECTOR, 'tbody')
                    if 'Consultando detecciones' in body.text:
                        return False
                    texts = [row.text.lower() for row in d.find_elements(By.CSS_SELECTOR, 'tbody tr:has(td strong)')]
                    return texts or ['']
                except StaleElementReferenceException:
                    return False
            texts = self.wait.until(snapshot)
            if texts == ['']:
                self.words('No hay detecciones para los filtros seleccionados.', 'td')
            else:
                assert all('robo' in text for text in texts)
        elif case == 'BB-ALT-02':
            assert self.find('.event-filters input').get_attribute('value') == 'robo'
            assert Select(self.find('.event-filters label:nth-child(2) select')).first_selected_option.get_attribute('value') == 'interrupted'
            def matching(d):
                return d.execute_script("""
                    const view=document.querySelector('.alerts-view');
                    if(!view || view.querySelector('.refresh-button')?.disabled) return false;
                    if(view.querySelector('[role=alert]')) return false;
                    const rows=[...view.querySelectorAll('.event-card')];
                    return rows.length ? rows.every(r=>r.classList.contains('interrupted') && r.querySelector('h3')?.textContent.toLowerCase().includes('robo')) :
                        view.querySelector('.empty h3')?.textContent.includes('No hay eventos para estos filtros');
                """)
            self.wait.until(matching, message='BB-ALT-02: resultados no corresponden a estado interrumpido y clasificación robo')
        elif case == 'BB-LOG-02':
            self.words('No hay registros en inference_logs para los filtros seleccionados.', 'td')
            assert Select(self.find('.log-filters select')).first_selected_option.get_attribute('value') == 'ERROR'
        elif case == 'BB-INV-02':
            self.find('input[type="password"], input[name="firstName"], input[name="emailAddress"]')
        elif case == 'BB-USER-01':
            self.words('Invitar usuario', 'h2')
            self.words('Usuarios registrados', 'h2')
        elif case == 'BB-USER-02':
            self.find('main [role="alert"]')
            assert 'Acceso denegado' in self.find('main [role="alert"]').text
            assert not self.driver.find_elements(By.CSS_SELECTOR, 'form')
        elif case in {'BB-CAM-01', 'BB-CAM-02'}:
            row = self.words(self.name, 'tr')
            try:
                assert self.name in row.text
            finally:
                row.find_element(By.CSS_SELECTOR, 'button[aria-label^="Eliminar "]').click()
                self.wait.until(EC.alert_is_present()).accept()
                self.wait.until(EC.staleness_of(row))
        elif case == 'BB-CAM-03':
            self.words('El nombre debe tener como máximo 100 caracteres.')
            assert self.find('#name').get_attribute('value') == self.name
        elif case in {'BB-CAM-04', 'BB-CAM-05', 'BB-CAM-06', 'BB-CAM-07', 'BB-CAM-08', 'BB-CAM-09',
                      'BB-CAM-12', 'BB-CAM-13', 'BB-CAM-14'}:
            field, message = {
                'BB-CAM-04': ('name', 'Ingresa el nombre de la cámara.'),
                'BB-CAM-05': ('url', 'La dirección debe utilizar HTTPS.'),
                'BB-CAM-06': ('url', 'sin credenciales'),
                'BB-CAM-07': ('name', 'Ingresa el nombre de la cámara.'),
                'BB-CAM-08': ('url', 'identificador de cámara válido'),
                'BB-CAM-09': ('url', 'identificador de cámara válido'),
                'BB-CAM-12': ('url', 'Ingresa una dirección HTTPS válida.'),
                'BB-CAM-13': ('url', 'Ingresa una dirección HTTPS válida.'),
                'BB-CAM-14': ('url', 'identificador de cámara válido'),
            }[case]
            control = self.find('#' + field)
            assert control.get_attribute('aria-invalid') == 'true'
            assert message in self.find('#' + control.get_attribute('aria-describedby')).text
            assert self.find('[role="dialog"]').is_displayed()
        elif case == 'BB-MON-01':
            row = self.words(os.environ['SENTRIX_TEST_CAMERA_LABEL'], 'tr')
            self.wait.until(lambda _: 'En análisis' in row.text)
        elif case == 'BB-DET-01':
            self.words('No hay detecciones para los filtros seleccionados.', 'td')
        elif case == 'BB-ALT-01':
            self.wait.until(lambda d: d.find_elements(By.CSS_SELECTOR, 'article.interrupted') or False)
            assert all('interrupted' in row.get_attribute('class').split()
                       and os.environ['SENTRIX_TEST_CAMERA_ID'] in row.text
                       for row in self.driver.find_elements(By.CSS_SELECTOR, 'article.event-card'))
        elif case == 'BB-EVI-01':
            video = self.find('[role="dialog"] video')
            self.wait.until(lambda d: d.execute_script('return arguments[0].readyState >= 2', video))
            self.driver.execute_script('arguments[0].muted=true; arguments[0].play()', video)
            self.wait.until(lambda d: d.execute_script('return arguments[0].currentTime > 0', video))
        elif case == 'BB-LOG-01':
            levels = self.wait.until(lambda _: self._stable_log_levels())
            assert 'ERROR' in levels
            assert all(level == 'ERROR' for level in levels)
        elif case == 'BB-ACC-01':
            self.wait.until(EC.invisibility_of_element_located((By.CSS_SELECTOR, '[role="dialog"]')))
            self.wait.until(lambda driver: driver.switch_to.active_element == self.trigger)
