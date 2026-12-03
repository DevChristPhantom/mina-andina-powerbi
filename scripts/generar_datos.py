"""
Genera los datos SIMULADOS de "Mina Andina" (mina ficticia de cobre a tajo abierto, 4,200 m s.n.m.).
Periodo: 1 de enero al 30 de junio de 2026. Dos turnos de 12 h (Día 07:00-19:00, Noche 19:00-07:00).

Ningún dato pertenece a una empresa real. Los errores de calidad (duplicados, códigos mal escritos,
tonelajes imposibles, formato regional en planta, plan en formato ancho) se insertan A PROPÓSITO
para practicar la limpieza en Power Query.

Uso:  python generar_datos.py  [carpeta_salida]
"""
import csv
import datetime as dt
import math
import os
import random
import sys

random.seed(4200)
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", "data", "raw")
os.makedirs(OUT, exist_ok=True)

INICIO = dt.date(2026, 1, 1)
DIAS = 181  # hasta 30/06/2026
TURNOS = ["Día", "Noche"]
GUARDIAS = ["A", "B", "C"]


def guardia_de(dia_idx, turno_idx):
    return GUARDIAS[(2 * dia_idx + turno_idx) % 3]


def w(nombre, cabecera, filas, sep=",", encoding="utf-8"):
    with open(os.path.join(OUT, nombre), "w", newline="", encoding=encoding) as f:
        wr = csv.writer(f, delimiter=sep)
        wr.writerow(cabecera)
        wr.writerows(filas)


# ---------------------------------------------------------------- dimensiones
camiones = []
for i in range(1, 13):
    if i <= 8:
        camiones.append((i, f"CAM-{i:02d}", "Camión", "CAT 793F", 220, "Flota 793F"))
    else:
        camiones.append((i, f"CAM-{i:02d}", "Camión", "Komatsu 930E", 290, "Flota 930E"))
palas = [
    (101, "PAL-01", "Pala", "P&H 4100XPC", 0, "Carguío"),
    (102, "PAL-02", "Pala", "P&H 4100XPC", 0, "Carguío"),
    (103, "CF-01", "Cargador", "CAT 994K", 0, "Carguío"),
]
w("dim_equipo.csv", ["equipo_id", "codigo", "tipo", "modelo", "capacidad_t", "flota"], camiones + palas)

operadores = []
for i in range(1, 37):
    g = GUARDIAS[(i - 1) // 12]
    exp = random.randint(1, 15)
    operadores.append((i, f"OP-{i:03d}", g, exp))
w("dim_operador.csv", ["operador_id", "codigo_operador", "guardia", "experiencia_anios"], operadores)
op_factor = {o[0]: 0.93 + 0.012 * o[3] + random.uniform(-0.06, 0.06) for o in operadores}

frentes = [
    (1, "F1-B4150", "Fase 3 Norte", "Mineral", 0.62),
    (2, "F2-B4120", "Fase 4 Sur", "Mineral", 0.47),
    (3, "F3-B4180", "Fase 3 Norte", "Desmonte", 0.0),
    (4, "F4-B4200", "Fase 5 Este", "Desmonte", 0.0),
]
w("dim_frente.csv", ["frente_id", "frente", "fase", "material", "ley_media_cu_pct"], frentes)
destinos = [
    (1, "Chancadora primaria", "Mineral", 3.4),
    (2, "Stock baja ley", "Mineral", 2.6),
    (3, "Botadero Norte", "Desmonte", 2.9),
    (4, "Botadero Sur", "Desmonte", 4.1),
]
w("dim_destino.csv", ["destino_id", "destino", "material", "distancia_km"], destinos)

# ---------------------------------------------------------------- fallas (confiabilidad)
SISTEMAS = [("Motor", 0.22, 14), ("Neumáticos", 0.30, 6), ("Hidráulico", 0.18, 8),
            ("Eléctrico", 0.15, 5), ("Transmisión", 0.10, 22), ("Frenos", 0.05, 7)]
tasa_falla = {c[0]: 1 / 210 for c in camiones}  # fallas por hora calendario
tasa_falla[7] = 1 / 65    # CAM-07: camión problemático
tasa_falla[11] = 1 / 120  # CAM-11

horas_totales = DIAS * 24
fallas = []
fid = 1
for c in camiones:
    t = random.expovariate(tasa_falla[c[0]])
    while t < horas_totales - 1:
        r = random.random()
        acc = 0
        for nombre, p, med in SISTEMAS:
            acc += p
            if r <= acc:
                break
        dur = round(min(max(random.lognormvariate(math.log(med), 0.5), 1.0), 60), 1)
        inicio = dt.datetime.combine(INICIO, dt.time(7, 0)) + dt.timedelta(hours=t)
        fallas.append([fid, c[0], inicio, dur, nombre])
        fid += 1
        t += dur + random.expovariate(tasa_falla[c[0]])

# mantenimiento preventivo: cada 18 días, 8 h en turno día, desfasado por camión
pm = set()
for c in camiones:
    d = (c[0] * 3) % 18
    while d < DIAS:
        pm.add((c[0], d))
        d += 18

# horas de mantenimiento correctivo por camión y turno (reparte la falla en los turnos que toca)
mc = {}
for f in fallas:
    ini = f[2]
    fin = ini + dt.timedelta(hours=f[3])
    cur = ini
    while cur < fin:
        base = dt.datetime.combine(INICIO, dt.time(7, 0))
        k = int((cur - base).total_seconds() // (12 * 3600))  # índice de turno
        lim = base + dt.timedelta(hours=12 * (k + 1))
        seg = (min(fin, lim) - cur).total_seconds() / 3600
        mc[(f[1], k)] = mc.get((f[1], k), 0) + seg
        cur = min(fin, lim)

# ---------------------------------------------------------------- tiempos, ciclos y telemetría
tiempos, ciclos = [], []
cid = 1
asign_pala = {}
for d in range(DIAS):
    fecha = INICIO + dt.timedelta(days=d)
    mes = fecha.month
    for ti, turno in enumerate(TURNOS):
        k = 2 * d + ti
        g = guardia_de(d, ti)
        ops = [o[0] for o in operadores if o[2] == g]
        random.shuffle(ops)
        for c in camiones:
            eid, _, _, _, cap, _ = c
            h_mc = round(min(mc.get((eid, k), 0), 12), 2)
            h_mp = 8.0 if (ti == 0 and (eid, d) in pm and h_mc < 4) else 0.0
            # standby: más en temporada de lluvias (ene-mar) y de noche
            sb_base = 0.9 if mes <= 3 else 0.4
            h_sb = round(min(random.uniform(0, sb_base * (1.4 if ti == 1 else 1)), 12), 2)
            h_dem = round(random.uniform(0.8, 1.8), 2)
            resto = 12 - h_mc - h_mp
            if resto <= 0:
                h_sb, h_dem = 0, 0
            elif h_sb + h_dem > resto:
                esc = resto / (h_sb + h_dem)
                h_sb, h_dem = round(h_sb * esc, 2), round(h_dem * esc, 2)
            h_op = round(max(12 - h_mc - h_mp - h_sb - h_dem, 0), 2)
            tiempos.append([fecha.isoformat(), turno, eid, h_op, h_dem, h_sb, h_mp, h_mc])
            if h_op < 0.3:
                continue
            op = ops[eid - 1] if random.random() > 0.01 else None
            pala = 101 + (eid % 3)
            # ruta del turno: ~25 % mineral
            if random.random() < 0.245:
                fr = 1 if random.random() < 0.55 else 2
                de = 1 if random.random() < 0.85 else 2
            else:
                fr = random.choice([3, 4])
                de = random.choice([3, 4])
            dist = destinos[de - 1][3]
            t_cur = dt.datetime.combine(fecha, dt.time(7 if ti == 0 else 19, 0)) + dt.timedelta(minutes=random.uniform(10, 40))
            minutos_disp = h_op * 60
            usados = 0
            fopf = op_factor.get(op, 0.95) if op else 0.95
            while True:
                esp = max(random.gauss(3.5 if pala != 103 else 5.0, 1.5), 0.3)
                car = max(random.gauss(2.6 if pala != 103 else 4.1, 0.4), 1.2)
                f_noche = 0.94 if ti == 1 else 1.0
                vel_c = random.gauss(17.5, 1.5) * fopf * f_noche  # km/h cargado (pendiente)
                vel_v = random.gauss(31, 2) * fopf * f_noche
                aca = dist / vel_c * 60
                desc = max(random.gauss(1.1, 0.2), 0.5)
                ret = dist / vel_v * 60
                total = esp + car + aca + desc + ret
                if usados + total > minutos_disp:
                    break
                ton = round(cap * random.gauss(0.95, 0.04) * (0.98 + 0.02 * fopf), 1)
                ley = ""
                if fr in (1, 2):
                    ley = round(max(random.gauss(frentes[fr - 1][4] * (0.45 if de == 2 else 1), 0.07), 0.08), 3)
                comb = round((aca + ret) / 60 * (210 if cap == 220 else 265) * random.uniform(0.9, 1.1), 1)
                ciclos.append([cid, t_cur.strftime("%Y-%m-%dT%H:%M:%S"), f"CAM-{eid:02d}", pala, op if op else "",
                               fr, de, ton, ley, round(esp, 2), round(car, 2), round(aca, 2), round(desc, 2),
                               round(ret, 2), comb])
                cid += 1
                usados += total
                t_cur += dt.timedelta(minutes=total)

# ---- ensuciar ciclos (para Power Query)
sucio = []
for row in ciclos:
    r = list(row)
    x = random.random()
    if x < 0.012:
        r[2] = r[2].lower()
    elif x < 0.022:
        r[2] = r[2] + " "
    elif x < 0.030:
        r[2] = r[2].replace("-", "")
    y = random.random()
    if y < 0.0015:
        r[7] = 0
    elif y < 0.0025:
        r[7] = -r[7]
    elif y < 0.0040:
        r[7] = 999.9
    sucio.append(r)
    if random.random() < 0.005:
        sucio.append(list(r))  # duplicado exacto
w("fact_ciclos_acarreo.csv",
  ["ciclo_id", "fecha_hora_inicio", "camion", "pala_id", "operador_id", "frente_id", "destino_id", "toneladas",
   "ley_cu_pct", "min_espera", "min_carga", "min_acarreo", "min_descarga", "min_retorno", "combustible_l"],
  sucio)
w("fact_tiempos_equipo.csv",
  ["fecha", "turno", "equipo_id", "h_operativas", "h_demora", "h_standby", "h_mant_programado", "h_mant_correctivo"],
  tiempos)
w("fact_fallas.csv", ["falla_id", "equipo_id", "inicio", "duracion_h", "sistema"],
  [[f[0], f[1], f[2].strftime("%Y-%m-%d %H:%M"), f[3], f[4]] for f in fallas])

# telemetría diaria: temperatura de motor sube 1-4 días antes de fallas de Motor/Transmisión;
# presión mínima de neumáticos cae antes de fallas de Neumáticos
tele = []
for c in camiones:
    eid = c[0]
    fs = [f for f in fallas if f[1] == eid]
    for d in range(DIAS):
        fecha = INICIO + dt.timedelta(days=d)
        temp = random.gauss(92, 2.2)
        psi = random.gauss(102, 3)
        vib = random.gauss(2.1, 0.25)
        for f in fs:
            dias_antes = (f[2].date() - fecha).days
            if 0 <= dias_antes <= 3 and random.random() < 0.42:
                if f[4] in ("Motor", "Transmisión"):
                    temp += random.uniform(8, 15) * (1 - dias_antes / 5)
                    vib += random.uniform(0.6, 1.2)
                if f[4] == "Neumáticos":
                    psi -= random.uniform(14, 24) * (1 - dias_antes / 5)
        if random.random() < 0.012:
            temp += random.uniform(9, 12)  # falsas alarmas
        alertas = int(temp > 100) + int(psi < 88) + int(vib > 3.0)
        tele.append([fecha.isoformat(), eid, round(temp, 1), round(psi, 1), round(vib, 2), alertas])
w("fact_telemetria_diaria.csv", ["fecha", "equipo_id", "temp_motor_max_c", "presion_neumatico_min_psi",
                                 "vibracion_rms_g", "n_alertas"], tele)

# ---------------------------------------------------------------- planta (formato regional: ; y coma decimal)
def fecha_op(ts):
    t = dt.datetime.strptime(ts, "%Y-%m-%dT%H:%M:%S")
    return (t - dt.timedelta(hours=7)).date()


chanc = {}
for r in ciclos:
    if r[6] == 1:
        fd = fecha_op(r[1])
        t, tl = chanc.get(fd, (0, 0))
        chanc[fd] = (t + r[7], tl + r[7] * r[8])
planta = []
stock = 40000.0
for d in range(DIAS):
    fecha = INICIO + dt.timedelta(days=d)
    ent, tl = chanc.get(fecha, (0, 0))
    ley_ent = tl / ent if ent else 0.5
    stock += ent
    horas = round(min(24, random.gauss(22.3, 1.0)), 1)
    if random.random() < 0.03:
        horas = round(random.uniform(8, 16), 1)
    proc = min(stock, 1180 * horas * random.uniform(0.97, 1.03))
    stock -= proc
    ley = max(ley_ent + random.gauss(0, 0.015), 0.2)
    rec = min(max(84 + 8 * (ley - 0.4) + random.gauss(0, 0.8), 78), 92.5)
    fino = proc * ley / 100 * rec / 100
    num = lambda v, n: f"{v:.{n}f}".replace(".", ",")
    planta.append([fecha.strftime("%d/%m/%Y"), num(proc, 1), num(ley, 3), num(rec, 2), num(fino, 2), num(horas, 1)])
w("planta_concentradora.csv", ["Fecha", "Tonelaje procesado (t)", "Ley cabeza Cu (%)", "Recuperación (%)",
                               "Cu fino (t)", "Horas operación molino"], planta, sep=";", encoding="utf-8-sig")

# ---------------------------------------------------------------- plan mensual (formato ancho)
meses = ["Ene-26", "Feb-26", "Mar-26", "Abr-26", "May-26", "Jun-26"]
dias_mes = [31, 28, 31, 30, 31, 30]
plan = [
    ["Mineral (t)"] + [round(d * 29000, -2) for d in dias_mes],
    ["Desmonte (t)"] + [round(d * 60000, -2) for d in dias_mes],
    ["Ley Cu (%)"] + [0.56, 0.56, 0.55, 0.55, 0.54, 0.54],
    ["Cu fino (t)"] + [round(d * 26200 * 0.56 / 100 * 0.865, 0) for d in dias_mes],
]
w("plan_mensual.csv", ["Concepto"] + meses, plan)

# ---------------------------------------------------------------- seguridad
TIPOS = [("Casi accidente", 0.62), ("Incidente", 0.25), ("Accidente leve", 0.09), ("Accidente incapacitante", 0.04)]
AREAS = ["Mina", "Planta", "Mantenimiento", "Servicios"]
inc = []
iid = 1
for d in range(DIAS):
    n = sum(1 for _ in range(4) if random.random() < 0.09)
    for _ in range(n):
        r = random.random()
        acc = 0
        for tp, p in TIPOS:
            acc += p
            if r <= acc:
                break
        dias = random.randint(3, 45) if tp == "Accidente incapacitante" else 0
        inc.append([iid, (INICIO + dt.timedelta(days=d)).isoformat(), tp, random.choice(AREAS), dias])
        iid += 1
w("fact_incidentes.csv", ["incidente_id", "fecha", "tipo", "area", "dias_perdidos"], inc)
hh = [[f"2026-{m:02d}-01", round(860 * dias_mes[m - 1] * 12 * random.uniform(0.96, 1.04))] for m in range(1, 7)]
w("horas_hombre_mensual.csv", ["mes", "horas_hombre"], hh)

print(f"ciclos={len(sucio)} tiempos={len(tiempos)} fallas={len(fallas)} telemetria={len(tele)} incidentes={len(inc)}")
