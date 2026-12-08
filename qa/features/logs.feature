# language: es

Característica: Consulta de registros del servicio

  Contexto:
    Dado que he iniciado sesión como operador
    Y me encuentro en Registros del servicio

  @black_box @production_safe @use_case
  Escenario: BB-LOG-01 Filtrar registros por nivel ERROR
    Cuando selecciono el nivel "ERROR"
    Entonces se actualizan los resultados
    Y todos los registros visibles corresponden al nivel "ERROR"
    O se muestra un estado vacío coherente con el filtro

  @black_box @production_safe @use_case
  Escenario: Restablecer los filtros de registros
    Dado que he aplicado un filtro por nivel
    Cuando restablezco los filtros
    Entonces el filtro vuelve a su valor inicial
    Y se actualiza el listado de registros