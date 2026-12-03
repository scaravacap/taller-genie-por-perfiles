"""Esquemas de las tablas del taller, con comentarios de columna en español.

Genie lee los comentarios de Unity Catalog para interpretar los valores, por eso
se crean junto con cada tabla. Las especificaciones se escriben una sola vez y las
usan los tres notebooks.
"""
import numpy as np
import pandas as pd

# (columna, tipo SQL, comentario)
S = "STRING"
I = "INT"
B = "BIGINT"
D = "DOUBLE"
F = "DATE"
L = "BOOLEAN"

TABLAS = {
    # ------------------------------------------------------------------ dimensiones
    "sucursales": ("Sucursales de la aseguradora, dos por ciudad. Se une con polizas y asesores por sucursal_id. DATOS SINTÉTICOS para el taller.", [
        ("sucursal_id", S, "Identificador de la sucursal (S01 a S48)."),
        ("nombre_sucursal", S, "Nombre de la sucursal: ciudad y zona (Centro o Norte)."),
        ("ciudad", S, "Ciudad donde opera la sucursal."),
        ("region", S, "Región comercial: Antioquia, Bogotá y Cundinamarca, Valle del Cauca, Caribe, Santander o Eje Cafetero."),
        ("tipo_sucursal", S, "Propia si la opera la aseguradora, Aliada si la opera un aliado comercial."),
        ("fecha_apertura", F, "Fecha en la que abrió la sucursal."),
    ]),
    "productos": ("Catálogo de productos de seguros (22 productos en cuatro ramos). Se une con polizas por producto_id. DATOS SINTÉTICOS para el taller.", [
        ("producto_id", S, "Identificador del producto (PR01 a PR22)."),
        ("nombre_producto", S, "Nombre comercial del producto, por ejemplo Auto Todo Riesgo o Salud Familiar."),
        ("ramo", S, "Ramo del seguro: Autos, Salud, Vida u Hogar."),
        ("nivel", S, "Nivel de cobertura del producto: Básico, Plus o Premium."),
        ("prima_anual_base_cop", B, "Prima anual de referencia del producto en pesos colombianos, antes de ajustes por cliente y descuentos."),
    ]),
    "clientes": ("Clientes de la aseguradora. Un cliente puede tener varias pólizas. No incluye nombres ni documentos. DATOS SINTÉTICOS para el taller.", [
        ("cliente_id", S, "Identificador del cliente (C00001 en adelante). No es un documento real."),
        ("edad", I, "Edad del cliente en años al cierre de noviembre de 2026."),
        ("region", S, "Región de residencia del cliente."),
        ("ciudad", S, "Ciudad de residencia del cliente."),
        ("canal_adquisicion", S, "Canal por el que llegó el cliente: Asesor, Digital, Bancaseguros, Línea telefónica o Aliado."),
        ("fecha_registro", F, "Fecha en la que el cliente se registró por primera vez."),
    ]),
    # ------------------------------------------------------------------ track 1
    "polizas_ml": ("Una fila por póliza, con atributos del cliente y la etiqueta de cancelación para modelos. Se une con siniestros por poliza_id. DATOS SINTÉTICOS para el taller.", [
        ("poliza_id", S, "Identificador de la póliza (P000001 en adelante)."),
        ("cliente_id", S, "Cliente titular. Se une con clientes."),
        ("producto_id", S, "Producto contratado. Se une con productos."),
        ("ramo", S, "Ramo del seguro: Autos, Salud, Vida u Hogar."),
        ("sucursal_id", S, "Sucursal que vendió la póliza. Se une con sucursales."),
        ("region", S, "Región del cliente."),
        ("canal_venta", S, "Canal de venta: Asesor, Digital, Bancaseguros, Línea telefónica o Aliado."),
        ("fecha_emision", F, "Fecha de emisión de la póliza. Cada póliza dura 12 meses."),
        ("forma_pago", S, "Forma de pago de la prima: Mensual, Trimestral, Semestral o Anual."),
        ("descuento_pct", I, "Porcentaje de descuento comercial otorgado (0, 5, 10, 15 o 20)."),
        ("prima_anual_cop", B, "Prima anual cobrada en pesos colombianos, ya con descuento."),
        ("edad", I, "Edad del cliente en años."),
        ("n_siniestros", I, "Cantidad de siniestros reportados sobre la póliza."),
        ("estado", S, "Estado actual: Vigente o Cancelada."),
        ("fecha_cancelacion", F, "Fecha de cancelación. Vacía si la póliza sigue vigente."),
        ("cancelada_12m", D, "Etiqueta para modelos: 1 si la póliza se canceló dentro de los 12 meses desde la emisión, 0 si no. Vacía para pólizas emitidas después del 30 de noviembre de 2025, porque su ventana de 12 meses no ha cerrado."),
    ]),
    "siniestros_ml": ("Una fila por siniestro reportado, con descripción en texto libre y la etiqueta de fraude confirmado. Se une con polizas por poliza_id. DATOS SINTÉTICOS para el taller.", [
        ("siniestro_id", S, "Identificador del siniestro (SIN000001 en adelante)."),
        ("poliza_id", S, "Póliza afectada. Se une con polizas."),
        ("fecha_ocurrencia", F, "Fecha en la que ocurrió el evento."),
        ("fecha_reporte", F, "Fecha en la que el cliente lo reportó."),
        ("fecha_cierre", F, "Fecha de cierre del siniestro. Vacía mientras está En revisión."),
        ("ramo", S, "Ramo de la póliza afectada."),
        ("tipo_siniestro", S, "Tipo de evento, por ejemplo Choque, Daño por agua, Hospitalización o Fallecimiento. Depende del ramo."),
        ("canal_reporte", S, "Canal por el que se reportó: App, Línea telefónica, Sucursal o Asesor."),
        ("monto_reclamado_cop", B, "Monto reclamado por el cliente en pesos colombianos."),
        ("monto_pagado_cop", D, "Monto pagado en pesos colombianos. 0 si se rechazó o se cerró sin pago, vacío mientras está En revisión."),
        ("estado", S, "Pagado, Rechazado, Cerrado sin pago o En revisión."),
        ("dias_resolucion", D, "Días entre el reporte y el cierre. Vacío mientras está En revisión."),
        ("fraude_confirmado", D, "Etiqueta para modelos: 1 si la unidad antifraude confirmó fraude, 0 si no. Vacía mientras está En revisión."),
        ("descripcion", S, "Descripción del evento en texto libre, tal como la registra quien atiende el reporte."),
        ("region", S, "Región de la póliza."),
    ]),
    "recaudo_diario": ("Recaudo diario de primas por región y ramo desde el 1 de enero de 2024 hasta el 30 de noviembre de 2026. Una fila por día, región y ramo. DATOS SINTÉTICOS para el taller.", [
        ("fecha", F, "Día del recaudo."),
        ("region", S, "Región comercial."),
        ("ramo", S, "Ramo del seguro: Autos, Salud, Vida u Hogar."),
        ("polizas_pagadas", I, "Cantidad de pólizas con pago de prima registrado ese día."),
        ("recaudo_cop", B, "Valor recaudado ese día en pesos colombianos."),
    ]),
    # ------------------------------------------------------------------ track 3
    "polizas": ("Una fila por póliza vendida desde enero de 2024. Se une con productos, sucursales, asesores y siniestros. DATOS SINTÉTICOS para el taller.", [
        ("poliza_id", S, "Identificador de la póliza (P000001 en adelante)."),
        ("cliente_id", S, "Identificador del cliente titular. Un cliente puede tener varias pólizas."),
        ("rango_edad", S, "Rango de edad del cliente: 18-29, 30-44, 45-59 o 60+."),
        ("ramo", S, "Ramo del seguro: Autos, Salud, Vida u Hogar."),
        ("producto_id", S, "Producto contratado. Se une con productos."),
        ("sucursal_id", S, "Sucursal que vendió la póliza. Se une con sucursales."),
        ("canal_venta", S, "Canal de venta: Asesor, Digital, Bancaseguros, Línea telefónica o Aliado."),
        ("asesor_id", S, "Asesor que vendió la póliza. Solo se llena cuando el canal de venta es Asesor. Se une con asesores."),
        ("fecha_emision", F, "Fecha de emisión de la póliza."),
        ("forma_pago", S, "Forma de pago de la prima: Mensual, Trimestral, Semestral o Anual."),
        ("descuento_pct", I, "Porcentaje de descuento comercial otorgado (0, 5, 10, 15 o 20)."),
        ("prima_anual_cop", B, "Prima anual en pesos colombianos, ya con descuento."),
        ("estado", S, "Estado actual de la póliza: Vigente o Cancelada."),
        ("fecha_cancelacion", F, "Fecha de cancelación. Vacía si la póliza sigue vigente."),
    ]),
    "siniestros": ("Una fila por siniestro reportado desde enero de 2024. Se une con polizas por poliza_id. DATOS SINTÉTICOS para el taller.", [
        ("siniestro_id", S, "Identificador del siniestro (SIN000001 en adelante)."),
        ("poliza_id", S, "Póliza afectada. Se une con polizas."),
        ("ramo", S, "Ramo de la póliza afectada."),
        ("tipo_siniestro", S, "Tipo de evento, por ejemplo Choque, Daño por agua, Hospitalización o Fallecimiento."),
        ("canal_reporte", S, "Canal por el que se reportó: App, Línea telefónica, Sucursal o Asesor."),
        ("fecha_ocurrencia", F, "Fecha en la que ocurrió el evento."),
        ("fecha_reporte", F, "Fecha en la que el cliente lo reportó."),
        ("fecha_cierre", F, "Fecha de cierre. Vacía mientras el siniestro está En revisión."),
        ("estado", S, "Pagado, Rechazado, Cerrado sin pago o En revisión. Un siniestro En revisión todavía no tiene decisión."),
        ("monto_reclamado_cop", B, "Monto reclamado por el cliente en pesos colombianos."),
        ("monto_pagado_cop", D, "Monto pagado en pesos colombianos. 0 si se rechazó o se cerró sin pago, vacío mientras está En revisión."),
        ("dias_resolucion", D, "Días entre el reporte y el cierre. Vacío mientras está En revisión."),
        ("marca_antifraude", S, "Sí si la unidad antifraude confirmó fraude, No si lo descartó. Vacío mientras está En revisión. Dato sensible."),
        ("descripcion", S, "Descripción del evento en texto libre."),
    ]),
    "campanas_mercadeo": ("Una fila por campaña comercial, con su embudo: leads, cotizaciones y pólizas vendidas. DATOS SINTÉTICOS para el taller.", [
        ("campana_id", S, "Identificador de la campaña (CMP0001 en adelante)."),
        ("nombre_campana", S, "Nombre de la campaña, incluye el ramo, el año y el trimestre."),
        ("ramo", S, "Ramo que promociona la campaña: Autos, Salud, Vida u Hogar."),
        ("canal", S, "Canal de la campaña: Correo electrónico, WhatsApp, Redes sociales, SMS, Línea telefónica o Alianza."),
        ("objetivo", S, "Objetivo de la campaña: Adquisición, Retención o Venta cruzada."),
        ("fecha_inicio", F, "Fecha de inicio de la campaña."),
        ("fecha_fin", F, "Fecha de fin de la campaña."),
        ("inversion_cop", B, "Inversión total de la campaña en pesos colombianos."),
        ("leads", I, "Personas interesadas que dejaron sus datos durante la campaña."),
        ("cotizaciones", I, "Cotizaciones generadas a partir de los leads."),
        ("polizas_vendidas", I, "Pólizas vendidas atribuidas a la campaña."),
        ("prima_vendida_cop", B, "Prima anual de las pólizas vendidas, en pesos colombianos."),
    ]),
    "asesores": ("Asesores comerciales de las sucursales propias. Se une con polizas por asesor_id y con capacitaciones. DATOS SINTÉTICOS para el taller.", [
        ("asesor_id", S, "Identificador del asesor (A0001 en adelante). No es un documento real."),
        ("sucursal_id", S, "Sucursal a la que pertenece. Se une con sucursales."),
        ("cargo", S, "Cargo: Asesor junior, Asesor, Asesor senior o Coordinador."),
        ("fecha_ingreso", F, "Fecha de ingreso a la aseguradora."),
        ("activo", L, "Verdadero si el asesor sigue activo."),
        ("certificado_ventas_consultivas", L, "Verdadero si el asesor aprobó el curso Ventas consultivas."),
    ]),
    "capacitaciones": ("Una fila por matrícula de un asesor en un curso de formación. Se une con asesores por asesor_id. DATOS SINTÉTICOS para el taller.", [
        ("capacitacion_id", S, "Identificador de la matrícula (CAP00001 en adelante)."),
        ("asesor_id", S, "Asesor matriculado. Se une con asesores."),
        ("curso", S, "Nombre del curso."),
        ("categoria_curso", S, "Categoría del curso: Producto, Ventas, Servicio, Cumplimiento, Habilidades digitales, Inteligencia artificial o Liderazgo."),
        ("modalidad", S, "Virtual, Presencial o Híbrido."),
        ("horas", I, "Horas de duración del curso."),
        ("fecha_inicio", F, "Fecha de inicio de la matrícula."),
        ("fecha_fin", F, "Fecha en la que se finalizó. Vacía si el curso no se ha finalizado."),
        ("estado", S, "Estado de la matrícula: Sin iniciar, En curso o Finalizado."),
        ("resultado", S, "Resultado del curso. Vacío mientras no está Finalizado."),
        ("calificacion", D, "Calificación de 0 a 5. Vacía mientras no está Finalizado."),
    ]),
    # ------------------------------------------------------------------ track 2
    "siniestros_raw": ("Export crudo (capa bronce) de siniestros, tal como llegó de tres sistemas de origen. Todo es texto y trae problemas de calidad a propósito. Se limpia a plata en el taller. DATOS SINTÉTICOS.", [
        ("id_siniestro", S, "Identificador del siniestro. Puede venir repetido: el mismo siniestro se carga más de una vez."),
        ("poliza_id", S, "Identificador de la póliza. Puede traer espacios, minúsculas o el valor SIN-POLIZA."),
        ("ramo", S, "Ramo del seguro, escrito de formas distintas (mayúsculas, minúsculas, espacios)."),
        ("producto", S, "Nombre del producto."),
        ("ciudad", S, "Ciudad de la sucursal, con y sin tildes, en mayúsculas o minúsculas."),
        ("fecha_ocurrencia", S, "Fecha del evento como texto, en tres formatos distintos: 2025-03-14, 14/03/2025 y 14-mar-2025."),
        ("fecha_reporte", S, "Fecha del reporte como texto, en el mismo formato que fecha_ocurrencia de la fila."),
        ("fecha_cierre", S, "Fecha de cierre como texto. Vacía si el siniestro sigue en revisión."),
        ("tipo_siniestro", S, "Tipo de evento."),
        ("canal_reporte", S, "Canal por el que se reportó."),
        ("monto_reclamado", S, "Monto reclamado como texto: 1250000, $1.250.000,00 o $ 1.250.000. Puede faltar."),
        ("monto_pagado", S, "Monto pagado como texto, en los mismos formatos. Los faltantes llegan como vacío, -, N/A o NULL."),
        ("estado", S, "Estado del siniestro, con mayúsculas, minúsculas y espacios inconsistentes."),
        ("descripcion", S, "Descripción en texto libre, a veces con espacios al inicio."),
        ("marca_antifraude", S, "Marca de fraude con valores mezclados: S, N, 1, 0, true y false."),
        ("sistema_origen", S, "Sistema que envió el registro: sistema_legacy, portal_aliados o app_movil."),
        ("fecha_carga", S, "Fecha en la que el registro llegó al lago de datos (AAAA-MM-DD)."),
    ]),
}

_ENTERO = ("INT", "BIGINT")


def _vacio(v):
    if v is None:
        return True
    try:
        return bool(pd.isna(v))
    except (TypeError, ValueError):
        return False


def _convertir(v, tipo):
    if _vacio(v):
        return None
    if tipo in _ENTERO:
        return int(v)
    if tipo == "DOUBLE":
        return float(v)
    if tipo == "DATE":
        return pd.Timestamp(v).date()
    if tipo == "BOOLEAN":
        return bool(v)
    return str(v)


def filas(df, nombre):
    """Convierte un DataFrame de pandas en tuplas de Python según el esquema de la tabla."""
    cols = TABLAS[nombre][1]
    nombres = [c[0] for c in cols]
    tipos = [c[1] for c in cols]
    faltan = [c for c in nombres if c not in df.columns]
    assert not faltan, f"{nombre}: faltan columnas {faltan}"
    datos = df[nombres].astype(object).values.tolist()
    return [tuple(_convertir(v, t) for v, t in zip(fila, tipos)) for fila in datos]


def ddl(fq_tabla, nombre):
    comentario, cols = TABLAS[nombre]
    def esc(x):
        return x.replace("'", "\\'")
    lineas = ",\n  ".join(f"`{c}` {t} COMMENT '{esc(k)}'" for c, t, k in cols)
    return f"CREATE OR REPLACE TABLE {fq_tabla} (\n  {lineas}\n) COMMENT '{esc(comentario)}'"


def escribir(spark, catalogo, esquema, nombre, df, destino=None):
    """Crea la tabla con comentarios y la llena. Devuelve la cantidad de filas."""
    from pyspark.sql.types import (StructType, StructField, StringType, IntegerType, LongType,
                                   DoubleType, DateType, BooleanType)
    mapa = {"STRING": StringType(), "INT": IntegerType(), "BIGINT": LongType(), "DOUBLE": DoubleType(),
            "DATE": DateType(), "BOOLEAN": BooleanType()}
    cols = TABLAS[nombre][1]
    schema = StructType([StructField(c, mapa[t], True) for c, t, _ in cols])
    fq = f"{catalogo}.{esquema}.{destino or nombre}"
    spark.sql(ddl(fq, nombre))
    sdf = spark.createDataFrame(filas(df, nombre), schema)
    sdf.write.mode("append").insertInto(fq)
    return spark.table(fq).count()


# ---------------------------------------------------------------------------
# Vistas de cada track a partir del mundo
# ---------------------------------------------------------------------------
def _rango_edad(e):
    return np.where(e < 30, "18-29", np.where(e < 45, "30-44", np.where(e < 60, "45-59", "60+")))


def tablas_track1(w):
    pol = w["polizas"].copy()
    return {"sucursales": w["sucursales"], "productos": w["productos"], "clientes": w["clientes"],
            "polizas_ml": pol, "siniestros_ml": w["siniestros"], "recaudo_diario": w["recaudo_diario"]}


def tablas_track3(w):
    pol = w["polizas"].copy()
    pol["rango_edad"] = _rango_edad(pol.edad.values)
    sin = w["siniestros"].copy()
    sin["marca_antifraude"] = np.where(sin.fraude_confirmado.isna(), None, np.where(sin.fraude_confirmado == 1.0, "Sí", "No"))
    return {"sucursales": w["sucursales"], "productos": w["productos"], "polizas": pol, "siniestros": sin,
            "campanas_mercadeo": w["campanas"], "asesores": w["asesores"], "capacitaciones": w["capacitaciones"]}
