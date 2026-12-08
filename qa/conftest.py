from __future__ import annotations

import json
import os
import re
import platform
from importlib.metadata import version
from time import perf_counter_ns
from datetime import datetime, timezone
from pathlib import Path

import allure
import pytest
# Selenium Manager is imported by Selenium. Configure its cache before that import so
# it never attempts to write to the developer's protected home profile.
_ROOT = Path(__file__).resolve().parent
os.environ.setdefault('SE_CACHE_PATH', str(_ROOT / 'artifacts' / '.selenium-cache'))
from selenium import webdriver
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.firefox.options import Options as FirefoxOptions

from qa.instrumentation.metrics import MetricsCollector
from qa.pages.sign_in_page import SignInPage
from qa.instrumentation.preflight import check
from qa.instrumentation.browser_video import BrowserVideo
from selenium.common.exceptions import SessionNotCreatedException, NoSuchDriverException

ROOT = _ROOT
READ_ONLY_ADMIN_CASES = frozenset({'BB-USR-03', 'BB-USR-04', 'BB-USR-05', 'BB-USR-06', 'BB-USR-07'})
PUBLIC_QA_URL = 'https://www.sentrixsurveillance.tech'
RUN_ID = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
RUN_DIR = ROOT / 'artifacts' / RUN_ID
SELENIUM_CACHE = ROOT / 'artifacts' / '.selenium-cache'


class Evidence:
    def __init__(self, run_dir: Path) -> None:
        self.run_dir = run_dir
        self.run_dir.mkdir(parents=True, exist_ok=True)

    def capture(self, driver, case_id: str, step: str) -> Path:
        target = self.run_dir / f'{case_id}_{step}.png'
        driver.save_screenshot(str(target))
        allure.attach.file(str(target), name=f'{case_id} — {step}', attachment_type=allure.attachment_type.PNG)
        return target

    def capture_console(self, driver, case_id: str) -> Path | None:
        try:
            entries = driver.get_log('browser')
        except Exception:
            return None
        target = self.run_dir / f'{case_id}_browser-console.json'
        entries = [{'level': entry.get('level'), 'timestamp': entry.get('timestamp'),
                    'source': entry.get('source')} for entry in entries
                   if entry.get('level') in {'WARNING', 'SEVERE'}]
        target.write_text(json.dumps(entries, ensure_ascii=False, indent=2), encoding='utf-8')
        allure.attach.file(str(target), name=f'{case_id} — consola del navegador', attachment_type=allure.attachment_type.JSON)
        return target


def pytest_configure(config):
    config.addinivalue_line('markers', 'production_safe: caso no destructivo para producción')
    config.addinivalue_line('markers', 'staging: caso que requiere un entorno aislado')
    RUN_DIR.parent.mkdir(parents=True, exist_ok=True)
    RUN_DIR.mkdir(exist_ok=True)
    config._sentrix_started = perf_counter_ns()
    SELENIUM_CACHE.mkdir(parents=True, exist_ok=True)
    # Selenium Manager y Chrome no deben escribir en el perfil personal de quien ejecuta QA.
    os.environ.setdefault('SE_CACHE_PATH', str(SELENIUM_CACHE))
    allure_dir = config.getoption('allure_report_dir', default=None)
    if allure_dir:
        destination = Path(allure_dir)
        destination.mkdir(parents=True, exist_ok=True)
        (destination / 'sentrix-run.txt').write_text(RUN_ID, encoding='utf-8')
        from urllib.parse import urlsplit
        properties = {
            'OS': platform.platform(), 'Python': platform.python_version(),
            'Browser': os.getenv('SENTRIX_BROWSER', 'chrome'),
            'Target host': urlsplit(base_target()).hostname or 'unknown',
            'Environment': 'local fixture' if os.getenv('QA_LOCAL_FIXTURES') == '1' else 'deployed / configured QA',
            'UTC': RUN_ID,
            **{name: version(name) for name in ('selenium', 'pytest', 'pytest-bdd', 'allure-pytest')},
        }
        (destination / 'environment.properties').write_text(
            ''.join(f'{key}={value}\n' for key, value in properties.items()), encoding='utf-8')
        (destination / 'executor.json').write_text(json.dumps({
            'name': 'SentriX QA', 'type': 'local', 'buildName': RUN_ID, 'reportName': 'SentriX Surveillance'
        }), encoding='utf-8')


def pytest_collection_modifyitems(config, items):
    environment = os.getenv('SENTRIX_ENV', 'production').lower()
    allow_mutations = os.getenv('SENTRIX_ENABLE_MUTATIONS') == '1'
    from urllib.parse import urlsplit

    target = urlsplit(base_target())
    staging_host = os.getenv('SENTRIX_STAGING_HOST', '').strip().lower()
    allowed_target = bool(staging_host and target.hostname == staging_host and target.scheme in {'http', 'https'})
    production_hosts = {'www.sentrixsurveillance.tech', 'sentrixsurveillance.tech', 'sentryx-surveillance.vercel.app'}
    allowed_target = allowed_target and target.hostname not in production_hosts
    catalog = {case['id']: case for case in json.loads((ROOT / 'specifications/campaign.json').read_text(encoding='utf-8'))}
    collected = set()
    for item in items:
        match = re.search(r'BB-?([A-Z]+)-?(\d{2})', item.name, re.I)
        item.case_id = f'BB-{match[1].upper()}-{match[2]}' if match else None
        if item.case_id:
            if item.case_id not in catalog:
                raise pytest.UsageError(f'Caso sin ficha en el catálogo: {item.case_id}')
            if item.case_id in collected:
                raise pytest.UsageError(f'Identificador de prueba repetido: {item.case_id}')
            collected.add(item.case_id)
        item.qa_role = 'admin' if catalog.get(item.case_id, {}).get('environment') == 'admin' or item.case_id == 'BB-USER-01' else 'operator'
        if 'browser_contract' in item.keywords and catalog.get(item.case_id, {}).get('environment') == 'public':
            item.add_marker(pytest.mark.production_safe)
        readonly = (os.getenv('QA_DEPLOYED_READONLY') == '1' and base_target() == PUBLIC_QA_URL
                    and item.case_id in {'BB-USER-01', 'BB-USER-02', 'BB-DET-01', 'BB-LOG-01', 'BB-ACC-01', 'BB-ALT-01',
                                         'BB-NAV-01', 'BB-NAV-02', 'BB-NAV-03', 'BB-NAV-04', 'BB-NAV-05', 'BB-NAV-06',
                                         'BB-ACC-02', 'BB-DET-02', 'BB-ALT-02', 'BB-LOG-02'} | READ_ONLY_ADMIN_CASES)
        if 'staging' in item.keywords and not readonly and not (environment == 'staging' and allow_mutations and allowed_target):
            item.add_marker(pytest.mark.skip(reason='BLOQUEADO: se requiere un entorno aislado.'))


@pytest.fixture(scope='session')
def base_url() -> str:
    return base_target()


def base_target() -> str:
    return (os.getenv('QA_BASE_URL') or os.getenv('SENTRIX_BASE_URL') or PUBLIC_QA_URL).rstrip('/')


@pytest.fixture(scope='session')
def preflight(base_url):
    from urllib.parse import urlsplit
    host = urlsplit(base_url).hostname
    approved = (os.getenv('SENTRIX_ENV') == 'staging'
                and host and host == os.getenv('SENTRIX_STAGING_HOST')
                and host not in {'sentrixsurveillance.tech', 'www.sentrixsurveillance.tech', 'sentryx-surveillance.vercel.app'})
    result = check(base_url) if base_url == PUBLIC_QA_URL or host in {'localhost', '127.0.0.1', '::1'} or approved else {
        'status': 'blocked', 'stage': 'target_not_authorized'
    }
    (RUN_DIR / 'preflight.json').write_text(json.dumps(result), encoding='utf-8')
    return result


@pytest.fixture(scope='session')
def metrics() -> MetricsCollector:
    collector = MetricsCollector(RUN_DIR)
    yield collector
    collector.flush()


@pytest.fixture(scope='session')
def evidence() -> Evidence:
    return Evidence(RUN_DIR)


@pytest.fixture(scope='session')
def readonly_browser_pool():
    """The account and cookies live only in this campaign's browser."""
    pool = {}
    yield pool
    for browser in pool.values():
        browser.quit()


@pytest.fixture
def driver(request, metrics, evidence, preflight, tmp_path, readonly_browser_pool):
    if preflight['status'] != 'ready':
        pytest.skip(f"BLOQUEADO: preflight {preflight['stage']}")
    started = perf_counter_ns()
    browser = os.getenv('SENTRIX_BROWSER', 'chrome').lower()
    reuse = (os.getenv('QA_DEPLOYED_READONLY') == '1' and base_target() == PUBLIC_QA_URL
             and 'production_safe' not in request.node.keywords)
    pool_key = (browser, getattr(request.node, 'qa_role', 'operator'))
    if reuse and pool_key in readonly_browser_pool:
        yield readonly_browser_pool[pool_key]
        return
    headless = os.getenv('SENTRIX_HEADLESS', 'true').lower() == 'true'
    if browser == 'firefox':
        options = FirefoxOptions()
        if headless: options.add_argument('-headless')
        try:
            browser_driver = webdriver.Firefox(options=options)
        except (SessionNotCreatedException, NoSuchDriverException):
            pytest.skip('BLOQUEADO: Firefox o GeckoDriver no disponible.')
    elif browser == 'edge':
        options = webdriver.EdgeOptions()
        if headless:
            options.add_argument('--headless=new')
        options.add_argument(f'--user-data-dir={RUN_DIR / ("edge-" + (request.node.case_id or request.node.name))}')
        try:
            browser_driver = webdriver.Edge(options=options)
        except (SessionNotCreatedException, NoSuchDriverException):
            pytest.skip('BLOQUEADO: Edge o EdgeDriver no disponible.')
    else:
        options = ChromeOptions()
        chrome_binary = Path(r'C:/Program Files/Google/Chrome/Application/chrome.exe')
        if chrome_binary.exists():
            options.binary_location = str(chrome_binary)
        if headless: options.add_argument('--headless=new')
        options.add_argument('--window-size=1440,1000')
        profile = tmp_path / 'chrome-profile'
        options.add_argument(f'--user-data-dir={profile}')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--disable-gpu')
        if os.getenv('SENTRIX_CHROME_NO_SANDBOX') == '1':
            options.add_argument('--no-sandbox')
        options.add_argument('--remote-debugging-port=0')
        options.add_argument('--no-first-run')
        options.set_capability('goog:loggingPrefs', {'browser': 'ALL'})
        try:
            drivers = sorted((_ROOT.parent / 'chromedriver').glob('win64/*/chromedriver.exe'))
            service = ChromeService(executable_path=str(drivers[-1])) if drivers else None
            browser_driver = webdriver.Chrome(options=options, service=service)
        except (SessionNotCreatedException, NoSuchDriverException) as error:
            pytest.skip(f'BLOQUEADO: WebDriver {type(error).__name__}')
    browser_driver.set_page_load_timeout(30)
    if reuse:
        readonly_browser_pool[pool_key] = browser_driver
    case_id = request.node.case_id
    # Only public scenarios may generate visual artifacts. Authenticated pages
    # can show account data, invitation parameters or camera footage.
    public = 'production_safe' in request.node.keywords
    video = BrowserVideo(tmp_path / 'frames', case_id) if public and os.getenv('SENTRIX_RECORD_VIDEO') == '1' else None
    request.node.browser_video = video
    metrics.record(case_id, 'browser_setup', perf_counter_ns() - started)
    try:
        if public:
            with metrics.measure(case_id, 'evidence_initial'):
                evidence.capture(browser_driver, case_id, 'initial')
                if video:
                    video.frame(browser_driver)
        yield browser_driver
    finally:
        try:
            if video:
                with metrics.measure(case_id, 'evidence_video'):
                    destination = video.finish(RUN_DIR)
                    if destination:
                        allure.attach.file(str(destination), name=case_id, attachment_type='video/mp4')
        finally:
            if not reuse:
                browser_driver.quit()


@pytest.fixture
def sign_in_page(driver, base_url, evidence, metrics):
    return SignInPage(driver, base_url, evidence, metrics)


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    case_id = getattr(item, 'case_id', None)
    if not case_id or (report.when != 'call' and report.passed):
        return
    driver = item.funcargs.get('driver')
    evidence = item.funcargs.get('evidence')
    if driver and evidence and report.when == 'call' and ('production_safe' in item.keywords or os.getenv('SENTRIX_AUTH_SCREENSHOTS') == '1'):
        try:
            with item.funcargs['metrics'].measure(case_id, 'evidence_final'):
                evidence.capture(driver, case_id, 'failure' if report.failed else 'final')
                evidence.capture_console(driver, case_id)
                if getattr(item, 'browser_video', None):
                    item.browser_video.frame(driver)
        except Exception as error:
            (RUN_DIR / f'{case_id}.log').write_text(f'Evidencia: {type(error).__name__}\n', encoding='utf-8')
    from urllib.parse import urlsplit
    target = urlsplit(base_target())
    status = 'blocked' if report.skipped and 'BLOQUEADO:' in str(report.longrepr) else report.outcome
    record = {"case_id": case_id, "status": status, "duration_s": report.duration, "phase": report.when,
              "target": target.hostname, "timestamp": datetime.now(timezone.utc).isoformat(),
              "browser": os.getenv('SENTRIX_BROWSER', 'chrome').lower(),
              "reason": (str(report.longrepr).split('BLOQUEADO:', 1)[-1].strip()[:180]
                         if status == 'blocked' else 'Consultar fase y evidencia' if report.failed else None)}
    with (RUN_DIR / 'cases.jsonl').open('a', encoding='utf-8') as stream:
        stream.write(json.dumps(record) + '\n')
    for path in [RUN_DIR / f'{case_id}.log', RUN_DIR / 'suite.log']:
        with path.open('a', encoding='utf-8') as stream:
            stream.write(f'{datetime.now(timezone.utc).isoformat()} {json.dumps(record)}\n')
    allure.attach.file(str(RUN_DIR / f'{case_id}.log'), name='Registro del caso', attachment_type=allure.attachment_type.TEXT)


def pytest_bdd_before_scenario(request, feature, scenario):
    allure.dynamic.title(request.node.case_id + ' · ' + scenario.name)
    catalog = json.loads((ROOT / 'specifications/campaign.json').read_text(encoding='utf-8'))
    case = next(case for case in catalog if case['id'] == request.node.case_id)
    allure.dynamic.feature(case['module'])
    allure.dynamic.epic('SentriX Surveillance')
    allure.dynamic.story(case['element'])
    allure.dynamic.parent_suite('Pruebas de caja negra')
    allure.dynamic.suite(case['module'])
    allure.dynamic.sub_suite(case['technique'])
    allure.dynamic.label('case_id', case['id'])
    allure.dynamic.label('environment_type', 'frontend simulado' if os.getenv('QA_LOCAL_FIXTURES') == '1' else 'sistema desplegado o QA real')
    allure.dynamic.label('requirement', case['requirement'])
    allure.dynamic.label('technique', case['technique'])
    allure.dynamic.description(f"Entrada: {case['input']}\nResultado esperado: {case['expected']}")


def pytest_bdd_before_step(request, feature, scenario, step, step_func):
    request.node.step_started = perf_counter_ns()


def _step_metric(request, step, status):
    request.getfixturevalue('metrics').record(request.node.case_id, 'step_' + str(step.line_number),
                                             perf_counter_ns() - request.node.step_started, status)


def pytest_bdd_after_step(request, feature, scenario, step, step_func, step_func_args):
    _step_metric(request, step, 'passed')


def pytest_bdd_step_error(request, feature, scenario, step, step_func, step_func_args, exception):
    _step_metric(request, step, 'failed')


def pytest_sessionfinish(session, exitstatus):
    (RUN_DIR / 'suite.json').write_text(json.dumps({
        'duration_ns': perf_counter_ns() - session.config._sentrix_started, 'exit_code': int(exitstatus)
    }), encoding='utf-8')
