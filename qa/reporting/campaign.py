"""Generate a report for exactly one campaign, keeping planned denominators."""
import argparse
import csv
import html
import json
from pathlib import Path

from qa.instrumentation.metrics import summary

ROOT = Path(__file__).resolve().parents[1]
MODULE_TARGETS = {
    'Autenticación': 8, 'Autorización': 6, 'Invitaciones': 8, 'Usuarios': 10,
    'Cámaras': 18, 'Monitoreo e inferencia': 10, 'Detecciones': 10, 'Alertas': 12,
    'Evidencias': 8, 'Logs': 8, 'Accesibilidad': 10, 'Navegación': 6,
    'Manejo de errores y recuperación': 8, 'Compatibilidad entre navegadores': 6,
}


def rows(path):
    return [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines()] if path.exists() else []


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('run', type=Path)
    arg = parser.parse_args()
    run = arg.run.resolve()
    catalog = json.loads((ROOT / 'specifications/campaign.json').read_text(encoding='utf-8'))
    attempts = {row['case_id']: row for row in rows(run / 'cases.jsonl')}
    cases = []
    for case in catalog:
        case_id = case['id']
        attempt = attempts.get(case_id, {})
        files = sorted(p.name for p in run.glob(case_id + '*') if p.is_file())
        status = attempt.get('status', 'not_run')
        if status == 'skipped' and 'blocked' in attempt.get('reason', '').lower():
            status = 'blocked'
        cases.append({**case, 'status': status, 'duration_s': attempt.get('duration_s'),
                      'timestamp': attempt.get('timestamp'), 'reason': attempt.get('reason'), 'browser': attempt.get('browser'),
                      'observed': 'Aserción satisfecha' if status == 'passed' else status,
                      'evidence': files, 'target': attempt.get('target')})
    statuses = {status: sum(c['status'] == status for c in cases)
                for status in ('passed', 'failed', 'skipped', 'blocked', 'not_run')}
    executed = statuses['passed'] + statuses['failed']

    def coverage(field, selected):
        return len({c[field] for c in selected})

    groups = {'requirements': ('requirement', cases), 'scenarios': ('id', cases)}
    for tactic in sorted({c['technique'] for c in cases}):
        groups[tactic] = ('element', [c for c in cases if c['technique'] == tactic])
    matrix = {name: {'planned': coverage(field, selected),
                     'executed': coverage(field, [c for c in selected if c['status'] in {'passed', 'failed'}]),
                     'passed': coverage(field, [c for c in selected if c['status'] == 'passed'])}
              for name, (field, selected) in groups.items()}
    observations = rows(run / 'observations.jsonl')
    modules = {c['id']: c['module'] for c in cases}
    for observation in observations:
        observation['module'] = modules.get(observation['case_id'], 'Infraestructura QA')
    statistics = []
    for module in sorted({o['module'] for o in observations}):
        for status in sorted({o['status'] for o in observations if o['module'] == module}):
            statistics.extend({**item, 'module': module, 'status': status} for item in summary(
                [o for o in observations if o['module'] == module and o['status'] == status]))
    implemented = {f'BB-{module}-{number}' for module, number in (
        __import__('re').findall(r'BB-([A-Z]+)-(\d{2})', '\n'.join(
            feature.read_text(encoding='utf-8') for feature in (ROOT / 'features').glob('*.feature'))))}
    automatic = sum(c['id'] in implemented for c in cases)
    validation = [c for c in cases if c.get('validation_case') and c['status'] in {'passed', 'failed'}]
    sanitization = [c for c in validation if c.get('sanitization_case')]
    by_module = {module: {state: sum(c['module'] == module and c['status'] == state for c in cases)
                          for state in statuses} for module in sorted(set(modules.values()))}
    entries = [c for c in cases if c.get('entry')]
    data = {'planned': len(cases), 'automated': automatic, 'executed': executed, **statuses,
            'automation_rate': automatic / len(cases) if cases else None,
            'execution_rate': executed / len(cases) if cases else None,
            'failure_rate': statuses['failed'] / executed if executed else None,
            'blocked_rate': statuses['blocked'] / len(cases) if cases else None,
            'validation_effectiveness': sum(c['status'] == 'passed' for c in validation) / len(validation) if validation else None,
            'sanitization_effectiveness': sum(c['status'] == 'passed' for c in sanitization) / len(sanitization) if sanitization else None,
            'input_coverage': {'designed': coverage('entry', entries),
                               'passed': coverage('entry', [c for c in entries if c['status'] == 'passed'])},
            'by_module': by_module,
            'target_distribution': {
                module: {'target': target, 'designed': sum(c['module'] == module for c in cases),
                         'automated': sum(c['module'] == module and c['id'] in implemented for c in cases),
                         'missing': max(0, target - sum(c['module'] == module and c['id'] in implemented for c in cases))}
                for module, target in MODULE_TARGETS.items()
            },
            'by_browser': {browser: {status: sum(c['browser'] == browser and c['status'] == status for c in cases)
                                    for status in statuses} for browser in sorted({c['browser'] for c in cases if c['browser']})},
            'pass_rate': statuses['passed'] / executed if executed else None, 'coverage': matrix,
            'evidence': {ext: sum(any(file.endswith(ext) for file in c['evidence']) for c in cases)
                         for ext in ('.png', '.mp4', '.log')}, 'cases': cases,
            'suite': json.loads((run / 'suite.json').read_text(encoding='utf-8-sig'))}
    out = ROOT / 'reports' / run.name
    out.mkdir(parents=True, exist_ok=True)
    for name, payload in [('campaign', data), ('observations', observations), ('statistics', statistics)]:
        (out / (name + '.json')).write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding='utf-8')
        records = cases if name == 'campaign' else payload
        if records:
            with (out / (name + '.csv')).open('w', encoding='utf-8-sig', newline='') as stream:
                writer = csv.DictWriter(stream, fieldnames=list(dict.fromkeys(key for row in records for key in row)))
                writer.writeheader()
                writer.writerows(records)
    (out / 'index.html').write_text('<!doctype html><html lang="es"><meta charset="utf-8"><title>SentriX QA</title>'
                                   '<h1>Resultados de caja negra SentriX</h1><pre>'
                                   + html.escape(json.dumps(data, ensure_ascii=False, indent=2)) + '</pre></html>', encoding='utf-8')
    print(out)


if __name__ == '__main__':
    main()
