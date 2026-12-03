# Taller Genie por perfiles

Un taller práctico de Databricks para audiencias mixtas. Una app con tres caminos guiados, cada uno con prompts listos para copiar y el resultado esperado de cada paso, sobre los datos sintéticos de una aseguradora ficticia.

| Track | Perfil | Herramienta | Qué hacen |
|---|---|---|---|
| 1 | Científico de Datos o Ingeniero de IA/ML | Genie Code | Exploran, entrenan un modelo de cancelación y otro de fraude, pronostican el recaudo, escalan con `applyInPandas` y aplican AI Functions al texto |
| 2 | Analista de Datos/BI o Ingeniero de Datos | Genie Code | Parten de una tabla cruda (bronce), la limpian a plata, agregan a oro, definen metric views y documentan con comentarios y páginas de wiki |
| 3 | Analista de Negocio | Genie One | Exploran datos, hacen preguntas de Comercial, Siniestros, Mercadeo y Talento Humano, validan respuestas, usan memoria, una skill con Gmail y Google Docs, y tareas programadas |

Cada track dura 70 minutos y tiene pasos opcionales para quienes terminen antes.

## Empezar en 10 minutos

1. **Clonen el repositorio en Databricks.** En el workspace: **Workspace > Create > Git folder** y peguen la URL de este repositorio.
2. **Creen los datos de su track.** Abran el notebook que corresponde, conecten cómputo serverless y pulsen **Run all**:
   - `notebooks/01_inicializar_track1_ciencia_datos`
   - `notebooks/02_inicializar_track2_ingenieria_bi`
   - `notebooks/03_inicializar_track3_negocio`
3. **Desplieguen la app guía** (siguiente sección) o abran la guía en Markdown de su track en `docs/`.

Los datos quedan en el catálogo `taller_genie`.

## Desplegar la app como Databricks App

La app es FastAPI con un frontend estático. No tiene paso de compilación ni dependencias fuera de `app/requirements.txt`.

**Desde la interfaz, directo desde GitHub.** En **Compute > Apps > Create app > Custom**, escriban el nombre de la app y en el paso 2, **Configure Git repository**, usen estos valores:

| Campo | Valor |
|---|---|
| Git repository URL | `https://github.com/scaravacap/taller-genie-por-perfiles` |
| Git provider | GitHub |
| Git reference (branch/tag/commit) | `main` |
| Reference type | Branch |
| Source code path | `app` |
| Git credential | No credential (el repositorio es público) |

Dejen sin marcar **Enable auto deploy on push events**, que no está disponible en repositorios públicos. Pulsen **Create app** y, cuando termine de crearse, **Deploy**. No hace falta configurar nada en el paso 3.

**Desde el CLI.**

```bash
databricks apps create taller-genie-por-perfiles
databricks sync ./app /Workspace/Users/<su-usuario>/taller-genie-app --full
databricks apps deploy taller-genie-por-perfiles --source-code-path /Workspace/Users/<su-usuario>/taller-genie-app
```

**Local.**

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r app/requirements.txt
python app/main.py        # http://localhost:8000
```

Cada track tiene un enlace directo: `http://localhost:8000/#analista-negocio/3` abre el track 3 en el paso 3.

## Datos sintéticos

Los tres tracks comparten el mismo mundo: una aseguradora ficticia con 4 ramos (Vida, Salud, Autos y Hogar), 6 regiones, 48 sucursales, 14.000 pólizas, 16.035 siniestros, 420 asesores, 150 campañas de mercadeo y 4.336 matrículas de capacitación. Ninguna persona, documento ni póliza es real.

| Track | Esquema | Tablas |
|---|---|---|
| 1 | `ciencia_datos` | `polizas`, `siniestros`, `recaudo_diario`, `clientes`, `productos`, `sucursales` |
| 2 | `bronce`, `plata`, `oro` | `bronce.siniestros_raw`, con problemas de calidad sembrados. Las capas plata y oro las construyen ustedes |
| 3 | `negocio` | `polizas`, `siniestros`, `campanas_mercadeo`, `asesores`, `capacitaciones`, `productos`, `sucursales` |

El generador (`datos/mundo.py`) es determinista: no usa números aleatorios de NumPy sino una función hash con enteros, así que cualquier persona, en cualquier máquina, obtiene exactamente las mismas filas. Por eso cada paso de la guía puede decir qué cifra esperar. Todas las columnas llevan comentarios de Unity Catalog en español, que Genie lee para interpretar los datos.

Para ver las cifras de referencia desde el generador: `python tools/cifras.py`.

## Databricks Free Edition

El taller está pensado para que cada participante use su propia cuenta de Free Edition. Se probaron ahí los notebooks de inicialización, las metric views, las AI Functions, los pipelines declarativos con expectativas, los Jobs con horario y alerta por correo, el registro de modelos en Unity Catalog y un endpoint de Model Serving de CPU con escala a cero.

Un detalle del track 1: el entorno serverless puede traer una versión de MLflow anterior a 2.17, con la que el registro en Unity Catalog falla con `AccessDenied`. El prompt del paso 3 pide actualizarla con `%pip install -U mlflow`.

## Estructura

```
app/            App (FastAPI + frontend estático) y app/data/tracks.json generado
contenido/      Texto de los tres tracks (fuente de verdad)
datos/          Generador de datos sintéticos y esquemas con comentarios
notebooks/      Un notebook de inicialización por track
docs/           Guías en Markdown por track y notas para quien facilita
tools/          generar.py (contenido a JSON y guías) y cifras.py (cifras de referencia)
```

Para cambiar el contenido, editen `contenido/*.py` y ejecuten `python tools/generar.py`, que reescribe `app/data/tracks.json` y las guías de `docs/`.

## Para quien facilita

Lean `docs/FACILITADORES.md` antes de la sesión: tiene el tiempo por bloque, las cifras de referencia, los problemas sembrados en la tabla cruda y la lista de verificación previa.

## Licencia

MIT. Ver `LICENSE`.
