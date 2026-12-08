# language: es
Característica: Flujos funcionales adicionales de SentriX

  @black_box @browser_contract
  Escenario: BB-AUTH-06 Formulario de ingreso conserva acceso
    Dado una sesión public autorizada para BB-AUTH-06
    Cuando realizo el flujo BB-AUTH-06: Formulario de ingreso conserva acceso
    Entonces se verifica el resultado observable de BB-AUTH-06

  @black_box @browser_contract
  Escenario: BB-AUTH-07 Formulario de ingreso conserva acceso
    Dado una sesión public autorizada para BB-AUTH-07
    Cuando realizo el flujo BB-AUTH-07: Formulario de ingreso conserva acceso
    Entonces se verifica el resultado observable de BB-AUTH-07

  @black_box @browser_contract
  Escenario: BB-AUTH-08 Formulario de ingreso conserva acceso
    Dado una sesión public autorizada para BB-AUTH-08
    Cuando realizo el flujo BB-AUTH-08: Formulario de ingreso conserva acceso
    Entonces se verifica el resultado observable de BB-AUTH-08

  @black_box @browser_contract
  Escenario: BB-AUTHZ-02 Ruta privada sin sesión redirige al ingreso
    Dado una sesión public autorizada para BB-AUTHZ-02
    Cuando realizo el flujo BB-AUTHZ-02: Ruta privada sin sesión redirige al ingreso
    Entonces se verifica el resultado observable de BB-AUTHZ-02

  @black_box @browser_contract
  Escenario: BB-AUTHZ-03 Ruta privada sin sesión redirige al ingreso
    Dado una sesión public autorizada para BB-AUTHZ-03
    Cuando realizo el flujo BB-AUTHZ-03: Ruta privada sin sesión redirige al ingreso
    Entonces se verifica el resultado observable de BB-AUTHZ-03

  @black_box @browser_contract
  Escenario: BB-AUTHZ-04 Ruta privada sin sesión redirige al ingreso
    Dado una sesión public autorizada para BB-AUTHZ-04
    Cuando realizo el flujo BB-AUTHZ-04: Ruta privada sin sesión redirige al ingreso
    Entonces se verifica el resultado observable de BB-AUTHZ-04

  @black_box @browser_contract
  Escenario: BB-AUTHZ-05 Ruta privada sin sesión redirige al ingreso
    Dado una sesión public autorizada para BB-AUTHZ-05
    Cuando realizo el flujo BB-AUTHZ-05: Ruta privada sin sesión redirige al ingreso
    Entonces se verifica el resultado observable de BB-AUTHZ-05

  @black_box @browser_contract
  Escenario: BB-AUTHZ-06 Ruta privada sin sesión redirige al ingreso
    Dado una sesión public autorizada para BB-AUTHZ-06
    Cuando realizo el flujo BB-AUTHZ-06: Ruta privada sin sesión redirige al ingreso
    Entonces se verifica el resultado observable de BB-AUTHZ-06

  @black_box @browser_contract
  Escenario: BB-INV-05 Invitación sin ticket válido rechazada
    Dado una sesión public autorizada para BB-INV-05
    Cuando realizo el flujo BB-INV-05: Invitación sin ticket válido rechazada
    Entonces se verifica el resultado observable de BB-INV-05

  @black_box @browser_contract
  Escenario: BB-INV-06 Invitación sin ticket válido rechazada
    Dado una sesión public autorizada para BB-INV-06
    Cuando realizo el flujo BB-INV-06: Invitación sin ticket válido rechazada
    Entonces se verifica el resultado observable de BB-INV-06

  @black_box @browser_contract
  Escenario: BB-INV-07 Invitación sin ticket válido rechazada
    Dado una sesión public autorizada para BB-INV-07
    Cuando realizo el flujo BB-INV-07: Invitación sin ticket válido rechazada
    Entonces se verifica el resultado observable de BB-INV-07

  @black_box @browser_contract
  Escenario: BB-INV-08 Invitación sin ticket válido rechazada
    Dado una sesión public autorizada para BB-INV-08
    Cuando realizo el flujo BB-INV-08: Invitación sin ticket válido rechazada
    Entonces se verifica el resultado observable de BB-INV-08

  @black_box @browser_contract
  Escenario: BB-USR-08 Nombre visible limitado a 100 caracteres
    Dado una sesión admin autorizada para BB-USR-08
    Cuando realizo el flujo BB-USR-08: Nombre visible limitado a 100 caracteres
    Entonces se verifica el resultado observable de BB-USR-08

  @black_box @browser_contract
  Escenario: BB-USR-09 Correo obligatorio vacío
    Dado una sesión admin autorizada para BB-USR-09
    Cuando realizo el flujo BB-USR-09: Correo obligatorio vacío
    Entonces se verifica el resultado observable de BB-USR-09

  @black_box @browser_contract
  Escenario: BB-USR-10 Selección de rol administrador reversible
    Dado una sesión admin autorizada para BB-USR-10
    Cuando realizo el flujo BB-USR-10: Selección de rol administrador reversible
    Entonces se verifica el resultado observable de BB-USR-10

  @black_box @browser_contract
  Escenario: BB-CAM-15 URL obligatoria
    Dado una sesión readonly autorizada para BB-CAM-15
    Cuando realizo el flujo BB-CAM-15: URL obligatoria
    Entonces se verifica el resultado observable de BB-CAM-15

  @black_box @browser_contract
  Escenario: BB-CAM-16 URL HTTP rechazada por patrón
    Dado una sesión readonly autorizada para BB-CAM-16
    Cuando realizo el flujo BB-CAM-16: URL HTTP rechazada por patrón
    Entonces se verifica el resultado observable de BB-CAM-16

  @black_box @browser_contract
  Escenario: BB-CAM-17 Cancelar edición conserva nombre
    Dado una sesión readonly autorizada para BB-CAM-17
    Cuando realizo el flujo BB-CAM-17: Cancelar edición conserva nombre
    Entonces se verifica el resultado observable de BB-CAM-17

  @black_box @browser_contract
  Escenario: BB-CAM-18 Nombre obligatorio en alta
    Dado una sesión readonly autorizada para BB-CAM-18
    Cuando realizo el flujo BB-CAM-18: Nombre obligatorio en alta
    Entonces se verifica el resultado observable de BB-CAM-18

  @black_box @browser_contract
  Escenario: BB-MON-05 Resumen abre monitor
    Dado una sesión readonly autorizada para BB-MON-05
    Cuando realizo el flujo BB-MON-05: Resumen abre monitor
    Entonces se verifica el resultado observable de BB-MON-05

  @black_box @browser_contract
  Escenario: BB-MON-06 Monitor abre detalle de fuente autorizada
    Dado una sesión readonly autorizada para BB-MON-06
    Cuando realizo el flujo BB-MON-06: Monitor abre detalle de fuente autorizada
    Entonces se verifica el resultado observable de BB-MON-06

  @black_box @browser_contract
  Escenario: BB-MON-07 Regresar del monitor ampliado
    Dado una sesión readonly autorizada para BB-MON-07
    Cuando realizo el flujo BB-MON-07: Regresar del monitor ampliado
    Entonces se verifica el resultado observable de BB-MON-07

  @black_box @browser_contract
  Escenario: BB-MON-08 Paginación inicial del monitor
    Dado una sesión readonly autorizada para BB-MON-08
    Cuando realizo el flujo BB-MON-08: Paginación inicial del monitor
    Entonces se verifica el resultado observable de BB-MON-08

  @black_box @browser_contract
  Escenario: BB-MON-09 Enlace original protege ventana de origen
    Dado una sesión readonly autorizada para BB-MON-09
    Cuando realizo el flujo BB-MON-09: Enlace original protege ventana de origen
    Entonces se verifica el resultado observable de BB-MON-09

  @black_box @browser_contract
  Escenario: BB-MON-10 Inventario abre monitor autorizado
    Dado una sesión readonly autorizada para BB-MON-10
    Cuando realizo el flujo BB-MON-10: Inventario abre monitor autorizado
    Entonces se verifica el resultado observable de BB-MON-10

  @black_box @browser_contract
  Escenario: BB-DET-05 Filtrar clasificación normal
    Dado una sesión readonly autorizada para BB-DET-05
    Cuando realizo el flujo BB-DET-05: Filtrar clasificación normal
    Entonces se verifica el resultado observable de BB-DET-05

  @black_box @browser_contract
  Escenario: BB-DET-06 Filtrar clasificación hurto
    Dado una sesión readonly autorizada para BB-DET-06
    Cuando realizo el flujo BB-DET-06: Filtrar clasificación hurto
    Entonces se verifica el resultado observable de BB-DET-06

  @black_box @browser_contract
  Escenario: BB-DET-07 Filtrar clasificación agresion_fisica
    Dado una sesión readonly autorizada para BB-DET-07
    Cuando realizo el flujo BB-DET-07: Filtrar clasificación agresion_fisica
    Entonces se verifica el resultado observable de BB-DET-07

  @black_box @browser_contract
  Escenario: BB-DET-08 Filtrar clasificación vandalismo
    Dado una sesión readonly autorizada para BB-DET-08
    Cuando realizo el flujo BB-DET-08: Filtrar clasificación vandalismo
    Entonces se verifica el resultado observable de BB-DET-08

  @black_box @browser_contract
  Escenario: BB-DET-09 Primera página sin retroceso
    Dado una sesión readonly autorizada para BB-DET-09
    Cuando realizo el flujo BB-DET-09: Primera página sin retroceso
    Entonces se verifica el resultado observable de BB-DET-09

  @black_box @browser_contract
  Escenario: BB-DET-10 Resumen abre historial
    Dado una sesión readonly autorizada para BB-DET-10
    Cuando realizo el flujo BB-DET-10: Resumen abre historial
    Entonces se verifica el resultado observable de BB-DET-10

  @black_box @browser_contract
  Escenario: BB-ALT-05 Filtrar estado active
    Dado una sesión readonly autorizada para BB-ALT-05
    Cuando realizo el flujo BB-ALT-05: Filtrar estado active
    Entonces se verifica el resultado observable de BB-ALT-05

  @black_box @browser_contract
  Escenario: BB-ALT-06 Filtrar estado closed
    Dado una sesión readonly autorizada para BB-ALT-06
    Cuando realizo el flujo BB-ALT-06: Filtrar estado closed
    Entonces se verifica el resultado observable de BB-ALT-06

  @black_box @browser_contract
  Escenario: BB-ALT-07 Restablecer filtro de estado
    Dado una sesión readonly autorizada para BB-ALT-07
    Cuando realizo el flujo BB-ALT-07: Restablecer filtro de estado
    Entonces se verifica el resultado observable de BB-ALT-07

  @black_box @browser_contract
  Escenario: BB-ALT-08 Actualizar eventos conserva filtro
    Dado una sesión readonly autorizada para BB-ALT-08
    Cuando realizo el flujo BB-ALT-08: Actualizar eventos conserva filtro
    Entonces se verifica el resultado observable de BB-ALT-08

  @black_box @browser_contract
  Escenario: BB-ALT-09 Paginación inicial de eventos
    Dado una sesión readonly autorizada para BB-ALT-09
    Cuando realizo el flujo BB-ALT-09: Paginación inicial de eventos
    Entonces se verifica el resultado observable de BB-ALT-09

  @black_box @browser_contract
  Escenario: BB-ALT-10 Resumen abre eventos
    Dado una sesión readonly autorizada para BB-ALT-10
    Cuando realizo el flujo BB-ALT-10: Resumen abre eventos
    Entonces se verifica el resultado observable de BB-ALT-10

  @black_box @browser_contract
  Escenario: BB-ALT-11 Filtro de cámara conserva selección
    Dado una sesión readonly autorizada para BB-ALT-11
    Cuando realizo el flujo BB-ALT-11: Filtro de cámara conserva selección
    Entonces se verifica el resultado observable de BB-ALT-11

  @black_box @browser_contract
  Escenario: BB-ALT-12 Restablecer búsqueda de clase
    Dado una sesión readonly autorizada para BB-ALT-12
    Cuando realizo el flujo BB-ALT-12: Restablecer búsqueda de clase
    Entonces se verifica el resultado observable de BB-ALT-12

  @black_box @browser_contract
  Escenario: BB-EVI-02 Detalle identifica evento
    Dado una sesión readonly autorizada para BB-EVI-02
    Cuando realizo el flujo BB-EVI-02: Detalle identifica evento
    Entonces se verifica el resultado observable de BB-EVI-02

  @black_box @browser_contract
  Escenario: BB-EVI-03 Detalle identifica cámara
    Dado una sesión readonly autorizada para BB-EVI-03
    Cuando realizo el flujo BB-EVI-03: Detalle identifica cámara
    Entonces se verifica el resultado observable de BB-EVI-03

  @black_box @browser_contract
  Escenario: BB-EVI-04 Cerrar evidencia con botón
    Dado una sesión readonly autorizada para BB-EVI-04
    Cuando realizo el flujo BB-EVI-04: Cerrar evidencia con botón
    Entonces se verifica el resultado observable de BB-EVI-04

  @black_box @browser_contract
  Escenario: BB-EVI-05 Cerrar evidencia con Escape
    Dado una sesión readonly autorizada para BB-EVI-05
    Cuando realizo el flujo BB-EVI-05: Cerrar evidencia con Escape
    Entonces se verifica el resultado observable de BB-EVI-05

  @black_box @browser_contract
  Escenario: BB-EVI-06 Foco inicial del detalle
    Dado una sesión readonly autorizada para BB-EVI-06
    Cuando realizo el flujo BB-EVI-06: Foco inicial del detalle
    Entonces se verifica el resultado observable de BB-EVI-06

  @black_box @browser_contract
  Escenario: BB-EVI-07 Estado de evidencia visible
    Dado una sesión readonly autorizada para BB-EVI-07
    Cuando realizo el flujo BB-EVI-07: Estado de evidencia visible
    Entonces se verifica el resultado observable de BB-EVI-07

  @black_box @browser_contract
  Escenario: BB-EVI-08 Detalle presenta tiempos
    Dado una sesión readonly autorizada para BB-EVI-08
    Cuando realizo el flujo BB-EVI-08: Detalle presenta tiempos
    Entonces se verifica el resultado observable de BB-EVI-08

  @black_box @browser_contract
  Escenario: BB-LOG-04 Filtrar nivel INFO
    Dado una sesión readonly autorizada para BB-LOG-04
    Cuando realizo el flujo BB-LOG-04: Filtrar nivel INFO
    Entonces se verifica el resultado observable de BB-LOG-04

  @black_box @browser_contract
  Escenario: BB-LOG-05 Filtrar nivel WARNING
    Dado una sesión readonly autorizada para BB-LOG-05
    Cuando realizo el flujo BB-LOG-05: Filtrar nivel WARNING
    Entonces se verifica el resultado observable de BB-LOG-05

  @black_box @browser_contract
  Escenario: BB-LOG-06 Filtrar nivel DEBUG
    Dado una sesión readonly autorizada para BB-LOG-06
    Cuando realizo el flujo BB-LOG-06: Filtrar nivel DEBUG
    Entonces se verifica el resultado observable de BB-LOG-06

  @black_box @browser_contract
  Escenario: BB-LOG-07 Filtrar nivel CRITICAL
    Dado una sesión readonly autorizada para BB-LOG-07
    Cuando realizo el flujo BB-LOG-07: Filtrar nivel CRITICAL
    Entonces se verifica el resultado observable de BB-LOG-07

  @black_box @browser_contract
  Escenario: BB-LOG-08 Actualizar conserva nivel seleccionado
    Dado una sesión readonly autorizada para BB-LOG-08
    Cuando realizo el flujo BB-LOG-08: Actualizar conserva nivel seleccionado
    Entonces se verifica el resultado observable de BB-LOG-08

  @black_box @browser_contract
  Escenario: BB-REC-01 Recuperar navegación después de recarga: Cámaras
    Dado una sesión readonly autorizada para BB-REC-01
    Cuando realizo el flujo BB-REC-01: Recuperar navegación después de recarga: Cámaras
    Entonces se verifica el resultado observable de BB-REC-01

  @black_box @browser_contract
  Escenario: BB-REC-02 Recuperar navegación después de recarga: Monitoreo en vivo
    Dado una sesión readonly autorizada para BB-REC-02
    Cuando realizo el flujo BB-REC-02: Recuperar navegación después de recarga: Monitoreo en vivo
    Entonces se verifica el resultado observable de BB-REC-02

  @black_box @browser_contract
  Escenario: BB-REC-03 Recuperar navegación después de recarga: Detecciones
    Dado una sesión readonly autorizada para BB-REC-03
    Cuando realizo el flujo BB-REC-03: Recuperar navegación después de recarga: Detecciones
    Entonces se verifica el resultado observable de BB-REC-03

  @black_box @browser_contract
  Escenario: BB-REC-04 Recuperar navegación después de recarga: Eventos y alertas
    Dado una sesión readonly autorizada para BB-REC-04
    Cuando realizo el flujo BB-REC-04: Recuperar navegación después de recarga: Eventos y alertas
    Entonces se verifica el resultado observable de BB-REC-04

  @black_box @browser_contract
  Escenario: BB-REC-05 Recuperar navegación después de recarga: Registros del servicio
    Dado una sesión readonly autorizada para BB-REC-05
    Cuando realizo el flujo BB-REC-05: Recuperar navegación después de recarga: Registros del servicio
    Entonces se verifica el resultado observable de BB-REC-05

  @black_box @browser_contract
  Escenario: BB-REC-06 Recuperar formulario tras cancelar
    Dado una sesión readonly autorizada para BB-REC-06
    Cuando realizo el flujo BB-REC-06: Recuperar formulario tras cancelar
    Entonces se verifica el resultado observable de BB-REC-06

  @black_box @browser_contract
  Escenario: BB-REC-07 Recuperar listado al limpiar búsqueda
    Dado una sesión readonly autorizada para BB-REC-07
    Cuando realizo el flujo BB-REC-07: Recuperar listado al limpiar búsqueda
    Entonces se verifica el resultado observable de BB-REC-07

  @black_box @browser_contract
  Escenario: BB-REC-08 Recuperar logs al limpiar búsqueda
    Dado una sesión readonly autorizada para BB-REC-08
    Cuando realizo el flujo BB-REC-08: Recuperar logs al limpiar búsqueda
    Entonces se verifica el resultado observable de BB-REC-08

  @black_box @browser_contract
  Escenario: BB-COMP-01 Flujo de navegación chrome Cámaras
    Dado una sesión readonly autorizada para BB-COMP-01
    Cuando realizo el flujo BB-COMP-01: Flujo de navegación chrome Cámaras
    Entonces se verifica el resultado observable de BB-COMP-01

  @black_box @browser_contract
  Escenario: BB-COMP-02 Flujo de navegación chrome Detecciones
    Dado una sesión readonly autorizada para BB-COMP-02
    Cuando realizo el flujo BB-COMP-02: Flujo de navegación chrome Detecciones
    Entonces se verifica el resultado observable de BB-COMP-02

  @black_box @browser_contract
  Escenario: BB-COMP-03 Flujo de navegación firefox Cámaras
    Dado una sesión readonly autorizada para BB-COMP-03
    Cuando realizo el flujo BB-COMP-03: Flujo de navegación firefox Cámaras
    Entonces se verifica el resultado observable de BB-COMP-03

  @black_box @browser_contract
  Escenario: BB-COMP-04 Flujo de navegación firefox Detecciones
    Dado una sesión readonly autorizada para BB-COMP-04
    Cuando realizo el flujo BB-COMP-04: Flujo de navegación firefox Detecciones
    Entonces se verifica el resultado observable de BB-COMP-04

  @black_box @browser_contract
  Escenario: BB-COMP-05 Flujo de navegación edge Cámaras
    Dado una sesión readonly autorizada para BB-COMP-05
    Cuando realizo el flujo BB-COMP-05: Flujo de navegación edge Cámaras
    Entonces se verifica el resultado observable de BB-COMP-05

  @black_box @browser_contract
  Escenario: BB-COMP-06 Flujo de navegación edge Detecciones
    Dado una sesión readonly autorizada para BB-COMP-06
    Cuando realizo el flujo BB-COMP-06: Flujo de navegación edge Detecciones
    Entonces se verifica el resultado observable de BB-COMP-06

  @black_box @browser_contract
  Escenario: BB-AUTH-09 Cerrar sesión y volver al ingreso
    Dado una sesión readonly autorizada para BB-AUTH-09
    Cuando realizo el flujo BB-AUTH-09: Cerrar sesión y volver al ingreso
    Entonces se verifica el resultado observable de BB-AUTH-09
