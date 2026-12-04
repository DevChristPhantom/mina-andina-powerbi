# Diccionario de medidas DAX

Las medidas viven en `_Medidas` y se agrupan por función. Las cifras de ejemplo corresponden al semestre completo, sin filtros. En porcentajes y promedios, el resultado cambia con el contexto de la visual.

## 01 Acarreo

### Toneladas

```dax
Toneladas = SUM(fact_ciclos_acarreo[toneladas])
```

Se calcula en el contexto de fechas y dimensiones seleccionado en el informe.

### Toneladas mineral

```dax
Toneladas mineral = CALCULATE([Toneladas],dim_frente[material] = "Mineral")
```

5.574.036 t en enero–junio de 2026.

### Toneladas desmonte

```dax
Toneladas desmonte = CALCULATE([Toneladas],dim_frente[material] = "Desmonte")
```

Se calcula en el contexto de fechas y dimensiones seleccionado en el informe.

### Ratio de desbroce

```dax
Ratio de desbroce = DIVIDE([Toneladas desmonte],[Toneladas mineral])
```

Se calcula en el contexto de fechas y dimensiones seleccionado en el informe.

### Ley media ponderada

```dax
Ley media ponderada = VAR Mineral = CALCULATETABLE(fact_ciclos_acarreo,dim_destino[destino] = "Chancadora primaria")
RETURN DIVIDE(SUMX(Mineral,fact_ciclos_acarreo[toneladas]*fact_ciclos_acarreo[ley_cu_pct]),SUMX(Mineral,fact_ciclos_acarreo[toneladas]))
```

Se calcula en el contexto de fechas y dimensiones seleccionado en el informe.

### Ciclos

```dax
Ciclos = COUNTROWS(fact_ciclos_acarreo)
```

Se calcula en el contexto de fechas y dimensiones seleccionado en el informe.

### Tiempo de ciclo promedio (min)

```dax
Tiempo de ciclo promedio (min) = AVERAGE(fact_ciclos_acarreo[min_ciclo])
```

Se calcula en el contexto de fechas y dimensiones seleccionado en el informe.

### Tiempo de ciclo P90 (min)

```dax
Tiempo de ciclo P90 (min) = PERCENTILEX.INC(fact_ciclos_acarreo,fact_ciclos_acarreo[min_ciclo],0.9)
```

Se calcula en el contexto de fechas y dimensiones seleccionado en el informe.

### Combustible por tonelada (L/t)

```dax
Combustible por tonelada (L/t) = DIVIDE(SUM(fact_ciclos_acarreo[combustible_l]),[Toneladas])
```

Se calcula en el contexto de fechas y dimensiones seleccionado en el informe.

### Toneladas promedio 7 días

```dax
Toneladas promedio 7 días = VAR Ventana = DATESINPERIOD(Calendario[Fecha],MAX(Calendario[Fecha]),-7,DAY)
RETURN AVERAGEX(Ventana,[Toneladas])
```

Se calcula en el contexto de fechas y dimensiones seleccionado en el informe.

## 02 Flota

### Temperatura máxima motor (°C)

```dax
Temperatura máxima motor (°C) = MAX(fact_telemetria_diaria[temp_motor_max_c])
```

Se usa en la serie diaria de Predictivo, el detalle del camión y Factores de temperatura.

### Horas calendario

```dax
Horas calendario = COUNTROWS(fact_tiempos_equipo)*12
```

Se calcula en el contexto de fechas y dimensiones seleccionado en el informe.

### Horas operativas

```dax
Horas operativas = SUM(fact_tiempos_equipo[h_operativas])
```

Se calcula en el contexto de fechas y dimensiones seleccionado en el informe.

### Horas disponibles

```dax
Horas disponibles = VAR CalendarioH = [Horas calendario]
RETURN CalendarioH-SUM(fact_tiempos_equipo[h_mant_programado])-SUM(fact_tiempos_equipo[h_mant_correctivo])
```

Se calcula en el contexto de fechas y dimensiones seleccionado en el informe.

### Disponibilidad física

```dax
Disponibilidad física = DIVIDE([Horas disponibles],[Horas calendario])
```

92,5 % de la flota en el semestre.

### Utilización

```dax
Utilización = DIVIDE([Horas operativas],[Horas disponibles])
```

Se calcula en el contexto de fechas y dimensiones seleccionado en el informe.

### Productividad (t/h operativa)

```dax
Productividad (t/h operativa) = DIVIDE([Toneladas],[Horas operativas])
```

Se calcula en el contexto de fechas y dimensiones seleccionado en el informe.

### Productividad nominal

```dax
Productividad nominal = SELECTEDVALUE(ParametroProductividad[Valor],600)
```

Se calcula en el contexto de fechas y dimensiones seleccionado en el informe.

### Rendimiento

```dax
Rendimiento = DIVIDE([Productividad (t/h operativa)],[Productividad nominal])
```

Se calcula en el contexto de fechas y dimensiones seleccionado en el informe.

### Índice OEE minero

```dax
Índice OEE minero = [Disponibilidad física]*[Utilización]*[Rendimiento]
```

Se calcula en el contexto de fechas y dimensiones seleccionado en el informe.

### Camión crítico

```dax
Camión crítico = MINX(TOPN(1,FILTER(ALL(dim_equipo),dim_equipo[tipo]="Camión"),[Disponibilidad física],ASC),dim_equipo[codigo])
```

Se calcula en el contexto de fechas y dimensiones seleccionado en el informe.

## 03 Confiabilidad

### Número de fallas

```dax
Número de fallas = COUNTROWS(fact_fallas)
```

Se calcula en el contexto de fechas y dimensiones seleccionado en el informe.

### MTBF (h)

```dax
MTBF (h) = DIVIDE([Horas operativas],[Número de fallas])
```

149,0 horas operativas por falla.

### MTTR (h)

```dax
MTTR (h) = DIVIDE(SUM(fact_fallas[duracion_h]),[Número de fallas])
```

10,9 horas por reparación.

### Horas de correctivo por sistema

```dax
Horas de correctivo por sistema = SUM(fact_fallas[duracion_h])
```

Se calcula en el contexto de fechas y dimensiones seleccionado en el informe.

### % acumulado Pareto

```dax
% acumulado Pareto = VAR HorasActual = [Horas de correctivo por sistema]
VAR Sistemas = ADDCOLUMNS(ALLSELECTED(fact_fallas[sistema]),"@Horas",[Horas de correctivo por sistema])
RETURN DIVIDE(SUMX(FILTER(Sistemas,[@Horas]>=HorasActual),[@Horas]),SUMX(Sistemas,[@Horas]))
```

Se calcula en el contexto de fechas y dimensiones seleccionado en el informe.

### Clase ABC

```dax
Clase ABC = VAR Acumulado = [% acumulado Pareto]
RETURN SWITCH(TRUE(),Acumulado<=0.8,"A",Acumulado<=0.95,"B","C")
```

Se calcula en el contexto de fechas y dimensiones seleccionado en el informe.

## 04 Planta y plan

### Cu fino (t)

```dax
Cu fino (t) = SUM(planta_concentradora[cu_fino_t])
```

22.060,45 t en enero–junio de 2026.

### Ley de cabeza ponderada

```dax
Ley de cabeza ponderada = DIVIDE(SUMX(planta_concentradora,planta_concentradora[tonelaje_procesado_t]*planta_concentradora[ley_cabeza_cu_pct]),SUM(planta_concentradora[tonelaje_procesado_t]))
```

Se calcula en el contexto de fechas y dimensiones seleccionado en el informe.

### Recuperación ponderada

```dax
Recuperación ponderada = VAR CobreContenido = SUMX(planta_concentradora,planta_concentradora[tonelaje_procesado_t]*planta_concentradora[ley_cabeza_cu_pct]/100)
RETURN DIVIDE([Cu fino (t)],CobreContenido)
```

Se calcula en el contexto de fechas y dimensiones seleccionado en el informe.

### Plan mineral (t)

```dax
Plan mineral (t) = VAR Dias = VALUES(Calendario[Fecha])
RETURN SUMX(Dias,VAR Dia = Calendario[Fecha] VAR Mes = DATE(YEAR(Dia),MONTH(Dia),1) VAR TotalMes = LOOKUPVALUE(plan_mensual[mineral_t],plan_mensual[mes],Mes) RETURN DIVIDE(TotalMes,DAY(EOMONTH(Dia,0))))
```

Se calcula en el contexto de fechas y dimensiones seleccionado en el informe.

### Plan desmonte (t)

```dax
Plan desmonte (t) = VAR Dias = VALUES(Calendario[Fecha])
RETURN SUMX(Dias,VAR Dia = Calendario[Fecha] VAR Mes = DATE(YEAR(Dia),MONTH(Dia),1) VAR TotalMes = LOOKUPVALUE(plan_mensual[desmonte_t],plan_mensual[mes],Mes) RETURN DIVIDE(TotalMes,DAY(EOMONTH(Dia,0))))
```

Se calcula en el contexto de fechas y dimensiones seleccionado en el informe.

### Plan Cu fino (t)

```dax
Plan Cu fino (t) = VAR Dias = VALUES(Calendario[Fecha])
RETURN SUMX(Dias,VAR Dia = Calendario[Fecha] VAR Mes = DATE(YEAR(Dia),MONTH(Dia),1) VAR TotalMes = LOOKUPVALUE(plan_mensual[cu_fino_t],plan_mensual[mes],Mes) RETURN DIVIDE(TotalMes,DAY(EOMONTH(Dia,0))))
```

Se calcula en el contexto de fechas y dimensiones seleccionado en el informe.

### % cumplimiento mineral

```dax
% cumplimiento mineral = DIVIDE([Toneladas mineral],[Plan mineral (t)])
```

106,2 % del plan semestral.

### % cumplimiento Cu fino

```dax
% cumplimiento Cu fino = DIVIDE([Cu fino (t)],[Plan Cu fino (t)])
```

96,0 % del plan semestral.

### Brecha Cu fino (t)

```dax
Brecha Cu fino (t) = [Cu fino (t)]-[Plan Cu fino (t)]
```

Se calcula en el contexto de fechas y dimensiones seleccionado en el informe.

### Cu fino MTD

```dax
Cu fino MTD = TOTALMTD([Cu fino (t)],Calendario[Fecha])
```

Se calcula en el contexto de fechas y dimensiones seleccionado en el informe.

### Cu fino YTD

```dax
Cu fino YTD = TOTALYTD([Cu fino (t)],Calendario[Fecha])
```

Se calcula en el contexto de fechas y dimensiones seleccionado en el informe.

### Cu fino mes anterior

```dax
Cu fino mes anterior = CALCULATE([Cu fino (t)],DATEADD(Calendario[Fecha],-1,MONTH))
```

Se calcula en el contexto de fechas y dimensiones seleccionado en el informe.

### Var % vs mes anterior

```dax
Var % vs mes anterior = DIVIDE([Cu fino (t)]-[Cu fino mes anterior],[Cu fino mes anterior])
```

Se calcula en el contexto de fechas y dimensiones seleccionado en el informe.

### Precio del cobre

```dax
Precio del cobre = SELECTEDVALUE(ParametroPrecio[Valor],4.5)
```

Se calcula en el contexto de fechas y dimensiones seleccionado en el informe.

### Ingreso estimado (US$)

```dax
Ingreso estimado (US$) = [Cu fino (t)]*2204.62*[Precio del cobre]
```

Se calcula en el contexto de fechas y dimensiones seleccionado en el informe.

## 05 Seguridad

### Horas hombre

```dax
Horas hombre = VAR Dias = VALUES(Calendario[Fecha])
RETURN SUMX(Dias,VAR Dia=Calendario[Fecha] VAR Mes=DATE(YEAR(Dia),MONTH(Dia),1) VAR TotalMes=LOOKUPVALUE(horas_hombre_mensual[horas_hombre],horas_hombre_mensual[mes],Mes) RETURN DIVIDE(TotalMes,DAY(EOMONTH(Dia,0))))
```

Se calcula en el contexto de fechas y dimensiones seleccionado en el informe.

### Accidentes incapacitantes

```dax
Accidentes incapacitantes = CALCULATE(COUNTROWS(fact_incidentes),fact_incidentes[tipo]="Accidente incapacitante")
```

Se calcula en el contexto de fechas y dimensiones seleccionado en el informe.

### Días perdidos

```dax
Días perdidos = SUM(fact_incidentes[dias_perdidos])
```

Se calcula en el contexto de fechas y dimensiones seleccionado en el informe.

### Índice de frecuencia (IF)

```dax
Índice de frecuencia (IF) = DIVIDE([Accidentes incapacitantes]*1000000,[Horas hombre])
```

1,07 accidentes incapacitantes por millón de horas hombre.

### Índice de severidad (IS)

```dax
Índice de severidad (IS) = DIVIDE([Días perdidos]*1000000,[Horas hombre])
```

Se calcula en el contexto de fechas y dimensiones seleccionado en el informe.

### Índice de accidentabilidad (IA)

```dax
Índice de accidentabilidad (IA) = DIVIDE([Índice de frecuencia (IF)]*[Índice de severidad (IS)],1000)
```

Se calcula en el contexto de fechas y dimensiones seleccionado en el informe.

### Días sin accidente incapacitante

```dax
Días sin accidente incapacitante = VAR Ultima=MAX(Calendario[Fecha]) VAR Accidente=CALCULATE(MAX(fact_incidentes[fecha]),REMOVEFILTERS(Calendario),fact_incidentes[tipo]="Accidente incapacitante",fact_incidentes[fecha]<=Ultima) RETURN DATEDIFF(COALESCE(Accidente,DATE(2025,12,31)),Ultima,DAY)
```

Se calcula en el contexto de fechas y dimensiones seleccionado en el informe.

## 06 Predictivo

### Días con alerta

```dax
Días con alerta = CALCULATE(COUNTROWS(fact_telemetria_diaria),fact_telemetria_diaria[n_alertas]>0)
```

Se calcula en el contexto de fechas y dimensiones seleccionado en el informe.

### Fallas elegibles

```dax
Fallas elegibles = CALCULATE([Número de fallas],fact_fallas[sistema] IN {"Motor","Transmisión","Neumáticos"})
```

Se calcula en el contexto de fechas y dimensiones seleccionado en el informe.

### Fallas anticipadas

```dax
Fallas anticipadas = VAR Elegibles=FILTER(fact_fallas,fact_fallas[sistema] IN {"Motor","Transmisión","Neumáticos"}) RETURN SUMX(Elegibles,VAR Equipo=fact_fallas[equipo_id] VAR Dia=DATE(YEAR(fact_fallas[inicio]),MONTH(fact_fallas[inicio]),DAY(fact_fallas[inicio])) VAR Alertas=CALCULATE(COUNTROWS(fact_telemetria_diaria),REMOVEFILTERS(Calendario),fact_telemetria_diaria[equipo_id]=Equipo,fact_telemetria_diaria[fecha]>=Dia-3,fact_telemetria_diaria[fecha]<=Dia,fact_telemetria_diaria[n_alertas]>0) RETURN IF(Alertas>0,1,0))
```

Se calcula en el contexto de fechas y dimensiones seleccionado en el informe.

### % fallas anticipadas

```dax
% fallas anticipadas = DIVIDE([Fallas anticipadas],[Fallas elegibles])
```

75,0 %: 126 de 168 fallas elegibles.

### Alertas confirmadas

```dax
Alertas confirmadas = VAR Alertas=FILTER(fact_telemetria_diaria,fact_telemetria_diaria[n_alertas]>0) RETURN SUMX(Alertas,VAR Equipo=fact_telemetria_diaria[equipo_id] VAR Dia=fact_telemetria_diaria[fecha] VAR Fallas=CALCULATE(COUNTROWS(fact_fallas),REMOVEFILTERS(Calendario),fact_fallas[equipo_id]=Equipo,fact_fallas[inicio]>=Dia,fact_fallas[inicio]<Dia+4) RETURN IF(Fallas>0,1,0))
```

Se calcula en el contexto de fechas y dimensiones seleccionado en el informe.

### Precisión de alertas

```dax
Precisión de alertas = DIVIDE([Alertas confirmadas],[Días con alerta])
```

90,4 %: 179 de 198 días con alerta.

### Falsas alarmas

```dax
Falsas alarmas = [Días con alerta]-[Alertas confirmadas]
```

Se calcula en el contexto de fechas y dimensiones seleccionado en el informe.

## 02 Flota

### Color disponibilidad

```dax
Color disponibilidad = SWITCH(TRUE(),[Disponibilidad física]>=0.9,"#198C64",[Disponibilidad física]>=0.85,"#D9A441","#C75050")
```

Se calcula en el contexto de fechas y dimensiones seleccionado en el informe.

## 04 Planta y plan

### Color cumplimiento

```dax
Color cumplimiento = SWITCH(TRUE(),[% cumplimiento Cu fino]>=1,"#198C64",[% cumplimiento Cu fino]>=0.95,"#D9A441","#C75050")
```

Se calcula en el contexto de fechas y dimensiones seleccionado en el informe.
