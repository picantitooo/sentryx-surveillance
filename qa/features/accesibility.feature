# language: es

Característica: Accesibilidad del panel

  Contexto:
    Dado que he iniciado sesión como operador

  @black_box @production_safe @use_case
  Escenario: BB-ACC-02 Activar y desactivar el contraste
    Cuando abro el menú de accesibilidad
    Y activo el contraste
    Entonces se aplica el modo de contraste
    Cuando desactivo el contraste
    Entonces se restablece la apariencia inicial

  @black_box @production_safe @use_case
  Escenario: BB-ACC-01 Recuperar el foco al cerrar un diálogo
    Dado que he abierto un diálogo mediante el teclado
    Cuando presiono la tecla Escape
    Entonces el diálogo se cierra
    Y el foco regresa al elemento que abrió el diálogo