# language: es
Característica: Comportamientos observables de SentriX

  @black_box @browser_contract
  Escenario: BB-AUTH-03 ingreso-directo — /sign-in · title · Ingresar — SentriX
    Dado el caso BB-AUTH-03 con acceso public
    Cuando /sign-in · title · Ingresar — SentriX
    Entonces Ingresar — SentriX

  @black_box @browser_contract
  Escenario: BB-INV-03 ticket-vacio — /accept-invitation?__clerk_ticket= · notice · [role=alert]
    Dado el caso BB-INV-03 con acceso public
    Cuando /accept-invitation?__clerk_ticket= · notice · [role=alert]
    Entonces no es válida o ya venció

  @black_box @browser_contract
  Escenario: BB-INV-04 parametro-no-relacionado — /accept-invitation?lang=es · notice · [role=alert]
    Dado el caso BB-INV-04 con acceso public
    Cuando /accept-invitation?lang=es · notice · [role=alert]
    Entonces no es válida o ya venció (BB-INV-04)

  @black_box @browser_contract
  Escenario: BB-AUTH-04 ingreso-con-sesion — /sign-in · redirect · nav[aria-label='Navegación principal']
    Dado el caso BB-AUTH-04 con acceso readonly
    Cuando /sign-in · redirect · nav[aria-label='Navegación principal']
    Entonces /

  @black_box @browser_contract
  Escenario: BB-AUTH-05 recarga-autenticada — / · reload · nav[aria-label='Navegación principal']
    Dado el caso BB-AUTH-05 con acceso readonly
    Cuando / · reload · nav[aria-label='Navegación principal']
    Entonces / (BB-AUTH-05)

  @black_box @browser_contract
  Escenario: BB-USR-03 volver-panel — /users · link · a[href='/']
    Dado el caso BB-USR-03 con acceso admin
    Cuando /users · link · a[href='/']
    Entonces / (BB-USR-03)

  @black_box @browser_contract
  Escenario: BB-USR-04 correo-malformado — /users · native · input[type=email]
    Dado el caso BB-USR-04 con acceso admin
    Cuando /users · native · input[type=email]
    Entonces typeMismatch

  @black_box @browser_contract
  Escenario: BB-USR-05 nombre-obligatorio — /users · native · form input[maxlength]
    Dado el caso BB-USR-05 con acceso admin
    Cuando /users · native · form input[maxlength]
    Entonces valueMissing

  @black_box @browser_contract
  Escenario: BB-USR-06 rol-predeterminado — /users · value · form select
    Dado el caso BB-USR-06 con acceso admin
    Cuando /users · value · form select
    Entonces operator

  @black_box @browser_contract
  Escenario: BB-USR-07 roles-ofrecidos — /users · options · form select
    Dado el caso BB-USR-07 con acceso admin
    Cuando /users · options · form select
    Entonces operator;admin

  @black_box @browser_contract
  Escenario: BB-CAM-10 cancelar-alta — Cámaras · cancel · main .page-head button
    Dado el caso BB-CAM-10 con acceso readonly
    Cuando Cámaras · cancel · main .page-head button
    Entonces Registrar cámara

  @black_box @browser_contract
  Escenario: BB-CAM-11 limite-texto-nativo — Cámaras · maxlength · #name
    Dado el caso BB-CAM-11 con acceso readonly
    Cuando Cámaras · maxlength · #name
    Entonces 100

  @black_box @browser_contract
  Escenario: BB-ACC-03 tamano-ciclico — / · cycle · Agrandar texto
    Dado el caso BB-ACC-03 con acceso readonly
    Cuando / · cycle · Agrandar texto
    Entonces Grande;Muy grande;Normal

  @black_box @browser_contract
  Escenario: BB-ACC-04 espaciado — / · toggle · Separar letras
    Dado el caso BB-ACC-04 con acceso readonly
    Cuando / · toggle · Separar letras
    Entonces true

  @black_box @browser_contract
  Escenario: BB-ACC-05 dislexia — / · toggle · Lectura para dislexia
    Dado el caso BB-ACC-05 con acceso readonly
    Cuando / · toggle · Lectura para dislexia
    Entonces true (BB-ACC-05)

  @black_box @browser_contract
  Escenario: BB-ACC-06 alineacion — / · toggle · Alinear lectura
    Dado el caso BB-ACC-06 con acceso readonly
    Cuando / · toggle · Alinear lectura
    Entonces true (BB-ACC-06)

  @black_box @browser_contract
  Escenario: BB-ACC-07 movimiento — / · toggle · Reducir movimiento
    Dado el caso BB-ACC-07 con acceso readonly
    Cuando / · toggle · Reducir movimiento
    Entonces true (BB-ACC-07)

  @black_box @browser_contract
  Escenario: BB-ACC-08 saltar-contenido — / · focuslink · a.skip-link
    Dado el caso BB-ACC-08 con acceso readonly
    Cuando / · focuslink · a.skip-link
    Entonces main-content

  @black_box @browser_contract
  Escenario: BB-ACC-09 cerrar-menu — / · close_a11y · #accessibility-panel
    Dado el caso BB-ACC-09 con acceso readonly
    Cuando / · close_a11y · #accessibility-panel
    Entonces Cerrar menú de accesibilidad

  @black_box @browser_contract
  Escenario: BB-ACC-10 foco-inicial — Cámaras · modal_focus · #name
    Dado el caso BB-ACC-10 con acceso readonly
    Cuando Cámaras · modal_focus · #name
    Entonces Registrar cámara (BB-ACC-10)

  @black_box @browser_contract
  Escenario: BB-DET-03 fechas-invertidas — Detecciones · dates · .filters input[type=date]
    Dado el caso BB-DET-03 con acceso readonly
    Cuando Detecciones · dates · .filters input[type=date]
    Entonces 2026-12-07;2026-12-06

  @black_box @browser_contract
  Escenario: BB-DET-04 busqueda-vacia — Detecciones · empty_search · .filters input[placeholder]
    Dado el caso BB-DET-04 con acceso readonly
    Cuando Detecciones · empty_search · .filters input[placeholder]
    Entonces No hay detecciones para los filtros seleccionados.

  @black_box @browser_contract
  Escenario: BB-ALT-03 busqueda-vacia — Eventos y alertas · empty_search · .event-filters input
    Dado el caso BB-ALT-03 con acceso readonly
    Cuando Eventos y alertas · empty_search · .event-filters input
    Entonces No hay eventos para estos filtros

  @black_box @browser_contract
  Escenario: BB-LOG-03 niveles-soportados — Registros del servicio · has_options · .log-filters select
    Dado el caso BB-LOG-03 con acceso readonly
    Cuando Registros del servicio · has_options · .log-filters select
    Entonces all;INFO;WARNING;ERROR

  @black_box @browser_contract
  Escenario: BB-ALT-04 estados-ofrecidos — Eventos y alertas · options · .event-filters label:nth-child(2) select
    Dado el caso BB-ALT-04 con acceso readonly
    Cuando Eventos y alertas · options · .event-filters label:nth-child(2) select
    Entonces all;active;closed;interrupted

  @black_box @browser_contract
  Escenario: BB-MON-02 ocultar-video — Monitoreo en vivo · player · Ocultar
    Dado el caso BB-MON-02 con acceso camera
    Cuando Monitoreo en vivo · player · Ocultar
    Entonces Ocultar

  @black_box @browser_contract
  Escenario: BB-MON-03 restaurar-video — Monitoreo en vivo · player · Mostrar
    Dado el caso BB-MON-03 con acceso camera
    Cuando Monitoreo en vivo · player · Mostrar
    Entonces Mostrar

  @black_box @browser_contract
  Escenario: BB-MON-04 origen-reproductor — Monitoreo en vivo · player · Abrir original
    Dado el caso BB-MON-04 con acceso camera
    Cuando Monitoreo en vivo · player · Abrir original
    Entonces Abrir original
