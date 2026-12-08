# language: es
Característica: Acceso público al panel SentriX

  Contexto:
    Dado un navegador nuevo sin sesión

  @production_safe @black_box @state_transition
  Esquema del escenario: <caso> exige autenticación al abrir un área privada
    Cuando solicito el área privada "<ruta>"
    Entonces el navegador me lleva al ingreso sin mostrar datos privados

    Ejemplos:
      | caso         | ruta   |
      | BB-AUTH-01   | /      |
      | BB-AUTH-02   | /users |

  @production_safe @black_box @equivalence
  Escenario: BB-INV-01 rechaza una invitación sin ticket
    Cuando abro una invitación sin ticket
    Entonces se explica que la invitación no es válida o venció
