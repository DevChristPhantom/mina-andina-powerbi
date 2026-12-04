# Validación del proyecto

Cifras comprobadas con un cálculo independiente sobre los CSV simulados y contrastadas con el informe en Power BI Desktop.

| Control | Resultado |
|---|---:|
| Ciclos originales / duplicados / tonelajes inválidos / válidos | 90.664 / 451 / 328 / 89.885 |
| Mineral real / plan | 5.574.036,2 t / 5.249.000 t |
| Cu fino real / plan | 22.060,45 t / 22.970 t |
| Cumplimiento mineral / Cu fino | 106,19 % / 96,04 % |
| Disponibilidad física / CAM-07 | 92,48 % / 85,69 % |
| MTBF / MTTR | 149,04 h / 10,94 h |
| IF / IS / IA | 1,066 / 20,259 / 0,0216 |
| Fallas elegibles / anticipadas | 168 / 126 (75,0 %) |
| Alertas confirmadas / total | 179 / 198 (90,4 %) |

La prueba de RLS con **Ver como > Supervisor Guardia A** redujo el total de acarreo mostrado de aproximadamente 21 a 7 millones de toneladas; al detener la simulación, volvió al total. La exportación PDF contiene ocho páginas. El PBIP se abrió y guardó en Power BI Desktop; se exportó un PBIX independiente. Tabular Editor 2.29 ejecutó el conjunto de reglas BPA sobre el TMDL con código de salida 0. Las advertencias de estilo no se han tratado como errores de integridad del modelo.

Se comprobó en Power BI Desktop que el parámetro de campo cambia el gráfico de flota a Toneladas, que el drillthrough desde un camión abre su detalle filtrado (CAM-04 en la captura), y que Factores de temperatura muestra un resultado calculado: vibración alta asociada a +3,19 °C de temperatura máxima media. El visual de temperatura de Predictivo tiene activada la detección de anomalías. Las capturas y el PDF se generaron desde la versión 1.2.

La revisión BPA excluye las tablas calculadas de la regla `DAX_MEASURES_UNQUALIFIED`: el parámetro de campo usa `NAMEOF` con referencias calificadas, como requiere Power BI. La regla sigue activa para medidas, columnas calculadas, KPI y elementos de cálculo.

Al abrir en otro equipo, actualice el parámetro `RutaDatos` para apuntar a `data/raw/`.

