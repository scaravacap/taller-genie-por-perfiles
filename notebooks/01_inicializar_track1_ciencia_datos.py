# Databricks notebook source
# MAGIC %md
# MAGIC # Track 1. Inicializar los datos: Científico de Datos e Ingeniero de IA/ML
# MAGIC
# MAGIC Este notebook crea, en el workspace de ustedes, el esquema `ciencia_datos` con seis tablas de una aseguradora ficticia, listas para modelar:
# MAGIC
# MAGIC | Tabla | Filas | Qué contiene |
# MAGIC |---|---|---|
# MAGIC | `polizas` | 14.000 | Una fila por póliza, con atributos del cliente y la etiqueta `cancelada_12m` |
# MAGIC | `siniestros` | 16.035 | Una fila por siniestro, con descripción en texto libre y la etiqueta `fraude_confirmado` |
# MAGIC | `recaudo_diario` | 25.560 | Recaudo diario de primas por región y ramo, desde 2024 (serie de tiempo) |
# MAGIC | `clientes` | 9.000 | Edad, región y canal de captación |
# MAGIC | `productos` | 22 | Catálogo de productos por ramo |
# MAGIC | `sucursales` | 48 | Sucursales por ciudad y región |
# MAGIC
# MAGIC Los datos son **100% sintéticos y deterministas**: todos obtienen exactamente los mismos números. Ninguna persona, documento ni póliza es real.
# MAGIC
# MAGIC **Cómputo:** serverless. **Tiempo:** 1 minuto.
# COMMAND ----------

dbutils.widgets.text("catalogo", "taller_genie", "Catálogo")
CAT = dbutils.widgets.get("catalogo").strip()

import os, sys
_aqui = os.getcwd()
for _ruta in (_aqui, os.path.dirname(_aqui)):
    if os.path.isdir(os.path.join(_ruta, "datos")):
        sys.path.insert(0, _ruta)
        break
else:
    raise RuntimeError("No encuentro la carpeta datos/. Abran este notebook desde el Git folder del repositorio.")

from datos import mundo, esquema

print("Destino:", CAT)

# COMMAND ----------

# MAGIC %md ## 1. Catálogo y esquema

# COMMAND ----------

spark.sql(f"CREATE CATALOG IF NOT EXISTS {CAT} COMMENT 'Taller de Genie por perfiles. Datos 100% sintéticos'")
spark.sql(f"CREATE SCHEMA IF NOT EXISTS {CAT}.ciencia_datos COMMENT 'Track 1: datos de una aseguradora ficticia listos para modelar. Sintético'")

# COMMAND ----------

# MAGIC %md ## 2. Generar y escribir las tablas
# MAGIC
# MAGIC Cada columna lleva un comentario de Unity Catalog. Genie Code los lee para entender qué significa cada valor, por ejemplo que `cancelada_12m` queda vacía para las pólizas cuya ventana de 12 meses no ha cerrado.

# COMMAND ----------

mundo_ = mundo.construir()
tablas = esquema.tablas_track1(mundo_)
destino = {"polizas_ml": "polizas", "siniestros_ml": "siniestros"}

resultado = {}
for origen, df in tablas.items():
    nombre = destino.get(origen, origen)
    resultado[nombre] = esquema.escribir(spark, CAT, "ciencia_datos", origen, df, destino=nombre)
    print(f"{nombre}: {resultado[nombre]:,} filas")

# COMMAND ----------

# MAGIC %md ## 3. Verificación

# COMMAND ----------

esperado = {"polizas": 14000, "siniestros": 16035, "recaudo_diario": 25560, "clientes": 9000, "productos": 22, "sucursales": 48}
for t, n in esperado.items():
    real = resultado[t]
    ok = real == n
    print(("OK   " if ok else "ERROR"), f"{t}: {real:,} filas (esperado {n:,})")
    assert ok, f"{t} no coincide con lo esperado"

# COMMAND ----------

display(spark.sql(f"""
SELECT ramo,
       count(*) AS polizas,
       count(cancelada_12m) AS con_etiqueta,
       round(avg(cancelada_12m) * 100, 1) AS pct_cancelada_12m
FROM {CAT}.ciencia_datos.polizas
GROUP BY ramo ORDER BY ramo
"""))

# COMMAND ----------

# MAGIC %md
# MAGIC ## Listo
# MAGIC
# MAGIC Las tablas quedaron en el esquema `ciencia_datos` del catálogo que escribieron en el widget (por defecto `taller_genie`). Abran un notebook nuevo, activen **Genie Code** y sigan el Track 1 de la guía o de la app.
