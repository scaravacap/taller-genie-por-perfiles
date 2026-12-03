# Databricks notebook source
# MAGIC %md
# MAGIC # Track 2. Inicializar los datos: Analista de Datos/BI e Ingeniero de Datos
# MAGIC
# MAGIC Este notebook crea la **capa bronce** del track: una tabla cruda de siniestros, tal como llegó de tres sistemas de origen, con los problemas de calidad que trae un dato real. Ustedes la limpian a plata, la agregan a oro y la documentan.
# MAGIC
# MAGIC | Esquema | Qué tiene |
# MAGIC |---|---|
# MAGIC | `bronce` | `siniestros_raw`, 16.754 filas, todo en texto, con duplicados, formatos mezclados y valores sucios |
# MAGIC | `plata` | Vacío. Aquí escriben la tabla limpia |
# MAGIC | `oro` | Vacío. Aquí escriben las agregaciones, la wiki y la metric view |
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

# MAGIC %md ## 1. Catálogo y esquemas

# COMMAND ----------

spark.sql(f"CREATE CATALOG IF NOT EXISTS {CAT} COMMENT 'Taller de Genie por perfiles. Datos 100% sintéticos'")
spark.sql(f"CREATE SCHEMA IF NOT EXISTS {CAT}.bronce COMMENT 'Track 2: datos crudos tal como llegan de los sistemas de origen. Sintético'")
spark.sql(f"CREATE SCHEMA IF NOT EXISTS {CAT}.plata COMMENT 'Track 2: datos limpios y tipados. Lo construyen los participantes'")
spark.sql(f"CREATE SCHEMA IF NOT EXISTS {CAT}.oro COMMENT 'Track 2: agregaciones, metric views y documentación. Lo construyen los participantes'")

# COMMAND ----------

# MAGIC %md ## 2. Generar la tabla cruda
# MAGIC
# MAGIC La tabla trae **problemas sembrados a propósito**. Cada uno tiene un conteo conocido, que aparece en la guía del track, para que comprueben que su limpieza funciona.

# COMMAND ----------

mundo_ = mundo.construir()
raw, defectos = mundo.bronce_siniestros(mundo_["siniestros"], mundo_["polizas"], mundo_["productos"], mundo_["sucursales"])
n = esquema.escribir(spark, CAT, "bronce", "siniestros_raw", raw)
print(f"siniestros_raw: {n:,} filas")

# COMMAND ----------

# MAGIC %md ## 3. Verificación

# COMMAND ----------

assert n == 16754, f"siniestros_raw tiene {n} filas y se esperaban 16754"
print("OK   bronce.siniestros_raw: 16.754 filas, 17 columnas")
assert len(spark.table(f"{CAT}.bronce.siniestros_raw").columns) == 17

# COMMAND ----------

# MAGIC %md
# MAGIC Una mirada rápida a lo que van a limpiar. Fíjense en las fechas, los montos y el estado:

# COMMAND ----------

display(spark.sql(f"""
SELECT id_siniestro, ramo, ciudad, fecha_ocurrencia, monto_reclamado, monto_pagado, estado, sistema_origen
FROM {CAT}.bronce.siniestros_raw
ORDER BY rand(7) LIMIT 15
"""))

# COMMAND ----------

# MAGIC %md
# MAGIC ## Listo
# MAGIC
# MAGIC La tabla quedó en `bronce.siniestros_raw` del catálogo que escribieron en el widget (por defecto `taller_genie`). Abran un notebook nuevo, activen **Genie Code** y sigan el Track 2 de la guía o de la app.
