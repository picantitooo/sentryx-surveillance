# language: es

Característica: Validación del registro de cámaras

  Contexto:
    Dado que he iniciado sesión como administrador de QA
    Y me encuentro en el inventario de cámaras

  @black_box @equivalence @isolated
  Escenario: BB-CAM-04 Rechazar una cámara sin nombre
    Cuando abro el formulario de registro de cámaras
    Y dejo vacío el campo nombre
    Y ingreso una URL válida de prueba
    Y intento registrar la cámara
    Entonces se muestra un mensaje de validación en el campo nombre
    Y la cámara no se registra

  @black_box @boundary @isolated
  Esquema del escenario: <caso> Validar longitud del nombre
    Cuando abro el formulario de registro de cámaras
    Y ingreso un nombre de <longitud> caracteres
    Y ingreso una URL válida de prueba
    Entonces el campo presenta el comportamiento "<resultado>"

    Ejemplos:
      | caso      | longitud | resultado |
      | BB-CAM-01 | 99       | aceptado  |
      | BB-CAM-02 | 100      | aceptado  |
      | BB-CAM-03 | 101      | rechazado |