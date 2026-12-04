# Centro de Control Operacional · Mina Andina

[![Best Practice Analyzer](https://github.com/DevChristPhantom/mina-andina-powerbi/actions/workflows/bpa.yml/badge.svg)](https://github.com/DevChristPhantom/mina-andina-powerbi/actions/workflows/bpa.yml)

**Portafolio Power BI con datos simulados.** Mina Andina es una mina ficticia de cobre a tajo abierto, situada a 4.200 m s. n. m. El período analizado es enero–junio de 2026. Los CSV fueron generados para este ejercicio; no corresponden a una operación real.

![Recorrido de las ocho páginas](docs/img/demo.gif)

## Hallazgo central

El acarreo entregó **5.574.036 t de mineral**, un **6,2 % más** que el plan de 5.249.000 t. La planta produjo **22.060,45 t de Cu fino**, un **4,0 % menos** que el plan de 22.970 t. La brecha de Cu fino fue **−909,55 t**. ¿Por qué más mineral no se convirtió en más cobre?

- **La ley no es el problema.** La ley de cabeza ponderada fue **0,555 %**, prácticamente igual a la del plan (0,550 %).
- **El mineral extra no llegó a la planta.** De todo el mineral, **925.895 t (16,6 %)** se enviaron al stock de baja ley. La chancadora recibió 4.648.141 t y la planta procesó **4.657.356 t** (25.731 t/día, con 22,0 h de molino por día).
- **La recuperación pesa.** La recuperación ponderada fue **85,27 %**. Cada punto de recuperación equivale a unas **259 t de Cu fino** en el semestre: con 86,5 % se habrían recuperado unas 318 t más, un tercio de la brecha.

Conclusión para la gerencia: el cuello de botella está en la planta (capacidad de tratamiento y recuperación), no en el acarreo. Mover más mineral sin aumentar el tratamiento solo hace crecer el stock.

## Indicadores destacados

| Indicador | Resultado semestral |
|---|---:|
| Disponibilidad física de flota | 92,5 % |
| Camión con menor disponibilidad | CAM-07 (85,7 %) |
| MTBF / MTTR | 149,0 h / 10,9 h |
| Horas de correctivo: Motor | 1.075,4 h |
| Índice de frecuencia / severidad / accidentabilidad | 1,07 / 20,26 / 0,02 |
| Fallas elegibles anticipadas | 126 de 168 (75,0 %) |
| Días con alerta que precedieron a una falla | 179 de 198 (90,4 %) |

## Informe

Descarga el [PBIX v1.2](https://github.com/DevChristPhantom/mina-andina-powerbi/releases/tag/v1.2) para explorar el informe sin preparar el proyecto de desarrollo.

El proyecto `MinaAndina.pbip` contiene ocho páginas: Resumen ejecutivo, Acarreo, Flota, Confiabilidad, Planta y seguridad, Predictivo, Detalle de camión y Factores de temperatura. Incluye 58 medidas DAX, un grupo de cálculo temporal, parámetros de productividad y precio, un parámetro de campo para cambiar la métrica de flota, detección de anomalías en la serie de temperatura, una página de drillthrough por camión, el visual nativo de factores clave de influencia y el rol RLS `Supervisor Guardia A`.

En Factores de temperatura, los registros con vibración alta (≥2,4 g) muestran una temperatura máxima media del motor 3,19 °C mayor que el resto. Es una asociación descriptiva, no una prueba de causalidad.

| Resumen | Acarreo | Flota |
|---|---|---|
| ![](docs/img/01_resumen.png) | ![](docs/img/02_acarreo.png) | ![](docs/img/03_flota.png) |
| Confiabilidad | Planta y seguridad | Predictivo |
| ![](docs/img/04_confiabilidad.png) | ![](docs/img/05_planta_seguridad.png) | ![](docs/img/06_predictivo.png) |
| Detalle de camión | Factores de temperatura | |
| ![](docs/img/07_detalle_camion.png) | ![](docs/img/08_factores_temperatura.png) | |

## Calidad de datos

| Control | Resultado |
|---|---:|
| Filas originales de acarreo | 90.664 |
| Duplicados exactos retirados | 451 |
| Filas con código de camión normalizado | 2.793 |
| Viajes sin correspondencia de camión | 0 |
| Tonelajes inválidos retirados | 328 |
| Ciclos sin operador conservados con id 0 | 1.003 |
| Ciclos válidos | **89.885** |

La fecha operativa asigna los viajes entre las 00:00 y las 06:59 al día anterior. La planta se importa con coma decimal y el plan mensual se transforma de columnas a filas y de conceptos a columnas.

## Abrir y actualizar

1. Abre `MinaAndina.pbip` en Power BI Desktop.
2. En Power Query, cambia el parámetro `RutaDatos` a la ruta absoluta de `data/raw/` de tu equipo y actualiza.
3. Si Power BI avisa que los archivos del proyecto cambiaron externamente, aplica los cambios y actualiza las tablas.

El modelo está en TMDL para que cada tabla, relación y medida se pueda revisar en Git. [Diccionario de medidas](docs/medidas.md) · [Decisiones de diseño](docs/decisiones.md) · [Validación](docs/validacion.md).

## Autor

Christian Wilber Atamari Hancco · [GitHub](https://github.com/DevChristPhantom) · [LinkedIn](https://www.linkedin.com/in/christian-wilber-atamari-hancco-883b2132b)



