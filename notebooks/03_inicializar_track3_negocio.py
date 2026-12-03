# Databricks notebook source
# MAGIC %md
# MAGIC # Track 3. Inicializar los datos: Analista de Negocio
# MAGIC
# MAGIC Este notebook crea el esquema `negocio` con siete tablas de una aseguradora ficticia, ya limpias y con comentarios en español. Sobre ellas le hacen preguntas a **Genie One**.
# MAGIC
# MAGIC | Tabla | Filas | Área que la usa |
# MAGIC |---|---|---|
# MAGIC | `polizas` | 14.000 | Comercial |
# MAGIC | `siniestros` | 16.035 | Siniestros y operaciones |
# MAGIC | `campanas_mercadeo` | 150 | Mercadeo |
# MAGIC | `asesores` | 420 | Comercial y Talento Humano |
# MAGIC | `capacitaciones` | 4.336 | Talento Humano |
# MAGIC | `productos` | 22 | Catálogo de productos |
# MAGIC | `sucursales` | 48 | Catálogo de sucursales |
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
spark.sql(f"CREATE SCHEMA IF NOT EXISTS {CAT}.negocio COMMENT 'Track 3: pólizas, siniestros, campañas y formación de una aseguradora ficticia. Sintético'")

# COMMAND ----------

# MAGIC %md ## 2. Generar y escribir las tablas
# MAGIC
# MAGIC Cada columna lleva un comentario de Unity Catalog. Genie One los lee para interpretar los valores, por eso se crean junto con las tablas.

# COMMAND ----------

mundo_ = mundo.construir()
tablas = esquema.tablas_track3(mundo_)

resultado = {}
for nombre, df in tablas.items():
    resultado[nombre] = esquema.escribir(spark, CAT, "negocio", nombre, df)
    print(f"{nombre}: {resultado[nombre]:,} filas")

# COMMAND ----------

# MAGIC %md ## 3. Verificación

# COMMAND ----------

esperado = {"polizas": 14000, "siniestros": 16035, "campanas_mercadeo": 150, "asesores": 420,
            "capacitaciones": 4336, "productos": 22, "sucursales": 48}
for t, n in esperado.items():
    real = resultado[t]
    ok = real == n
    print(("OK   " if ok else "ERROR"), f"{t}: {real:,} filas (esperado {n:,})")
    assert ok, f"{t} no coincide con lo esperado"

# COMMAND ----------

display(spark.sql(f"""
SELECT ramo, estado, count(*) AS siniestros
FROM {CAT}.negocio.siniestros
GROUP BY ALL ORDER BY ramo, estado
"""))

# COMMAND ----------

# MAGIC %md
# MAGIC ## Listo
# MAGIC
# MAGIC Las tablas quedaron en el esquema `negocio` del catálogo que escribieron en el widget (por defecto `taller_genie`). Abran **Genie One** en el menú lateral y sigan el Track 3 de la guía o de la app.
