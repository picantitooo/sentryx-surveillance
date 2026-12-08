from qa.instrumentation.metrics import MetricsCollector, summary


def test_calcula_estadísticas_solo_con_observaciones_reales(tmp_path):
    collector = MetricsCollector(tmp_path)
    collector.record('QA-1', 'filtro_detecciones', 1_000_000)
    collector.record('QA-1', 'filtro_detecciones', 3_000_000)
    totals = summary(collector.observations)
    assert totals[0]['observations'] == 2
    assert totals[0]['median_ms'] == 2.0
    assert totals[0]['p99_ms'] is None
