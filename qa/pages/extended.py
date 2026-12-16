import os
import re
import unicodedata
from urllib.parse import urlsplit
from uuid import uuid4
import pytest
from selenium.common.exceptions import StaleElementReferenceException
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import Select
from selenium.webdriver.support import expected_conditions as EC

class Extended:
    def __init__(self, panel):
        self.p = panel
        self.d = panel.driver
    def find(self, css): return self.p.find(css)
    def wait(self, fn): return self.p.wait.until(fn)
    def all(self, css): return self.d.find_elements(By.CSS_SELECTOR, css)
    def absent(self, css): self.wait(lambda d: not any(e.is_displayed() for e in self.all(css)))
    def choose(self, css, value):
        Select(self.find(css)).select_by_value(value)
        assert Select(self.find(css)).first_selected_option.get_attribute('value') == value
    def optional(self, css):
        items = [e for e in self.all(css) if e.is_displayed()]
        if not items: pytest.skip('BLOQUEADO: datos requeridos no disponibles: '+css)
        return items[0]
    def camera(self):
        self.find('main .page-head button').click()
        self.find('#name')
    def close_camera(self):
        self.find('[role=dialog] button[aria-label="Cerrar"]').click()
        self.absent('[role=dialog]')
    def authorized_tile(self):
        authorized = os.getenv('QA_CAMERA_URL')
        if not authorized: pytest.skip('BLOQUEADO: falta QA_CAMERA_URL autorizada')
        for f in self.all('.camera-tile iframe'):
            if f.get_attribute('src').rstrip('/') == authorized.rstrip('/'):
                return f.find_element(By.XPATH,'./ancestor::section[contains(@class,"camera-tile")]')
        pytest.skip('BLOQUEADO: fuente autorizada no visible')
    def expand(self):
        self.authorized_tile().find_element(By.XPATH,'.//button[normalize-space()="Ampliar"]').click()
        self.find('.stream-surface iframe')
    def detail(self):
        self.find('.alerts-view')
        self.wait(lambda d: self.all('.event-card') or 'No hay eventos' in self.find('.alerts-view').text or self.all('.alerts-view [role=alert]'))
        assert not self.all('.alerts-view [role=alert]'), 'Error al consultar eventos'
        card = self.optional('.event-card')
        camera = card.find_element(By.CSS_SELECTOR,'.camera-label').text
        title = card.find_element(By.CSS_SELECTOR,'h3').text
        card.find_element(By.CSS_SELECTOR,'.detail-button').click()
        self.find('#event-detail-title')
        assert self.find('#event-detail-title').text == title
        return camera
    def settled_table(self, css, empty, error):
        def ready(d):
            rows = self.all(css+' tbody tr')
            if not rows: return False
            text = ' '.join(r.text for r in rows)
            return rows if 'Consultando' not in text else False
        rows = self.wait(ready)
        text = ' '.join(r.text for r in rows)
        assert error not in text, text
        if self.all(css+' .table-empty'):
            assert empty in text, text
            return []
        return rows
    @staticmethod
    def plain(text):
        text = unicodedata.normalize('NFKD', text)
        return ''.join(c for c in text if not unicodedata.combining(c)).replace('_', ' ').casefold().strip()

    def filtered_snapshot(self, table, empty, error, cell, expected):
        snapshot = self.d.execute_script("""
            const t=document.querySelector(arguments[0]);
            if(!t) return null;
            return {empty:t.querySelector('.table-empty')?.textContent.trim() ?? null,
                values:[...t.querySelectorAll('tbody tr')].map(r=>r.querySelector(arguments[1])?.textContent.trim() ?? null)};
        """, table, cell)
        if not snapshot: return False
        if snapshot['empty'] is not None:
            assert error not in snapshot['empty'], snapshot['empty']
            return empty in snapshot['empty']
        return bool(snapshot['values']) and all(x is not None and self.plain(x)==self.plain(expected) for x in snapshot['values'])
    def alert_rows(self):
        self.wait(lambda d: not self.find('.refresh-button').get_attribute('disabled'))
        assert not self.all('.alerts-view [role=alert]')
        return self.all('.event-card')
    def run(self, r):
        p,d=self.p,self.d
        k,sel,v,e=r['action'],r['selector'],r['value'],r['expected']
        if k=='compat' and os.getenv('SENTRIX_BROWSER','chrome') != v:
            pytest.skip('BLOQUEADO: ejecutar con navegador '+v)
        if r['view'].startswith('/'): p.navigate(r['view'])
        else: p.menu(r['view'])
        if k=='visible': self.find(sel)
        elif k=='redirect':
            self.wait(lambda d:p.same_origin(d.current_url) and urlsplit(d.current_url).path==v)
            assert not self.all('nav[aria-label="Navegación principal"]')
        elif k=='text': assert e in self.find(sel).text
        elif k=='logout':
            self.find('button.sign-out').click()
            self.wait(lambda d:p.same_origin(d.current_url) and urlsplit(d.current_url).path=='/sign-in')
            d.sentrix_qa_authenticated=False
        elif k in ('maxlength','invalid','camera_invalid'):
            if k=='camera_invalid': self.camera()
            field=self.find(sel)
            field.clear()
            if v: field.send_keys('a'*int(v) if k=='maxlength' else v)
            if k=='maxlength': assert len(field.get_attribute('value'))==int(e)
            else: assert d.execute_script('return arguments[0].validity[arguments[1]]',field,e)
            if k=='camera_invalid': self.close_camera()
        elif k=='select_roundtrip':
            self.choose(sel,v); self.choose(sel,e)
        elif k=='edit_cancel':
            button=self.optional('.camera-table button[title="Editar cámara"]')
            row=button.find_element(By.XPATH,'./ancestor::tr')
            before=row.find_element(By.CSS_SELECTOR,'.camera-identity small').text
            path=row.find_element(By.CSS_SELECTOR,'.camera-path').text
            button.click(); field=self.find('#name'); field.clear(); field.send_keys('QA sin guardar')
            self.close_camera()
            assert self.wait(lambda d: any(x.find_element(By.CSS_SELECTOR,'.camera-identity small').text == before and x.find_element(By.CSS_SELECTOR,'.camera-path').text == path for x in self.all('.camera-table tbody tr')))
        elif k=='dashboard':
            self.find('.overview-stat')
            self.all(sel)[int(v)].click()
            assert self.find('#events-title' if e=='Eventos y alertas' else 'main h1').text==('Eventos confirmados' if e=='Eventos y alertas' else e)
        elif k in ('monitor_expand','monitor_back','monitor_link'):
            self.find('main h1'); self.expand()
            if k=='monitor_back':
                p.words('Ver todas las cámaras','button').click()
                self.find('.camera-wall')
            elif k=='monitor_link':
                link=self.find('.stream-actions a.external')
                assert link.get_attribute('target')=='_blank'
                assert {'noopener','noreferrer'} <= set(link.get_attribute('rel').split())
                assert link.get_attribute('href').rstrip('/')==os.environ['QA_CAMERA_URL'].rstrip('/')
            else: assert self.find('.stream-surface iframe').get_attribute('src').rstrip('/')==os.environ['QA_CAMERA_URL'].rstrip('/')
        elif k=='inventory_monitor':
            # Avoid opening an arbitrary source: identify the authorized stream path.
            url=os.getenv('QA_CAMERA_URL')
            if not url: pytest.skip('BLOQUEADO: falta fuente autorizada')
            path=urlsplit(url).path.strip('/')
            self.find('main h1')
            row=next((x for x in self.all('.camera-table tbody tr') if any(y.text.strip('/')==path for y in x.find_elements(By.CSS_SELECTOR,'.camera-path'))),None)
            if row is None: pytest.skip('BLOQUEADO: cámara autorizada ausente')
            row.find_element(By.CSS_SELECTOR,'button.monitor-action').click()
            assert self.find('main h1').text=='Monitoreo en vivo'
        elif k=='pagination':
            nav=self.optional(sel)
            assert re.search(r'Página 1 de \d+',nav.text)
            assert not nav.find_elements(By.TAG_NAME,'button')[0].is_enabled()
        elif k=='filter_det':
            self.choose(sel,v)
            labels={'normal':'normal','hurto':'hurto','agresion_fisica':'agresion fisica','vandalismo':'vandalismo'}
            self.wait(lambda d: self.filtered_snapshot('main table', 'No hay detecciones', 'No se pudieron', 'td:nth-child(3)', labels[v]))
        elif k=='filter_log':
            self.choose(sel,v)
            self.wait(lambda d: self.filtered_snapshot('.logs-table', 'No hay registros', 'El servicio no está disponible', '.log-level', v))
        elif k=='filter_alert':
            self.choose('.event-filters label:nth-child(2) select',v)
            rows=self.alert_rows()
            assert all(x.find_element(By.CSS_SELECTOR,'.status-pill').text.casefold()=={'active':'activo','closed':'cerrado'}[v] for x in rows)
        elif k in ('alert_reset','alert_refresh'):
            css='.event-filters label:nth-child(2) select'
            self.choose(css,'closed')
            if k=='alert_reset': self.choose(css,'all')
            else:
                self.find('.refresh-button').click(); self.alert_rows()
                assert Select(self.find(css)).first_selected_option.get_attribute('value')=='closed'
        elif k=='camera_filter':
            options=Select(self.find(sel)).options
            if len(options)<2: pytest.skip('BLOQUEADO: no hay cámaras para filtrar')
            value=options[1].get_attribute('value')
            self.choose(sel,value); self.alert_rows()
            self.choose(sel,'all')
        elif k=='alert_search_reset':
            field=self.find('.event-filters input')
            field.send_keys('QA-'+uuid4().hex)
            p.words('No hay eventos para estos filtros','h3')
            field.send_keys(Keys.CONTROL,'a'); field.send_keys(Keys.BACKSPACE)
            assert field.get_attribute('value')==''
            self.alert_rows()
        elif k.startswith('detail_'):
            camera=self.detail()
            dialog=self.find('[role=dialog]')
            if k=='detail_close': self.find('button[aria-label="Cerrar detalle del evento"]').click(); self.absent('[role=dialog]')
            elif k=='detail_escape': d.switch_to.active_element.send_keys(Keys.ESCAPE); self.absent('[role=dialog]')
            elif k=='detail_focus': assert d.switch_to.active_element==self.find('button[aria-label="Cerrar detalle del evento"]')
            elif k=='detail_status':
                self.wait(lambda d:'Consultando evidencia' not in self.find('.clip-panel').text)
                assert self.find('.clip-panel').text.strip() or self.all('.clip-panel video')
            else:
                data=self.wait(lambda d: d.execute_script('''const dialog=document.querySelector('[role=dialog]'); if(!dialog) return null; const pairs=[...dialog.querySelectorAll('dl dt')].map(dt=>[dt.textContent.trim(),dt.nextElementSibling?.textContent.trim()]); return pairs.length ? Object.fromEntries(pairs) : null;'''))
                if k=='detail_id': assert data['ID del evento'] not in ('','—')
                elif k=='detail_camera': assert data['Cámara']==camera
                elif k=='detail_times': assert data['Inicio'] and any(key.startswith('Fin') for key in data)
            if k not in ('detail_close','detail_escape'): self.find('button[aria-label="Cerrar detalle del evento"]').click(); self.absent('[role=dialog]')
        elif k=='log_refresh':
            css='.log-filters select'
            self.choose(css,'WARNING')
            p.words('Actualizar','button').click()
            self.settled_table('.logs-table','No hay registros','El servicio no está disponible')
            assert Select(self.find(css)).first_selected_option.get_attribute('value')=='WARNING'
        elif k=='recover':
            d.refresh(); self.find('nav[aria-label="Navegación principal"]'); p.menu(r['view'])
            assert self.find('#events-title' if r['view']=='Eventos y alertas' else 'main h1').text==('Eventos confirmados' if r['view']=='Eventos y alertas' else r['view'])
        elif k=='camera_reopen':
            self.camera(); self.find('#name').send_keys('QA sin guardar'); self.close_camera()
            self.camera(); assert self.find('#name').get_attribute('value')==''; self.close_camera()
        elif k in ('det_reset','log_reset'):
            css='.filters input[placeholder="Buscar clasificación"]' if k=='det_reset' else '.log-filters input'
            table='main table' if k=='det_reset' else '.logs-table'
            empty='No hay detecciones' if k=='det_reset' else 'No hay registros'
            error='No se pudieron' if k=='det_reset' else 'El servicio no está disponible'
            field=self.find(css); field.send_keys('QA-'+uuid4().hex)
            self.wait(lambda d:empty in self.find(table).text)
            field.send_keys(Keys.CONTROL,'a'); field.send_keys(Keys.BACKSPACE)
            assert field.get_attribute('value')==''
            self.settled_table(table,empty,error)
        elif k=='compat':
            assert self.find('main h1').text==r['view']
            assert self.find('nav[aria-label="Navegación principal"]')
            self.find('.camera-table, .table-surface .empty' if r['view']=='Cámaras' else 'main table')
        else: raise AssertionError('Acción no implementada: '+k)
