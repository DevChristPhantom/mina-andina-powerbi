# Decisiones del modelo

## Fecha operativa

Se resta siete horas a `fecha_hora_inicio` antes de extraer la fecha. Un viaje a las 03:00 del 6 de enero pertenece al turno Noche del 5. La relación activa de acarreo usa `fecha_operativa`.

## Calidad de acarreo

Se quitaron 451 duplicados exactos. Los códigos de camión se normalizan antes de unirlos a `dim_equipo`; no quedaron viajes sin camión. Se excluyen 328 viajes con toneladas fuera de `(0, capacidad × 1,15]`. Los 1.003 ciclos sin operador quedan asociados a la fila `Sin operador` mediante `operador_id = 0`.

## Palas

`pala_id` tiene una relación inactiva con `dim_equipo`. Esto evita dos rutas activas entre la dimensión y acarreo. Las medidas de palas pueden usar `USERELATIONSHIP`.

## Plan y horas hombre

El plan y las horas hombre tienen granularidad mensual. Las medidas reparten cada total mensual por los días del mes y suman solo los días visibles de `Calendario`; así un total mensual no se repite entero en cada día.

## Planta

El CSV se separa por punto y coma y sus números usan coma decimal. El paso de tipos aplica cultura `es-ES`, que en esta instalación interpreta correctamente `120,69` como 120,69. Se verificó el total de Cu fino (22.060,45 t) contra el archivo fuente.

## Seguridad

El rol `Supervisor Guardia A` filtra `dim_operador[guardia] = "A"`; el filtro llega a los viajes por la relación activa. Los incidentes y horas hombre representan el conjunto de la mina y no se atribuyen a una guardia concreta.

## Telemetría

Una falla elegible de Motor, Transmisión o Neumáticos se considera anticipada si el mismo equipo tuvo una alerta entre tres días antes y el día de inicio. La precisión toma cada día con alerta y busca una falla del mismo equipo en los tres días siguientes. Los CSV se leen en UTF-8 para conservar los nombres acentuados de sistemas y tipos de equipo.

## Límite del ejemplo

Todos los datos son simulados. Los indicadores son una práctica de modelado y no constituyen un reporte operacional real.
