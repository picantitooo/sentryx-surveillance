# language: es

Característica: Consulta del historial de detecciones

  Contexto:
    Dado que he iniciado sesión como operador
    Y me encuentro en el historial de detecciones

  @black_box @production_safe @equivalence
  Escenario: BB-DET-03 Rechazar un intervalo de fechas invertido
    Cuando selecciono una fecha inicial posterior a la fecha final
    Entonces la aplicación impide aplicar el intervalo inválido
    Y comunica el problema al usuario

  @black_box @production_safe @use_case
  Escenario: Consultar detecciones por clasificación
    Cuando selecciono la clasificación "Vandalismo"
    Entonces se actualiza el historial
    Y las detecciones visibles corresponden a la clasificación seleccionada