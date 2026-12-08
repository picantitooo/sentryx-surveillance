# language: es
Característica: Operaciones funcionales de SentriX

  @staging @black_box
  Escenario: BB-INV-02 ticket-vigente — Ticket emitido para cuenta sintética
    Dado el caso BB-INV-02 con acceso anonimo
    Cuando Ticket emitido para cuenta sintética
    Entonces Presenta el formulario de aceptación.

  @staging @black_box
  Escenario: BB-USER-01 admin-permitido — Sesión administrador de pruebas, /users
    Dado el caso BB-USER-01 con acceso admin
    Cuando Sesión administrador de pruebas, /users
    Entonces Muestra inventario y formulario de invitación.

  @staging @black_box
  Escenario: BB-USER-02 operador-denegado — Sesión operador de pruebas, /users
    Dado el caso BB-USER-02 con acceso operator
    Cuando Sesión operador de pruebas, /users
    Entonces Muestra acceso denegado sin formulario de invitación.

  @staging @black_box
  Escenario: BB-CAM-01 nombre-99 — Nombre de 99 caracteres, fuente HTTPS de prueba
    Dado el caso BB-CAM-01 con acceso admin
    Cuando Nombre de 99 caracteres, fuente HTTPS de prueba
    Entonces El registro válido aparece en inventario.

  @staging @black_box
  Escenario: BB-CAM-02 nombre-100 — Nombre de 100 caracteres, fuente HTTPS de prueba
    Dado el caso BB-CAM-02 con acceso admin
    Cuando Nombre de 100 caracteres, fuente HTTPS de prueba
    Entonces El registro válido aparece en inventario. (BB-CAM-02)

  @staging @black_box
  Escenario: BB-CAM-03 nombre-101 — Nombre de 101 caracteres inyectado en el formulario para probar su validación
    Dado el caso BB-CAM-03 con acceso admin
    Cuando Nombre de 101 caracteres inyectado en el formulario para probar su validación
    Entonces Rechaza la entrada y conserva el formulario.

  @staging @black_box
  Escenario: BB-CAM-04 nombre-ausente — Nombre vacío y URL HTTPS sintética
    Dado el caso BB-CAM-04 con acceso operator
    Cuando Nombre vacío y URL HTTPS sintética
    Entonces Marca el nombre y vincula un mensaje accesible.

  @staging @black_box
  Escenario: BB-CAM-05 protocolo-http — Fuente HTTP sintética
    Dado el caso BB-CAM-05 con acceso operator
    Cuando Fuente HTTP sintética
    Entonces Marca la URL y conserva el formulario.

  @staging @black_box
  Escenario: BB-CAM-06 url-credenciales — URL HTTPS con marcadores ficticios de credenciales
    Dado el caso BB-CAM-06 con acceso operator
    Cuando URL HTTPS con marcadores ficticios de credenciales
    Entonces Rechaza la URL y vincula el error al campo.

  @staging @black_box
  Escenario: BB-CAM-07 nombre-blanco-normalizado — Nombre con tres espacios y URL HTTPS sintética
    Dado el caso BB-CAM-07 con acceso operator
    Cuando Nombre con tres espacios y URL HTTPS sintética
    Entonces Al recortar espacios, el campo se marca obligatorio.

  @staging @black_box
  Escenario: BB-CAM-08 url-sin-fuente — URL HTTPS sin segmento de fuente
    Dado el caso BB-CAM-08 con acceso operator
    Cuando URL HTTPS sin segmento de fuente
    Entonces Error accesible en URL y formulario abierto.

  @staging @black_box
  Escenario: BB-CAM-09 url-fuente-formato — Segmento de fuente con punto
    Dado el caso BB-CAM-09 con acceso operator
    Cuando Segmento de fuente con punto
    Entonces Error accesible en URL y formulario abierto. (BB-CAM-09)

  @staging @black_box
  Escenario: BB-CAM-12 URL vacía — {"name": "QA", "url": ""}
    Dado el caso BB-CAM-12 con acceso admin
    Cuando {"name": "QA", "url": ""}
    Entonces Ingresa una dirección HTTPS válida.

  @staging @black_box
  Escenario: BB-CAM-13 URL mal formada — {"name": "QA", "url": "no-es-una-url"}
    Dado el caso BB-CAM-13 con acceso admin
    Cuando {"name": "QA", "url": "no-es-una-url"}
    Entonces Ingresa una dirección HTTPS válida. (BB-CAM-13)

  @staging @black_box
  Escenario: BB-CAM-14 Segmento de 65 caracteres — {"name": "QA", "url": "https://media.example.test/aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"}
    Dado el caso BB-CAM-14 con acceso admin
    Cuando {"name": "QA", "url": "https://media.example.test/aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"}
    Entonces identificador de cámara válido

  @staging @black_box
  Escenario: BB-MON-01 fuente-detenida-analizando — Fuente sintética y worker aislado
    Dado el caso BB-MON-01 con acceso operator
    Cuando Fuente sintética y worker aislado
    Entonces El panel actualiza el estado operativo al iniciar el análisis.

  @staging @black_box
  Escenario: BB-DET-01 filtro-sin-coincidencias — Clase con cero filas en el conjunto sembrado
    Dado el caso BB-DET-01 con acceso operator
    Cuando Clase con cero filas en el conjunto sembrado
    Entonces Muestra estado vacío, sin mensaje de caída.

  @staging @black_box
  Escenario: BB-ALT-01 interrumpido — Cámara y estado interrumpido con datos sembrados
    Dado el caso BB-ALT-01 con acceso operator
    Cuando Cámara y estado interrumpido con datos sembrados
    Entonces Cada fila corresponde a cámara y estado; el evento no figura activo.

  @staging @black_box
  Escenario: BB-EVI-01 detalle-clip-disponible — Evento sintético con clip preparado
    Dado el caso BB-EVI-01 con acceso operator
    Cuando Evento sintético con clip preparado
    Entonces Abre el detalle y permite reproducir la evidencia.

  @staging @black_box
  Escenario: BB-LOG-01 nivel-error — Filtro ERROR con registros sembrados
    Dado el caso BB-LOG-01 con acceso operator
    Cuando Filtro ERROR con registros sembrados
    Entonces Solo muestra registros del nivel ERROR.

  @staging @black_box
  Escenario: BB-ACC-01 dialogo-abierto-cerrado — Diálogo abierto en panel de prueba y tecla Escape
    Dado el caso BB-ACC-01 con acceso operator
    Cuando Diálogo abierto en panel de prueba y tecla Escape
    Entonces Cierra el diálogo y devuelve el foco a su disparador.

  @staging @black_box
  Escenario: BB-NAV-01 regreso-resumen — Cambiar a cámaras y regresar al resumen
    Dado el caso BB-NAV-01 con acceso operator
    Cuando Cambiar a cámaras y regresar al resumen
    Entonces El resumen y su opción de navegación quedan activos.

  @staging @black_box
  Escenario: BB-ACC-02 contraste-reversible — Alternar contraste dos veces
    Dado el caso BB-ACC-02 con acceso operator
    Cuando Alternar contraste dos veces
    Entonces El control expone y restaura su estado.

  @staging @black_box
  Escenario: BB-DET-02 fecha-clase — Combinar fecha inicial y clase robo
    Dado el caso BB-DET-02 con acceso operator
    Cuando Combinar fecha inicial y clase robo
    Entonces Conserva ambos filtros y muestra filas coherentes o vacío.

  @staging @black_box
  Escenario: BB-ALT-02 estado-clase — Combinar interrumpido y robo
    Dado el caso BB-ALT-02 con acceso operator
    Cuando Combinar interrumpido y robo
    Entonces Las filas visibles coinciden o se muestra el estado vacío.

  @staging @black_box
  Escenario: BB-LOG-02 nivel-busqueda — Combinar nivel ERROR y una búsqueda sintética
    Dado el caso BB-LOG-02 con acceso operator
    Cuando Combinar nivel ERROR y una búsqueda sintética
    Entonces Muestra el estado vacío conservando el nivel.
