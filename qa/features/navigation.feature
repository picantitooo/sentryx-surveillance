# language: es
Característica: Navegación por las áreas del panel
  @staging @black_box
  Esquema del escenario: <caso> abre <vista> desde el menú
    Dado un panel autenticado para "<caso>"
    Cuando abro la vista "<vista>"
    Entonces veo el encabezado "<encabezado>" y la superficie "<selector>" de "<vista>"

    Ejemplos:
      | caso | vista | encabezado | selector |
      | BB-NAV-02 | Cámaras | Inventario de cámaras | .camera-table, .table-surface .empty |
      | BB-NAV-03 | Detecciones | Historial de detecciones | table |
      | BB-NAV-04 | Registros del servicio | Historial técnico de inferencia | .logs-table |
      | BB-NAV-05 | Eventos y alertas | Eventos confirmados | .alerts-view |
      | BB-NAV-06 | Monitoreo en vivo | Monitoreo en vivo | .camera-wall, .surface.empty |
