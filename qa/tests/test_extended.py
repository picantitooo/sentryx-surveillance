import json
import os
from pathlib import Path
from time import perf_counter_ns
import pytest
from pytest_bdd import given, when, then, scenarios, parsers
from qa.pages.staging import Staging
from qa.pages.extended import Extended

scenarios('../features/extended.feature')
CATALOG={r['id']:r for r in json.loads((Path(__file__).parents[1]/'specifications/campaign.json').read_text(encoding='utf-8'))}

@given(parsers.parse('una sesión {role} autorizada para {case}'), target_fixture='extended')
def prepare(role,case,request,base_url):
    if role!='public' and os.getenv('QA_DEPLOYED_READONLY')!='1':
        pytest.skip('BLOQUEADO: ejecutar campaña autorizada de solo lectura')
    panel=Staging(request.getfixturevalue('driver'),base_url,request.getfixturevalue('metrics'),case)
    if role!='public': panel.authenticate('admin' if role=='admin' else 'operator')
    return Extended(panel)

@when(parsers.parse('realizo el flujo {case}: {description}'))
def execute(extended,case,description):
    start=perf_counter_ns()
    result='failed'
    try:
        extended.run(CATALOG[case])
        result='passed'
    except pytest.skip.Exception:
        result='blocked'
        raise
    finally:
        extended.p.metrics.record(case,'observable_contract',perf_counter_ns()-start,result)
    extended.completed=case

@then(parsers.parse('se verifica el resultado observable de {case}'))
def verify(extended,case):
    assert extended.completed==case
