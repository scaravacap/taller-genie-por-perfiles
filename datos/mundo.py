"""Mundo sintético del taller: una aseguradora ficticia de Colombia.

Todas las tablas salen de un solo generador determinista. No usa el generador
aleatorio de NumPy: cada número sale de una función hash entera (splitmix64) que
da el mismo resultado en cualquier máquina y en cualquier versión de NumPy. Por
eso las cifras de referencia de la guía valen para todos los participantes.

Nada es real: ni las personas, ni los documentos, ni las pólizas, ni los montos.
"""
import numpy as np
import pandas as pd

SEMILLA = 2026
HOY = pd.Timestamp("2026-11-30")
INICIO = pd.Timestamp("2024-01-01")
CORTE_ETIQUETA = pd.Timestamp("2025-11-30")  # emitidas hasta aquí ya cumplieron 12 meses

N_CLIENTES = 9000
N_POLIZAS = 14000
N_ASESORES = 420
N_CAMPANAS = 150

_MASK = (1 << 64) - 1


# ---------------------------------------------------------------------------
# Números pseudoaleatorios deterministas
# ---------------------------------------------------------------------------
def _mezclar(x):
    with np.errstate(over="ignore"):
        x = x + np.uint64(0x9E3779B97F4A7C15)
        x = (x ^ (x >> np.uint64(30))) * np.uint64(0xBF58476D1CE4E5B9)
        x = (x ^ (x >> np.uint64(27))) * np.uint64(0x94D049BB133111EB)
        return x ^ (x >> np.uint64(31))


def u(ids, sal):
    """Uniforme en [0, 1) por elemento, determinista a partir de (id, sal)."""
    if isinstance(ids, (int, np.integer)):
        ids = np.arange(int(ids), dtype=np.uint64)
    ids = np.asarray(ids).astype(np.uint64)
    k = np.uint64((sal * 0x9E3779B97F4A7C15 + SEMILLA * 0xD1B54A32D192ED03) & _MASK)
    with np.errstate(over="ignore"):
        x = _mezclar(ids * np.uint64(0x2545F4914F6CDD1D) + k)
    return (x >> np.uint64(11)).astype(np.float64) * (1.0 / (1 << 53))


def z(ids, sal):
    """Normal estándar (Box-Muller) determinista."""
    u1 = np.clip(u(ids, sal), 1e-12, 1.0)
    u2 = u(ids, sal + 7919)
    return np.sqrt(-2.0 * np.log(u1)) * np.cos(2.0 * np.pi * u2)


def elegir(ids, sal, opciones, pesos=None):
    opciones = np.array(opciones, dtype=object)
    if pesos is None:
        pesos = np.ones(len(opciones))
    acum = np.cumsum(np.asarray(pesos, dtype=float))
    acum = acum / acum[-1]
    idx = np.minimum(np.searchsorted(acum, u(ids, sal), side="right"), len(opciones) - 1)
    return opciones[idx]


def poisson(ids, sal, lam):
    """Poisson por inversión de la CDF; lam puede ser un arreglo."""
    lam = np.asarray(lam, dtype=float) * np.ones(len(ids) if hasattr(ids, "__len__") else int(ids))
    r = u(ids, sal)
    k = np.zeros(len(lam), dtype=int)
    p = np.exp(-lam)
    acum = p.copy()
    for i in range(1, 9):
        k = np.where(r > acum, i, k)
        p = p * lam / i
        acum = acum + p
    return k


def _sigmoide(x):
    return 1.0 / (1.0 + np.exp(-x))


def _fecha(dias):
    return INICIO + pd.to_timedelta(np.asarray(dias, dtype=float).astype(int), unit="D")


# ---------------------------------------------------------------------------
# Catálogos fijos
# ---------------------------------------------------------------------------
REGIONES = {
    "Antioquia": ["Medellín", "Envigado", "Rionegro", "Bello"],
    "Bogotá y Cundinamarca": ["Bogotá", "Chía", "Soacha", "Zipaquirá"],
    "Valle del Cauca": ["Cali", "Palmira", "Tuluá", "Yumbo"],
    "Caribe": ["Barranquilla", "Cartagena", "Santa Marta", "Montería"],
    "Santander": ["Bucaramanga", "Floridablanca", "Barrancabermeja", "San Gil"],
    "Eje Cafetero": ["Pereira", "Manizales", "Armenia", "Dosquebradas"],
}
PESO_REGION = {"Antioquia": 0.26, "Bogotá y Cundinamarca": 0.26, "Valle del Cauca": 0.16,
               "Caribe": 0.14, "Santander": 0.09, "Eje Cafetero": 0.09}
FACTOR_RESOLUCION_REGION = {"Antioquia": 0.90, "Bogotá y Cundinamarca": 1.10, "Valle del Cauca": 1.00,
                            "Caribe": 1.25, "Santander": 0.95, "Eje Cafetero": 0.95}

PRODUCTOS = [
    ("Vida Individual Esencial", "Vida", "Básico", 480_000),
    ("Vida Individual Plus", "Vida", "Plus", 900_000),
    ("Vida Individual Premium", "Vida", "Premium", 1_700_000),
    ("Vida Grupo", "Vida", "Plus", 650_000),
    ("Renta Educativa", "Vida", "Plus", 1_100_000),
    ("Enfermedades Graves", "Vida", "Premium", 1_300_000),
    ("Salud Familiar", "Salud", "Plus", 3_600_000),
    ("Salud Complementaria", "Salud", "Básico", 1_800_000),
    ("Medicina Prepagada Premium", "Salud", "Premium", 6_200_000),
    ("Plan Dental", "Salud", "Básico", 420_000),
    ("Hospitalización y Cirugía", "Salud", "Plus", 2_400_000),
    ("Salud Internacional", "Salud", "Premium", 7_800_000),
    ("Auto Todo Riesgo", "Autos", "Premium", 2_900_000),
    ("Auto Pérdida Total", "Autos", "Plus", 1_600_000),
    ("Auto Responsabilidad Civil", "Autos", "Básico", 950_000),
    ("Moto Todo Riesgo", "Autos", "Plus", 1_100_000),
    ("Auto Eléctrico", "Autos", "Premium", 3_400_000),
    ("Hogar Integral", "Hogar", "Plus", 780_000),
    ("Hogar Básico", "Hogar", "Básico", 390_000),
    ("Arrendamiento", "Hogar", "Básico", 520_000),
    ("Hogar Premium", "Hogar", "Premium", 1_450_000),
    ("Copropiedades", "Hogar", "Plus", 1_900_000),
]
RAMOS = ["Autos", "Salud", "Vida", "Hogar"]
PESO_RAMO = [0.30, 0.30, 0.22, 0.18]
FREC_SINIESTROS = {"Autos": 1.50, "Salud": 2.40, "Vida": 0.45, "Hogar": 1.10}

CANALES_VENTA = ["Asesor", "Digital", "Bancaseguros", "Línea telefónica", "Aliado"]
PESO_CANAL = [0.38, 0.22, 0.20, 0.12, 0.08]
FORMAS_PAGO = ["Mensual", "Anual", "Semestral", "Trimestral"]
PESO_FORMA_PAGO = [0.55, 0.25, 0.12, 0.08]

# tipo -> (peso, monto base COP, días medianos de resolución)
TIPOS_SINIESTRO = {
    "Autos": {"Choque": (0.38, 4_500_000, 18), "Robo total": (0.07, 28_000_000, 45),
              "Robo de autopartes": (0.12, 1_800_000, 12), "Daño a terceros": (0.15, 6_000_000, 30),
              "Vidrios y parabrisas": (0.18, 600_000, 5), "Pérdida total": (0.10, 22_000_000, 50)},
    "Hogar": {"Daño eléctrico": (0.25, 900_000, 10), "Robo": (0.20, 2_200_000, 14),
              "Daño por agua": (0.28, 3_400_000, 21), "Incendio": (0.07, 14_000_000, 40),
              "Rotura de vidrios": (0.20, 400_000, 6)},
    "Salud": {"Hospitalización": (0.22, 7_000_000, 8), "Urgencias": (0.30, 900_000, 3),
              "Cirugía": (0.12, 12_000_000, 10), "Medicamentos": (0.18, 350_000, 2),
              "Exámenes diagnósticos": (0.18, 600_000, 3)},
    "Vida": {"Incapacidad temporal": (0.40, 3_000_000, 20), "Enfermedad grave": (0.25, 18_000_000, 35),
             "Invalidez": (0.12, 40_000_000, 70), "Fallecimiento": (0.08, 80_000_000, 60),
             "Reembolso de gastos médicos": (0.15, 1_500_000, 12)},
}

FRASES = {
    "Choque": ["Colisión con otro vehículo en una intersección, daños en la parte delantera.",
               "El asegurado reporta un choque leve al frenar en un trancón, con daño en el panel trasero.",
               "Impacto contra un poste en una vía urbana, el vehículo queda en el taller."],
    "Robo total": ["Hurto del vehículo estacionado en la vía pública, se presentó denuncia.",
                   "El vehículo desaparece del parqueadero del edificio durante la noche.",
                   "Robo del vehículo con intimidación en un semáforo."],
    "Robo de autopartes": ["Hurto de espejos y rines del vehículo estacionado.",
                           "Rotura del vidrio lateral y robo de la radio y las herramientas.",
                           "Faltan las llantas y el estéreo al volver al parqueadero."],
    "Daño a terceros": ["El asegurado golpea un vehículo estacionado y el tercero reclama la reparación.",
                        "Colisión con una moto, el tercero reporta lesiones leves y daños.",
                        "Daño a una reja y a un vehículo de un tercero al maniobrar."],
    "Vidrios y parabrisas": ["Una piedra levantada en la vía quiebra el parabrisas.",
                             "Grieta en el parabrisas que se extiende con el calor.",
                             "Rotura del vidrio trasero por un objeto en la vía."],
    "Pérdida total": ["Choque de alta severidad, el taller estima que la reparación supera el valor asegurado.",
                      "Volcamiento en carretera, el vehículo queda sin posibilidad de reparación.",
                      "Incendio del vehículo después de un cortocircuito, pérdida total."],
    "Daño eléctrico": ["Una sobrecarga quema la nevera y el televisor después de un apagón.",
                       "Cortocircuito en la sala, se dañan el router y el computador.",
                       "Un pico de voltaje afecta la lavadora y el aire acondicionado."],
    "Robo": ["Ingreso forzado a la vivienda durante la tarde, faltan joyas y un portátil.",
             "Hurto de electrodomésticos mientras la familia estaba de viaje.",
             "Robo de un computador y una bicicleta del depósito del conjunto."],
    "Daño por agua": ["Una tubería rota inunda la cocina y el piso de madera.",
                      "Filtración desde el apartamento de arriba daña el techo y los muebles.",
                      "Inundación del primer piso por lluvias intensas."],
    "Incendio": ["Incendio en la cocina por una estufa, daños en muebles y paredes.",
                 "Fuego en un cuarto de la vivienda por un cortocircuito.",
                 "Incendio parcial del apartamento, los bomberos atienden el evento."],
    "Rotura de vidrios": ["Una ventana de la sala se rompe por un balonazo.",
                          "Rotura del vidrio de la puerta principal.",
                          "El vidrio de la ventana del balcón se quiebra por el viento."],
    "Hospitalización": ["Hospitalización de tres días por una infección respiratoria.",
                        "Ingreso a clínica por cuadro de apendicitis y observación posterior.",
                        "Hospitalización por deshidratación severa en un menor de edad."],
    "Urgencias": ["Atención de urgencias por dolor abdominal agudo.",
                  "Consulta de urgencias por una fractura en la muñeca.",
                  "Urgencias por fiebre alta y malestar general."],
    "Cirugía": ["Cirugía programada de rodilla con dos días de hospitalización.",
                "Intervención por hernia inguinal, sin complicaciones.",
                "Cirugía de vesícula por laparoscopia."],
    "Medicamentos": ["Reclamación de medicamentos formulados después de una consulta.",
                     "Medicamentos para tratamiento crónico del último trimestre.",
                     "Reembolso de antibióticos y analgésicos formulados."],
    "Exámenes diagnósticos": ["Resonancia magnética de columna ordenada por el especialista.",
                              "Paquete de exámenes de laboratorio y ecografía.",
                              "Tomografía de tórax por control posterior a una neumonía."],
    "Incapacidad temporal": ["Incapacidad de 45 días por una lesión en el hombro.",
                             "Incapacidad médica por cirugía de columna.",
                             "Reposo prolongado tras un accidente doméstico."],
    "Enfermedad grave": ["Diagnóstico de una enfermedad cubierta por el amparo de enfermedades graves.",
                         "Reclamación por diagnóstico oncológico con informe del especialista.",
                         "Evento cardiovascular con hospitalización en cuidados intensivos."],
    "Invalidez": ["Dictamen de pérdida de capacidad laboral superior al 50%.",
                  "Reclamación por invalidez después de un accidente de tránsito.",
                  "Solicitud de indemnización por invalidez permanente."],
    "Fallecimiento": ["Reclamación de los beneficiarios por el fallecimiento del asegurado.",
                      "Solicitud de indemnización por muerte natural, se adjuntan los documentos.",
                      "Reclamación por fallecimiento, el proceso incluye revisión de preexistencias."],
    "Reembolso de gastos médicos": ["Reembolso de consultas y exámenes pagados por el asegurado.",
                                    "Gastos médicos del último mes con facturas adjuntas.",
                                    "Reembolso por terapia física posterior a una incapacidad."],
}
LUGARES = ["la autopista", "una vía urbana", "el parqueadero del conjunto", "la vivienda del asegurado",
           "el centro comercial", "una clínica de la ciudad", "la oficina del asegurado", "una vía rural"]
CIERRES = ["", "", " El asegurado adjunta fotos y documentos.", " Se reporta por la línea de atención.",
           " El ajustador visita el lugar al día siguiente.", " Hay un testigo del evento."]

CURSOS = [
    ("Certificación en seguros de vida", "Producto", "Virtual", 24),
    ("Producto Autos", "Producto", "Virtual", 8),
    ("Producto Salud", "Producto", "Híbrido", 12),
    ("Producto Hogar", "Producto", "Virtual", 6),
    ("Ventas consultivas", "Ventas", "Presencial", 16),
    ("Manejo de objeciones", "Ventas", "Presencial", 8),
    ("Cotización digital", "Habilidades digitales", "Virtual", 4),
    ("Servicio al cliente", "Servicio", "Híbrido", 8),
    ("Prevención de fraude", "Cumplimiento", "Virtual", 6),
    ("Protección de datos personales", "Cumplimiento", "Virtual", 4),
    ("Prevención de lavado de activos", "Cumplimiento", "Virtual", 6),
    ("IA en la asesoría comercial", "Inteligencia artificial", "Virtual", 10),
    ("Análisis de datos para asesores", "Habilidades digitales", "Híbrido", 12),
    ("Liderazgo de equipos comerciales", "Liderazgo", "Presencial", 16),
]
CAMPANA_PREFIJOS = ["Renueva tu", "Protege tu", "Cotiza tu", "Todo en uno:", "Tu familia segura con", "Más cobertura en",
                    "Bienvenida a", "Cuida tu", "Descubre", "Tu tranquilidad con"]
HORAS = {"Autos": "Auto", "Salud": "Salud", "Vida": "Vida", "Hogar": "Hogar"}
CANALES_MK = ["Correo electrónico", "WhatsApp", "Redes sociales", "SMS", "Línea telefónica", "Alianza"]
# canal -> (costo por lead COP, tasa lead->cotización, factor de ticket)
MK_CANAL = {"Correo electrónico": (9_000, 0.16, 1.00), "WhatsApp": (14_000, 0.31, 1.00),
            "Redes sociales": (21_000, 0.12, 0.85), "SMS": (6_000, 0.09, 0.80),
            "Línea telefónica": (38_000, 0.42, 1.10), "Alianza": (48_000, 0.38, 1.25)}
MK_RAMO = {"Autos": (0.27, 2_700_000), "Salud": (0.22, 3_300_000), "Vida": (0.30, 1_000_000), "Hogar": (0.35, 700_000)}


# ---------------------------------------------------------------------------
# Dimensiones
# ---------------------------------------------------------------------------
def sucursales():
    filas = []
    n = 0
    for region, ciudades in REGIONES.items():
        for ciudad in ciudades:
            for zona in ("Centro", "Norte"):
                n += 1
                filas.append((f"S{n:02d}", f"{ciudad} {zona}", ciudad, region,
                              "Propia" if n % 3 != 0 else "Aliada",
                              (INICIO - pd.Timedelta(days=int(900 + 4200 * u(np.array([n]), 5)[0]))).normalize()))
    return pd.DataFrame(filas, columns=["sucursal_id", "nombre_sucursal", "ciudad", "region", "tipo_sucursal", "fecha_apertura"])


def productos():
    filas = [(f"PR{i + 1:02d}", nombre, ramo, nivel, prima) for i, (nombre, ramo, nivel, prima) in enumerate(PRODUCTOS)]
    return pd.DataFrame(filas, columns=["producto_id", "nombre_producto", "ramo", "nivel", "prima_anual_base_cop"])


def clientes(suc):
    ids = np.arange(N_CLIENTES)
    region = elegir(ids, 11, list(PESO_REGION.keys()), list(PESO_REGION.values()))
    ciudad = np.empty(N_CLIENTES, dtype=object)
    for r, ciudades in REGIONES.items():
        m = region == r
        ciudad[m] = elegir(ids[m], 12, ciudades, [0.5, 0.25, 0.15, 0.10])
    edad = (18 + np.floor(np.power(u(ids, 13), 0.85) * 52)).astype(int)
    canal = elegir(ids, 14, CANALES_VENTA, PESO_CANAL)
    reg = INICIO - pd.to_timedelta((30 + np.floor(u(ids, 15) * 2500)).astype(int), unit="D")
    return pd.DataFrame({"cliente_id": [f"C{i + 1:05d}" for i in ids], "edad": edad, "region": region,
                         "ciudad": ciudad, "canal_adquisicion": canal, "fecha_registro": reg.normalize()})


def asesores_y_capacitaciones(suc):
    ids = np.arange(N_ASESORES)
    propias = suc[suc.tipo_sucursal == "Propia"].sucursal_id.values
    sucursal = elegir(ids, 21, propias)
    cargo = elegir(ids, 22, ["Asesor junior", "Asesor", "Asesor senior", "Coordinador"], [0.30, 0.45, 0.20, 0.05])
    ingreso = pd.Timestamp("2026-06-30") - pd.to_timedelta((60 + np.floor(np.power(u(ids, 23), 1.1) * 4300)).astype(int), unit="D")
    activo = u(ids, 24) < 0.94
    ases = pd.DataFrame({"asesor_id": [f"A{i + 1:04d}" for i in ids], "sucursal_id": sucursal, "cargo": cargo,
                         "fecha_ingreso": ingreso.normalize(), "activo": activo})

    n_cap = 6 + np.floor(u(ids, 31) * 10).astype(int)
    fila_asesor = np.repeat(ids, n_cap)
    n = len(fila_asesor)
    cid = np.arange(n)
    n_cursos = len(CURSOS)
    idx_curso = np.floor(np.power(u(cid, 32), 1.25) * n_cursos).astype(int)
    curso = np.array([CURSOS[i][0] for i in idx_curso], dtype=object)
    categoria = np.array([CURSOS[i][1] for i in idx_curso], dtype=object)
    modalidad = np.array([CURSOS[i][2] for i in idx_curso], dtype=object)
    horas = np.array([CURSOS[i][3] for i in idx_curso])
    # la IA y los datos nacen en 2026
    es_ia = categoria == "Inteligencia artificial"
    inicio = pd.Timestamp("2024-02-01") + pd.to_timedelta(np.floor(u(cid, 33) * 1030).astype(int), unit="D")
    inicio_ia = pd.Timestamp("2026-02-01") + pd.to_timedelta(np.floor(u(cid, 34) * 270).astype(int), unit="D")
    inicio = pd.DatetimeIndex(np.where(es_ia, inicio_ia, inicio))
    r = u(cid, 35)
    antig = (inicio < pd.Timestamp("2026-09-01"))
    estado = np.where(antig, np.where(r < 0.82, "Finalizado", np.where(r < 0.93, "En curso", "Sin iniciar")),
                      np.where(r < 0.25, "Finalizado", np.where(r < 0.60, "En curso", "Sin iniciar")))
    p_apr = np.where(modalidad == "Presencial", 0.92, np.where(modalidad == "Híbrido", 0.86, 0.79)) \
        - np.where(categoria == "Cumplimiento", 0.06, 0.0)
    aprobado = u(cid, 36) < p_apr
    variante = u(cid, 37) < 0.35
    resultado = np.where(estado != "Finalizado", None,
                         np.where(aprobado, "Aprobado", np.where(variante, "No Aprobado", "No aprobado")))
    nota = np.round(np.clip(np.where(aprobado, 3.6 + 0.9 * np.abs(z(cid, 38)) * 0.7, 2.2 + 0.5 * z(cid, 39)), 0.0, 5.0), 1)
    nota = np.where(estado == "Finalizado", nota, np.nan)
    fin = inicio + pd.to_timedelta((3 + np.floor(u(cid, 40) * 40)).astype(int), unit="D")
    fin = np.where((estado == "Finalizado") & (fin <= HOY), fin, pd.NaT)
    caps = pd.DataFrame({"capacitacion_id": [f"CAP{i + 1:05d}" for i in cid],
                         "asesor_id": [f"A{i + 1:04d}" for i in fila_asesor], "curso": curso,
                         "categoria_curso": categoria, "modalidad": modalidad, "horas": horas,
                         "fecha_inicio": inicio.normalize(), "fecha_fin": pd.to_datetime(fin),
                         "estado": estado, "resultado": resultado, "calificacion": nota})
    # sin fecha de fin no hay finalización: se mantiene En curso
    sin_fin = (caps.estado == "Finalizado") & caps.fecha_fin.isna()
    caps.loc[sin_fin, ["estado", "resultado", "calificacion"]] = ["En curso", None, np.nan]
    # certificación consultiva: aprobó "Ventas consultivas"
    cert = caps[(caps.curso == "Ventas consultivas") & (caps.resultado == "Aprobado")].asesor_id.unique()
    ases["certificado_ventas_consultivas"] = ases.asesor_id.isin(cert)
    return ases, caps


# ---------------------------------------------------------------------------
# Pólizas y siniestros
# ---------------------------------------------------------------------------
def _asignar_asesor(ids_poliza, sucursal, canal, ases, suc):
    asesor = np.full(len(ids_poliza), None, dtype=object)
    peso_cargo = {"Asesor junior": 0.7, "Asesor": 1.0, "Asesor senior": 1.3, "Coordinador": 0.5}
    activos = ases[ases.activo].merge(suc[["sucursal_id", "region"]], on="sucursal_id").sort_values("asesor_id").reset_index(drop=True)
    region_de = suc.set_index("sucursal_id").region.to_dict()
    for s in np.unique(sucursal):
        a = activos[activos.sucursal_id == s]
        if len(a) == 0:  # sucursal aliada: asesores de la misma región
            a = activos[activos.region == region_de[s]]
        m = (sucursal == s) & (canal == "Asesor")
        if m.sum() == 0 or len(a) == 0:
            continue
        w = a.cargo.map(peso_cargo).values * np.where(a.certificado_ventas_consultivas.values, 1.9, 1.0)
        asesor[m] = elegir(ids_poliza[m], 61, a.asesor_id.values, w)
    return asesor


def polizas_y_siniestros(suc, prod, cli, ases):
    ids = np.arange(N_POLIZAS)
    dias_total = int((HOY - INICIO).days)
    emision = _fecha(np.floor(np.power(u(ids, 41), 0.80) * dias_total))
    ramo = elegir(ids, 42, RAMOS, PESO_RAMO)
    prod_id = np.empty(N_POLIZAS, dtype=object)
    for r in RAMOS:
        m = ramo == r
        sub = prod[prod.ramo == r]
        pesos = sub.nivel.map({"Básico": 1.6, "Plus": 1.2, "Premium": 0.7}).values
        prod_id[m] = elegir(ids[m], 43, sub.producto_id.values, pesos)
    cli_idx = np.minimum(np.floor(np.power(u(ids, 44), 1.1) * N_CLIENTES).astype(int), N_CLIENTES - 1)
    c = cli.iloc[cli_idx].reset_index(drop=True)
    cliente_id = c.cliente_id.values
    region = c.region.values
    edad = c.edad.values
    sucursal = np.empty(N_POLIZAS, dtype=object)
    for r, _ in REGIONES.items():
        m = region == r
        ss = suc[suc.region == r]
        sucursal[m] = elegir(ids[m], 45, ss.sucursal_id.values)
    canal = np.where(u(ids, 46) < 0.65, c.canal_adquisicion.values, elegir(ids, 47, CANALES_VENTA, PESO_CANAL))
    asesor = _asignar_asesor(ids, sucursal, canal, ases, suc)
    forma = elegir(ids, 48, FORMAS_PAGO, PESO_FORMA_PAGO)
    desc_base = np.where(canal == "Digital", 0.45, np.where(canal == "Asesor", 0.12, 0.25))
    descuento = np.where(u(ids, 49) < desc_base,
                         elegir(ids, 50, [5, 10, 15, 20], [0.35, 0.30, 0.20, 0.15]).astype(int), 0)
    base = prod.set_index("producto_id").loc[prod_id, "prima_anual_base_cop"].values.astype(float)
    factor_edad = 1.0 + np.clip((edad - 40) / 100.0, -0.15, 0.30)
    prima_lista = base * factor_edad * np.exp(0.18 * z(ids, 51))
    prima = (np.round(prima_lista * (1 - descuento / 100.0) / 1000.0) * 1000).astype(np.int64)
    prima_rel = prima_lista / base

    exposicion = np.clip((HOY - emision).days / 365.0, 0.0, 1.0)
    lam = np.array([FREC_SINIESTROS[r] for r in ramo]) * exposicion
    n_sin = poisson(ids, 52, lam)
    tuvo_rechazo = (n_sin >= 1) & (u(ids, 53) < 0.12)

    logit = (-3.30 + 1.25 * (forma == "Mensual") + 1.05 * (canal == "Digital") + 0.55 * (canal == "Línea telefónica")
             - 0.80 * (canal == "Asesor") - 0.25 * (canal == "Bancaseguros") + 0.75 * (descuento >= 15)
             + 0.80 * (prima_rel > 1.15) + 1.80 * tuvo_rechazo + 0.65 * (edad < 30) - 0.55 * (edad >= 55)
             + 0.35 * (region == "Caribe") + 0.45 * (ramo == "Autos") - 0.90 * (ramo == "Vida")
             + 0.40 * (n_sin == 0))
    p_cancela = _sigmoide(logit)
    cancela = u(ids, 54) < p_cancela
    dias_cancel = 30 + np.floor(u(ids, 55) * 335).astype(int)
    f_cancel = emision + pd.to_timedelta(dias_cancel, unit="D")
    cancelada = cancela & (f_cancel <= HOY)
    etiqueta = np.where(emision <= CORTE_ETIQUETA, cancela.astype(float), np.nan)

    pol = pd.DataFrame({
        "poliza_id": [f"P{i + 1:06d}" for i in ids], "cliente_id": cliente_id, "producto_id": prod_id,
        "ramo": ramo, "sucursal_id": sucursal, "canal_venta": canal, "asesor_id": asesor,
        "fecha_emision": emision.normalize(), "forma_pago": forma, "descuento_pct": descuento,
        "prima_anual_cop": prima, "estado": np.where(cancelada, "Cancelada", "Vigente"),
        "fecha_cancelacion": pd.to_datetime(np.where(cancelada, f_cancel, pd.NaT)),
        "region": region, "edad": edad, "n_siniestros_previstos": n_sin, "_tuvo_rechazo": tuvo_rechazo,
        "cancelada_12m": etiqueta, "_prima_rel": prima_rel})

    # ---- siniestros ----
    rep = np.repeat(ids, n_sin)
    k_en_poliza = np.concatenate([np.arange(k) for k in n_sin]) if n_sin.sum() else np.array([], dtype=int)
    sid = np.arange(len(rep))
    p = pol.iloc[rep].reset_index(drop=True)
    fin_ventana = np.where(p.estado == "Cancelada", p.fecha_cancelacion.values, (p.fecha_emision + pd.Timedelta(days=365)).clip(upper=HOY).values)
    fin_ventana = pd.to_datetime(fin_ventana)
    ventana = (fin_ventana - p.fecha_emision).dt.days.values - 7
    ok = ventana >= 1
    ocurrencia = p.fecha_emision + pd.to_timedelta(7 + np.floor(u(sid, 71) * np.maximum(ventana, 1)).astype(int), unit="D")
    s = pd.DataFrame({"_i": sid, "poliza_id": p.poliza_id, "ramo": p.ramo, "region": p.region, "canal_venta": p.canal_venta,
                      "fecha_ocurrencia": ocurrencia, "_k": k_en_poliza, "_rechazo": p._tuvo_rechazo,
                      "fecha_emision": p.fecha_emision})
    s = s[ok].reset_index(drop=True)
    sid = s._i.values
    tipo = np.empty(len(s), dtype=object)
    peso_t = np.empty(len(s)); base_m = np.empty(len(s)); dias_med = np.empty(len(s))
    for r in RAMOS:
        m = (s.ramo == r).values
        nombres = list(TIPOS_SINIESTRO[r].keys())
        tipo[m] = elegir(sid[m], 72, nombres, [TIPOS_SINIESTRO[r][t][0] for t in nombres])
    for r in RAMOS:
        for t, (_, bm, dm) in TIPOS_SINIESTRO[r].items():
            m = tipo == t
            base_m[m] = bm; dias_med[m] = dm
    reclamado = np.maximum(10_000, np.round(base_m * np.exp(0.6 * z(sid, 73)) / 1000.0) * 1000).astype(np.int64)
    desde_emision = (s.fecha_ocurrencia - s.fecha_emision).dt.days.values
    mediana_tipo = pd.Series(reclamado).groupby(tipo).transform("median").values
    p_sosp = 0.015 + 0.04 * (s.ramo == "Autos").values + 0.035 * (desde_emision < 45) + 0.04 * (reclamado > 2.0 * mediana_tipo)
    sospechoso = u(sid, 74) < p_sosp
    lag = np.minimum(np.floor(-np.log(1 - u(sid, 75)) * 2.0), 25).astype(int)
    lag = np.where(sospechoso & (u(sid, 76) < 0.55), lag + 12 + np.floor(u(sid, 77) * 25).astype(int), lag)
    reporte = s.fecha_ocurrencia + pd.to_timedelta(lag, unit="D")
    reporte = pd.DatetimeIndex(np.minimum(reporte.values, np.datetime64(HOY)))
    canal_rep = elegir(sid, 78, ["App", "Línea telefónica", "Sucursal", "Asesor"], [0.30, 0.28, 0.17, 0.25])
    edad_dias = (HOY - reporte).days.values
    r = u(sid, 79)
    viejo = edad_dias > 90
    estado = np.where(viejo, np.where(r < 0.72, "Pagado", np.where(r < 0.88, "Rechazado", np.where(r < 0.96, "Cerrado sin pago", "En revisión"))),
                      np.where(r < 0.40, "Pagado", np.where(r < 0.50, "Rechazado", np.where(r < 0.55, "Cerrado sin pago", "En revisión"))))
    estado = np.where(s._rechazo.values & (s._k.values == 0), "Rechazado", estado)
    estado = np.where(sospechoso & (estado == "Pagado") & (u(sid, 80) < 0.35), "Rechazado", estado)
    f_reg = np.array([FACTOR_RESOLUCION_REGION[x] for x in s.region])
    f_can = np.where(canal_rep == "App", 0.85, np.where(canal_rep == "Sucursal", 1.10, 1.0))
    dias_res = np.maximum(1, np.round(dias_med * f_reg * f_can * np.exp(0.35 * z(sid, 81)))).astype(int)
    cierre = reporte + pd.to_timedelta(dias_res, unit="D")
    abierto = (estado == "En revisión") | (cierre > HOY)
    estado = np.where(abierto, "En revisión", estado)
    pagado = np.where(estado == "Pagado", np.round(reclamado * (0.75 + 0.20 * u(sid, 82)) / 1000.0) * 1000, np.where(estado == "En revisión", np.nan, 0.0))
    sin = pd.DataFrame({
        "siniestro_id": [f"SIN{i + 1:06d}" for i in range(len(s))], "poliza_id": s.poliza_id.values,
        "fecha_ocurrencia": s.fecha_ocurrencia.dt.normalize().values, "fecha_reporte": pd.to_datetime(reporte).normalize(),
        "fecha_cierre": pd.to_datetime(np.where(abierto, pd.NaT, cierre)), "ramo": s.ramo.values, "tipo_siniestro": tipo,
        "canal_reporte": canal_rep, "monto_reclamado_cop": reclamado, "monto_pagado_cop": pagado,
        "estado": estado, "dias_resolucion": np.where(abierto, np.nan, dias_res),
        "fraude_confirmado": np.where(abierto, np.nan, sospechoso.astype(float)),
        "descripcion": [_descripcion(tp, i) for tp, i in zip(tipo, sid)],
        "region": s.region.values})
    n_real = sin.groupby("poliza_id").size()
    pol["n_siniestros"] = pol.poliza_id.map(n_real).fillna(0).astype(int)
    pol = pol.drop(columns=["n_siniestros_previstos"])
    return pol, sin


def _descripcion(tipo, i):
    frases = FRASES[tipo]
    a = frases[int(u(np.array([i]), 90)[0] * len(frases))]
    cierre = CIERRES[int(u(np.array([i]), 91)[0] * len(CIERRES))]
    lugar = LUGARES[int(u(np.array([i]), 92)[0] * len(LUGARES))]
    extra = f" Ocurrió en {lugar}." if u(np.array([i]), 93)[0] < 0.35 else ""
    return (a + extra + cierre).strip()


# ---------------------------------------------------------------------------
# Series y campañas
# ---------------------------------------------------------------------------
def _festivos():
    f = set()
    for y in (2024, 2025, 2026):
        for md in ("01-01", "05-01", "07-20", "08-07", "12-08", "12-25"):
            f.add(pd.Timestamp(f"{y}-{md}"))
    for d in ("2024-03-28", "2024-03-29", "2025-04-17", "2025-04-18", "2026-04-02", "2026-04-03"):
        f.add(pd.Timestamp(d))
    return f


def recaudo_diario():
    dias = pd.date_range(INICIO, HOY, freq="D")
    fest = _festivos()
    regiones = list(REGIONES.keys())
    base_region = {"Antioquia": 1.00, "Bogotá y Cundinamarca": 1.15, "Valle del Cauca": 0.75, "Caribe": 0.60, "Santander": 0.40, "Eje Cafetero": 0.38}
    base_ramo = {"Autos": 1.00, "Salud": 1.35, "Vida": 0.70, "Hogar": 0.45}
    filas = []
    k = 0
    t = np.arange(len(dias))
    dow = dias.dayofweek.values
    dom = dias.day.values
    mes = dias.month.values
    f_dow = np.array([1.12, 1.08, 1.05, 1.03, 1.12, 0.62, 0.45])[dow]
    f_dom = np.where(dom <= 5, 1.22, np.where((dom == 15) | (dom == 16), 1.12, np.where(dom >= 28, 1.06, 1.0)))
    f_mes = np.array([1.00, 0.96, 1.03, 0.98, 1.02, 1.04, 1.01, 0.99, 1.00, 1.03, 1.06, 1.18])[mes - 1]
    f_fest = np.where(np.array([d in fest for d in dias]), 0.40, 1.0)
    for rg in regiones:
        for ra in RAMOS:
            k += 1
            tend = 1.0 + (0.45 if ra == "Salud" else 0.28) * t / len(dias)
            ruido = np.exp(0.10 * z(t + k * 10_000, 101))
            valor = 9_000_000 * base_region[rg] * base_ramo[ra] * tend * f_dow * f_dom * f_mes * f_fest * ruido
            ticket = {"Autos": 238_000, "Salud": 300_000, "Vida": 75_000, "Hogar": 62_000}[ra]
            filas.append(pd.DataFrame({"fecha": dias, "region": rg, "ramo": ra,
                                       "polizas_pagadas": np.maximum(1, np.round(valor / ticket)).astype(int),
                                       "recaudo_cop": (np.round(valor / 1000.0) * 1000).astype(np.int64)}))
    return pd.concat(filas, ignore_index=True)


def campanas():
    ids = np.arange(N_CAMPANAS)
    ramo = elegir(ids, 111, RAMOS, [0.30, 0.25, 0.25, 0.20])
    canal = elegir(ids, 112, CANALES_MK, [0.24, 0.24, 0.20, 0.10, 0.12, 0.10])
    objetivo = elegir(ids, 113, ["Adquisición", "Retención", "Venta cruzada"], [0.50, 0.30, 0.20])
    inicio = _fecha(np.floor(u(ids, 114) * (int((HOY - INICIO).days) - 45)))
    duracion = (14 + np.floor(u(ids, 115) * 46)).astype(int)
    inv = np.round(np.exp(np.log(38_000_000) + 0.7 * z(ids, 116)) / 100_000.0) * 100_000
    cpl = np.array([MK_CANAL[c][0] for c in canal]) * np.exp(0.25 * z(ids, 117))
    leads = np.maximum(20, np.round(inv / cpl)).astype(int)
    t_cot = np.clip(np.array([MK_CANAL[c][1] for c in canal]) * np.exp(0.20 * z(ids, 118)) * np.where(objetivo == "Retención", 1.3, 1.0), 0.02, 0.9)
    cot = np.round(leads * t_cot).astype(int)
    t_cie = np.clip(np.array([MK_RAMO[r][0] for r in ramo]) * np.exp(0.20 * z(ids, 119)), 0.02, 0.9)
    ventas = np.round(cot * t_cie).astype(int)
    ticket = np.array([MK_RAMO[r][1] * MK_CANAL[c][2] for r, c in zip(ramo, canal)]) * np.exp(0.15 * z(ids, 120))
    prima = (np.round(ventas * ticket / 1000.0) * 1000).astype(np.int64)
    nombre = [f"{CAMPANA_PREFIJOS[int(u(np.array([i]), 121)[0] * len(CAMPANA_PREFIJOS))]} {HORAS[r]} {d.year} T{(d.month - 1) // 3 + 1}"
              for i, (r, d) in enumerate(zip(ramo, inicio))]
    return pd.DataFrame({"campana_id": [f"CMP{i + 1:04d}" for i in ids], "nombre_campana": nombre, "ramo": ramo,
                         "canal": canal, "objetivo": objetivo, "fecha_inicio": inicio.normalize(),
                         "fecha_fin": (inicio + pd.to_timedelta(duracion, unit="D")).normalize(),
                         "inversion_cop": inv.astype(np.int64), "leads": leads, "cotizaciones": cot,
                         "polizas_vendidas": ventas, "prima_vendida_cop": prima})


# ---------------------------------------------------------------------------
# Bronce: el export sucio de siniestros para el track de ingeniería
# ---------------------------------------------------------------------------
MESES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]


def _fmt_fecha(d, formato):
    if pd.isna(d):
        return None
    if formato == 0:
        return d.strftime("%Y-%m-%d")
    if formato == 1:
        return d.strftime("%d/%m/%Y")
    return f"{d.day:02d}-{MESES[d.month - 1]}-{d.year}"


def _fmt_monto(v, formato):
    if v is None or (isinstance(v, float) and np.isnan(v)):
        return None
    v = float(v)
    if formato == 0:
        return str(int(v))
    ent = f"{int(v):,}".replace(",", ".")
    if formato == 1:
        return f"${ent},00"
    return f"$ {ent}"


def bronce_siniestros(sin, pol, prod, suc):
    """Una fila por evento de carga, tal como llega de varios sistemas de origen."""
    s = sin.merge(pol[["poliza_id", "producto_id", "sucursal_id"]], on="poliza_id") \
           .merge(prod[["producto_id", "nombre_producto"]], on="producto_id") \
           .merge(suc[["sucursal_id", "ciudad"]], on="sucursal_id").sort_values("siniestro_id").reset_index(drop=True)
    n = len(s)
    ids = np.arange(n)
    f_fecha = np.floor(u(ids, 201) * 3).astype(int)
    f_monto = np.floor(u(ids, 202) * 3).astype(int)
    fuente = elegir(ids, 203, ["sistema_legacy", "portal_aliados", "app_movil"], [0.45, 0.30, 0.25])

    def variante(valor, caso):
        if valor is None:
            return None
        if caso == 0:
            return valor
        if caso == 1:
            return valor.upper()
        if caso == 2:
            return valor.lower()
        return " " + valor + " "

    caso = np.floor(u(ids, 204) * 4).astype(int)
    ramo = [variante(v, c) for v, c in zip(s.ramo, caso)]
    ciudad = []
    for v, c in zip(s.ciudad, np.floor(u(ids, 205) * 4).astype(int)):
        sin_tilde = v.translate(str.maketrans("áéíóúÁÉÍÓÚ", "aeiouAEIOU"))
        ciudad.append(v if c == 0 else sin_tilde.upper() if c == 1 else sin_tilde.lower() if c == 2 else v.upper())
    estado = [variante(v, c) for v, c in zip(s.estado, np.floor(u(ids, 206) * 4).astype(int))]
    sos = np.where(s.fraude_confirmado.isna(), None,
                   np.where(s.fraude_confirmado == 1.0,
                            elegir(ids, 207, ["S", "1", "true"], [0.6, 0.2, 0.2]),
                            elegir(ids, 208, ["N", "0", "false"], [0.6, 0.2, 0.2])))
    recl = [_fmt_monto(v, c) for v, c in zip(s.monto_reclamado_cop, f_monto)]
    pag = [_fmt_monto(v, c) if not (isinstance(v, float) and np.isnan(v)) else None
           for v, c in zip(s.monto_pagado_cop, f_monto)]
    nulos = ["", "N/A", "NULL", "-"]
    pag = [nulos[int(u(np.array([i]), 209)[0] * 4)] if (p is None and u(np.array([i]), 210)[0] < 0.7) else p for i, p in enumerate(pag)]
    # montos faltantes en el reclamado
    falta = u(ids, 211) < 0.012
    recl = [None if f else r for r, f in zip(recl, falta)]
    poliza = [pid if c > 0 else pid.lower() for pid, c in zip(s.poliza_id, np.floor(u(ids, 212) * 12).astype(int))]
    poliza = [" " + p if c == 0 else p for p, c in zip(poliza, np.floor(u(ids, 213) * 40).astype(int))]
    fecha_carga = (s.fecha_reporte + pd.to_timedelta(1 + np.floor(u(ids, 214) * 4).astype(int), unit="D"))
    fecha_carga = pd.DatetimeIndex(np.minimum(fecha_carga.values, np.datetime64(HOY)))
    raw = pd.DataFrame({
        "id_siniestro": s.siniestro_id.values, "poliza_id": poliza, "ramo": ramo, "producto": s.nombre_producto.values,
        "ciudad": ciudad, "fecha_ocurrencia": [_fmt_fecha(d, f) for d, f in zip(s.fecha_ocurrencia, f_fecha)],
        "fecha_reporte": [_fmt_fecha(d, f) for d, f in zip(s.fecha_reporte, f_fecha)],
        "fecha_cierre": [_fmt_fecha(d, f) for d, f in zip(s.fecha_cierre, f_fecha)],
        "tipo_siniestro": s.tipo_siniestro.values, "canal_reporte": s.canal_reporte.values,
        "monto_reclamado": recl, "monto_pagado": pag, "estado": estado,
        "descripcion": [("  " + d if c == 0 else d) for d, c in zip(s.descripcion, np.floor(u(ids, 215) * 30).astype(int))],
        "marca_antifraude": sos, "sistema_origen": fuente,
        "fecha_carga": [d.strftime("%Y-%m-%d") for d in fecha_carga]})
    raw["fecha_cierre"] = raw["fecha_cierre"].where(raw["fecha_cierre"].notna(), None)

    # Defectos sembrados, cada uno con un conteo conocido
    defectos = {}
    # 1) Fechas imposibles: cierre antes de la ocurrencia
    inv = np.where(u(ids, 220) < 0.006)[0]
    inv = [i for i in inv if pd.notna(raw.at[i, "fecha_cierre"])]
    for i in inv:
        # retrocedemos el cierre 20 días respecto de la ocurrencia, en el mismo formato
        d = _parse_fecha(raw.at[i, "fecha_ocurrencia"]) - pd.Timedelta(days=20)
        raw.at[i, "fecha_cierre"] = _fmt_fecha(d, f_fecha[i])
    defectos["fecha_cierre_antes_de_ocurrencia"] = len(inv)
    # 2) Póliza sin identificar
    sinpol = np.where(u(ids, 221) < 0.004)[0]
    raw.loc[sinpol, "poliza_id"] = "SIN-POLIZA"
    defectos["poliza_sin_identificar"] = len(sinpol)
    # 3) Duplicados exactos y reenvíos con otra fecha de carga
    dup_exacto = np.where(u(ids, 222) < 0.025)[0]
    dup_reenvio = np.where((u(ids, 223) < 0.02))[0]
    d1 = raw.iloc[dup_exacto]
    d2 = raw.iloc[dup_reenvio].copy()
    d2["fecha_carga"] = [(pd.Timestamp(x) + pd.Timedelta(days=3)).strftime("%Y-%m-%d") if pd.Timestamp(x) + pd.Timedelta(days=3) <= HOY else x for x in d2["fecha_carga"]]
    d2["sistema_origen"] = "sistema_legacy"
    raw = pd.concat([raw, d1, d2], ignore_index=True)
    # orden de llegada estable
    orden = np.argsort(u(np.arange(len(raw)), 224))
    raw = raw.iloc[orden].reset_index(drop=True)
    defectos["duplicados_exactos"] = len(dup_exacto)
    defectos["reenvios_con_otra_fecha_de_carga"] = len(dup_reenvio)
    return raw, defectos


def _parse_fecha(txt):
    txt = txt.strip()
    if "/" in txt:
        return pd.to_datetime(txt, format="%d/%m/%Y")
    if txt[2] == "-" and txt[3:6].isalpha():
        d, m, y = txt.split("-")
        return pd.Timestamp(int(y), MESES.index(m) + 1, int(d))
    return pd.to_datetime(txt, format="%Y-%m-%d")


# ---------------------------------------------------------------------------
# Todo junto
# ---------------------------------------------------------------------------
def construir():
    suc = sucursales()
    prod = productos()
    cli = clientes(suc)
    ases, caps = asesores_y_capacitaciones(suc)
    pol, sin = polizas_y_siniestros(suc, prod, cli, ases)
    return {"sucursales": suc, "productos": prod, "clientes": cli, "asesores": ases, "capacitaciones": caps,
            "polizas": pol, "siniestros": sin, "recaudo_diario": recaudo_diario(), "campanas": campanas()}
