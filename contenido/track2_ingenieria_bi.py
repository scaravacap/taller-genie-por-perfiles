"""Track 2. Analista de Datos/BI e Ingeniero de Datos. Herramienta: Genie Code."""

TRACK = {
    "id": "datos-bi",
    "numero": 2,
    "title": "Analista de Datos/BI e Ingeniero de Datos",
    "subtitle": "De una tabla cruda a métricas gobernadas con Genie Code",
    "description": (
        "Ustedes no empiezan de cero: reciben una tabla cruda de siniestros con los problemas que traen los sistemas de origen. "
        "Con Genie Code la limpian hasta una capa plata, la agregan en una capa oro, definen metric views y documentan "
        "todo para que otros lo encuentren y lo usen."
    ),
    "icon": "🛠️",
    "color": "#D97706",
    "herramienta": "Genie Code",
    "notebook": "notebooks/02_inicializar_track2_ingenieria_bi.py",
    "esquemas": ["bronce", "plata", "oro"],
    "estimatedMinutes": 70,
    "participantCount": 0,
    "steps": [
        {
            "id": "bi-0",
            "title": "Preparen sus datos",
            "tool": "Notebook",
            "minutes": 5,
            "description": (
                "Creen la tabla cruda con un notebook. No tienen que escribir código: solo lo ejecutan.\n\n"
                "1. En el menú lateral, **Workspace > Create > Git folder**, con la URL del repositorio del taller.\n"
                "2. Abran `notebooks/02_inicializar_track2_ingenieria_bi`.\n"
                "3. Conecten el cómputo **Serverless** (arriba a la derecha) y pulsen **Run all**. Tarda 1 minuto.\n"
                "4. La última parte imprime `OK`. Si dice `ERROR`, ejecuten el notebook completo otra vez: es seguro repetirlo.\n"
                "5. Creen un notebook nuevo para el resto del track y abran **Genie Code** (el panel del asistente a la derecha, o `Cmd/Ctrl + I` en una celda)."
            ),
            "prompt": None,
            "expectedOutput": "La tabla `taller_genie.bronce.siniestros_raw` con 16.754 filas y 17 columnas, todas de tipo texto, y los esquemas vacíos `plata` y `oro`.",
            "tips": [
                "Esta tabla es el export de tres sistemas de origen (`sistema_legacy`, `portal_aliados` y `app_movil`), y trae los problemas a propósito.",
            ],
            "warningNote": None,
        },
        {
            "id": "bi-1",
            "title": "Perfilen la tabla cruda",
            "tool": "Genie Code",
            "minutes": 7,
            "description": "Antes de limpiar hay que saber qué está roto. Pídanle a Genie Code un perfil que encuentre los problemas y los cuente.",
            "prompt": (
                "Haz un perfil de calidad de la tabla taller_genie.bronce.siniestros_raw. Todas las columnas son texto:\n\n"
                "1. Filas, valores nulos y valores distintos por columna\n"
                "2. Valores distintos de ramo, estado, ciudad y marca_antifraude. Dime cuáles son el mismo valor escrito de varias formas (mayúsculas, espacios, tildes) y cuántos valores distintos quedarían al normalizarlos\n"
                "3. Formatos que aparecen en fecha_ocurrencia, fecha_reporte, fecha_cierre y fecha_carga, con un ejemplo de cada uno\n"
                "4. Formatos que aparecen en monto_reclamado y monto_pagado, y qué textos representan un valor nulo\n"
                "5. Cuántos id_siniestro aparecen más de una vez, y de esos cuántos son filas idénticas y cuántos difieren en fecha_carga o en sistema_origen\n"
                "6. Cuántos poliza_id no tienen el formato P más seis dígitos, y cuántos siniestros tienen una fecha de cierre anterior a la de ocurrencia\n"
                "Presenta un resumen con una fila por problema y su conteo."
            ),
            "expectedOutput": "16.754 filas y 16.035 id_siniestro distintos. Ramo, estado y ciudad pasan de 16, 16 y 78 valores distintos a 4, 4 y 24 al normalizar. Fechas en tres formatos y montos en tres formatos. 66 siniestros con poliza_id SIN-POLIZA, 101 con fecha de cierre anterior a la de ocurrencia, 379 filas duplicadas exactas y 340 reenvíos del mismo siniestro con otra fecha_carga (y a veces otro sistema_origen).",
            "tips": [
                "Los textos que representan un nulo en los montos incluyen `-`, `N/A` y `NULL`, además del nulo real.",
                "Hay poliza_id escritos con minúscula (`p000010`). No son errores de fondo, solo de forma: se normalizan con mayúscula.",
                "Guarden el resumen: es la lista de verificación de los pasos siguientes.",
            ],
            "warningNote": None,
        },
        {
            "id": "bi-2",
            "title": "De bronce a plata: normalizar y tipar",
            "tool": "Genie Code",
            "minutes": 10,
            "description": "Conviertan los textos en tipos reales y unifique los valores. Cada transformación tiene un conteo que pueden comprobar.",
            "prompt": (
                "Crea una vista temporal con la limpieza de taller_genie.bronce.siniestros_raw, usando PySpark o SQL:\n\n"
                "1. Texto: aplica trim a todas las columnas. Convierte ramo, estado y ciudad a su forma canónica: ramo y estado con la primera letra mayúscula y el resto en minúscula y con tildes correctas (por ejemplo En revisión), y ciudad con nombre propio y tildes (por ejemplo Bogotá, Medellín, Chía)\n"
                "2. Fechas: convierte fecha_ocurrencia, fecha_reporte, fecha_cierre y fecha_carga a tipo DATE. Los formatos son yyyy-MM-dd, dd/MM/yyyy y dd-MMM-yyyy con el mes abreviado en español (ene, feb, mar, abr, may, jun, jul, ago, sep, oct, nov, dic)\n"
                "3. Montos: convierte monto_reclamado y monto_pagado a BIGINT. Los formatos son 1234000, $ 1.234.000 y $1.234.000,00. Los textos -, N/A y NULL son nulos\n"
                "4. marca_antifraude: normaliza N, false y 0 a false, y S, true y 1 a true, y deja el resto en nulo\n"
                "5. poliza_id: en mayúscula y sin espacios\n"
                "6. Muéstrame, para cada columna transformada, cuántos valores quedaron nulos antes y después de convertir, para comprobar que no perdimos datos"
            ),
            "expectedOutput": "Ramo, estado y ciudad quedan con 4, 4 y 24 valores distintos. Ninguna fecha queda nula salvo fecha_cierre de los siniestros abiertos. monto_pagado queda nulo solo en los siniestros En revisión y monto_reclamado en 173 filas sin dato.",
            "tips": [
                "Si una conversión deja más nulos de los que el perfil encontró, el formato no estaba cubierto: pídanle a Genie Code que muestre las filas que fallaron.",
                "Los montos con punto de miles y coma decimal deben limpiarse antes de convertir. El orden importa: primero quitar el punto de miles y la coma con ceros, y después convertir.",
            ],
            "warningNote": None,
        },
        {
            "id": "bi-3",
            "title": "Deduplicar, poner en cuarentena y guardar la plata",
            "tool": "Genie Code",
            "minutes": 8,
            "description": "Una tabla plata no debe tener duplicados ni filas imposibles. Las filas rechazadas no se borran: van a una tabla de cuarentena para que alguien las revise.",
            "prompt": (
                "Con la vista temporal de limpieza de siniestros_raw que creaste en este notebook, termina la capa plata:\n\n"
                "1. Deduplica por id_siniestro conservando la fila con fecha_carga más reciente\n"
                "2. Separa a cuarentena las filas con poliza_id igual a SIN-POLIZA o con fecha_cierre anterior a fecha_ocurrencia, y agrega una columna motivo_cuarentena con el texto del problema\n"
                "3. Guarda las filas válidas en taller_genie.plata.siniestros con las columnas ya tipadas y las columnas fecha_carga y sistema_origen, y las de cuarentena en taller_genie.plata.siniestros_cuarentena\n"
                "4. Valida: conteo total antes y después, filas por estado y por ramo, y comprueba que no haya id_siniestro repetidos\n"
                "5. Agrega una verificación (assert) por cada regla para que el notebook falle si alguna se rompe"
            ),
            "expectedOutput": "16.035 siniestros únicos, de los cuales 166 van a cuarentena (101 con cierre imposible más 66 sin póliza, con una fila en ambos) y 15.869 quedan en plata. Por estado: Pagado 9.979, Rechazado 3.310, En revisión 1.461 y Cerrado sin pago 1.119. Por ramo: Salud 7.660, Autos 4.843, Hogar 2.244 y Vida 1.122.",
            "tips": [
                "Guardar la cuarentena es lo que distingue una limpieza de un descarte: el equipo dueño del sistema de origen puede corregir esos datos.",
                "Si plata no queda en 15.869, comparen primero el conteo de la cuarentena (166) y después busquen id_siniestro repetidos.",
            ],
            "warningNote": None,
        },
        {
            "id": "bi-4",
            "title": "De plata a oro: agregaciones",
            "tool": "Genie Code",
            "minutes": 8,
            "description": "Construyan las tablas que consumen los analistas: ya agregadas, con nombres de negocio y listas para un dashboard o para Genie.",
            "prompt": (
                "A partir de taller_genie.plata.siniestros crea tres tablas Delta en taller_genie.oro:\n\n"
                "1. siniestros_mensual: una fila por mes de fecha_reporte, ramo y ciudad, con numero_siniestros, monto_reclamado_cop, monto_pagado_cop, siniestros_pagados, siniestros_rechazados y dias_promedio_resolucion (de fecha_reporte a fecha_cierre)\n"
                "2. desempeno_por_ramo: una fila por ramo y tipo_siniestro, con numero_siniestros, monto_reclamado_promedio, monto_pagado_promedio, tasa_pago (pagados sobre los que ya tienen decisión: Pagado, Rechazado y Cerrado sin pago) y dias_promedio_resolucion\n"
                "3. alertas_antifraude: una fila por ciudad con los siniestros con marca_antifraude verdadera, su porcentaje sobre el total de la ciudad y el monto reclamado\n"
                "Escribe cada tabla con CREATE OR REPLACE TABLE y comentarios de tabla y de columna, y comprueba que la suma de numero_siniestros de siniestros_mensual sea igual al total de plata"
            ),
            "expectedOutput": "Tres tablas en `taller_genie.oro`. La suma de numero_siniestros de siniestros_mensual es 15.869. La tasa de pago de toda la plata, sobre los siniestros con decisión, es 69,3%. El monto pagado total es $52.918.373.000 y el reclamado $101.900.111.000.",
            "tips": [
                "Definan tasa_pago una sola vez y úsenla igual en todas las tablas. Es la misma discusión del paso de metric views.",
                "Los siniestros En revisión no tienen monto pagado ni días de resolución: no entran en esos promedios.",
            ],
            "warningNote": None,
        },
        {
            "id": "bi-5",
            "title": "Metric views: una definición para todos",
            "tool": "Genie Code",
            "minutes": 8,
            "description": "Una metric view guarda la definición de cada medida en Unity Catalog. Así, un dashboard, un notebook y Genie One calculan lo mismo.",
            "prompt": (
                "Crea una metric view taller_genie.oro.mv_siniestros sobre taller_genie.plata.siniestros con YAML:\n\n"
                "Dimensiones: ramo, tipo_siniestro, ciudad, canal_reporte, estado, mes_reporte (mes de fecha_reporte) y sistema_origen\n"
                "Medidas:\n"
                "- siniestros: conteo de id_siniestro\n"
                "- monto_reclamado: suma de monto_reclamado\n"
                "- monto_pagado: suma de monto_pagado\n"
                "- tasa_pago: siniestros Pagados dividido entre los que ya tienen decisión (Pagado, Rechazado y Cerrado sin pago)\n"
                "- ticket_pagado_promedio: monto pagado dividido entre los siniestros Pagados\n"
                "- dias_resolucion_promedio: promedio de días entre fecha_reporte y fecha_cierre\n"
                "Después escribe cuatro consultas con MEASURE() que usen distintas dimensiones y muéstrame los resultados"
            ),
            "expectedOutput": "Una metric view con seis medidas. MEASURE(siniestros) da 15.869 sin filtros y MEASURE(tasa_pago) da 69,3%. Por ramo, Salud tiene el mayor número de siniestros (7.660).",
            "tips": [
                "Con la medida en la metric view, cualquier agrupación da una tasa de pago correcta. En una tabla agregada, promediar tasas de varios grupos da un resultado incorrecto.",
                "Si MEASURE() falla, revisen que el cómputo sea serverless o un SQL warehouse reciente.",
            ],
            "warningNote": None,
        },
        {
            "id": "bi-6",
            "title": "Documentación: comentarios y páginas de wiki",
            "tool": "Genie Code",
            "minutes": 7,
            "description": "Lo que construyeron solo vale si otras personas lo encuentran y lo entienden. Genie One y los dashboards leen los comentarios de Unity Catalog, y el equipo lee la wiki.",
            "prompt": (
                "Documenta todas las tablas y vistas de taller_genie.plata y taller_genie.oro:\n\n"
                "1. Agrega comentarios de tabla y de columna en Unity Catalog para cada tabla y vista, en español y pensados para que un analista de negocio entienda qué significa cada dato. Indica unidades (pesos colombianos), cómo se calcula cada medida y qué significa un valor nulo\n"
                "2. Etiqueta cada tabla con tags de Unity Catalog: capa (plata u oro), dominio (siniestros) y calidad (certificada o en revisión)\n"
                "3. Genera una página de wiki en Markdown por tabla, en una carpeta wiki/ de este proyecto, con: propósito, de dónde viene, columnas con su descripción, reglas de calidad aplicadas, un ejemplo de consulta y quién es el dueño\n"
                "4. Genera wiki/index.md con un listado de las páginas y un diagrama Mermaid del flujo bronce, plata y oro\n"
                "5. Genera wiki/glosario.md con las definiciones de tasa de pago, siniestro abierto, siniestro en cuarentena y reenvío"
            ),
            "expectedOutput": "Comentarios en todas las columnas de plata y oro, una página Markdown por tabla, un índice con un diagrama Mermaid del flujo y un glosario con la definición de tasa de pago como la de las metric views.",
            "tips": [
                "**Ejercicio.** Elijan una página y revisen si un analista nuevo podría usar la tabla sin preguntarle a nadie. Anoten lo que falta.",
                "Estos comentarios son los que lee el track 3: cuanto mejor los escriban, mejor responden Genie One y los dashboards.",
            ],
            "warningNote": None,
        },
        {
            "id": "bi-7",
            "title": "Un pipeline declarativo con expectativas de calidad",
            "tool": "Genie Code",
            "minutes": 8,
            "bonus": True,
            "description": "Lo que hicieron en notebooks se convierte en un pipeline que se programa y vigila solo. Las expectativas sustituyen a los assert.",
            "prompt": (
                "Crea un pipeline de Lakeflow Spark Declarative Pipelines con archivos SQL que lleve los datos de taller_genie.bronce.siniestros_raw (todas las columnas son texto) a una capa plata limpia y a una capa oro:\n\n"
                "1. Una tabla streaming o materialized view de bronce que lea taller_genie.bronce.siniestros_raw\n"
                "2. Una tabla plata con esta limpieza: trim en todas las columnas; ramo, estado y ciudad en su forma canónica con tildes (por ejemplo En revisión, Bogotá); fecha_ocurrencia, fecha_reporte, fecha_cierre y fecha_carga a DATE (formatos yyyy-MM-dd, dd/MM/yyyy y dd-MMM-yyyy con el mes abreviado en español); monto_reclamado y monto_pagado a BIGINT (formatos 1234000, $ 1.234.000 y $1.234.000,00, y los textos -, N/A y NULL son nulos); marca_antifraude a booleano; poliza_id en mayúscula y sin espacios; y deduplicación por id_siniestro conservando la fila con fecha_carga más reciente\n"
                "3. Expectativas de calidad con CONSTRAINT ... EXPECT: poliza_id distinto de SIN-POLIZA con ON VIOLATION DROP ROW, y fecha_cierre mayor o igual a fecha_ocurrencia con ON VIOLATION DROP ROW. Agrega también una expectativa que solo registre (sin descartar) si monto_reclamado es nulo\n"
                "4. Una tabla oro con siniestros por ramo y mes\n"
                "5. Muéstrame la estructura de carpetas del pipeline y cómo ejecutarlo desde el editor de pipelines"
            ),
            "expectedOutput": "Archivos SQL del pipeline y un grafo con bronce, plata y oro. En la plata, el panel de calidad muestra 66 filas descartadas por poliza_id y 101 por fechas, con una fila en ambas, y 173 registros con monto_reclamado nulo marcados sin descartar.",
            "tips": [
                "Pueden probar el pipeline en modo de desarrollo para iterar rápido. En producción se programa como un job.",
            ],
            "warningNote": None,
        },
        {
            "id": "bi-8",
            "title": "Programar el flujo como un Job",
            "tool": "Genie Code",
            "minutes": 6,
            "bonus": True,
            "description": "El último paso es que corra solo. Pídanle a Genie Code la definición del job.",
            "prompt": (
                "Genera la definición de un Lakeflow Job con Declarative Automation Bundles (databricks.yml) para el flujo bronce, plata y oro de taller_genie.\n\n"
                "Crea el databricks.yml y un notebook por tarea, con tres tareas encadenadas:\n"
                "1. Limpieza de taller_genie.bronce.siniestros_raw hacia taller_genie.plata.siniestros: normaliza textos, tipa fechas y montos, deduplica por id_siniestro y envía a taller_genie.plata.siniestros_cuarentena las filas con poliza_id SIN-POLIZA o con fecha_cierre anterior a fecha_ocurrencia\n"
                "2. Construcción de taller_genie.oro.siniestros_mensual a partir de plata\n"
                "3. Validación que falle si el conteo de plata es distinto de la suma de numero_siniestros de siniestros_mensual\n\n"
                "El job debe usar cómputo serverless, ejecución diaria a las 6:00 de Bogotá y una alerta por correo si falla. Explícame cómo validarlo y desplegarlo con el CLI de Databricks"
            ),
            "expectedOutput": "Un `databricks.yml` con un job de tres tareas encadenadas y un horario. Con `databricks bundle validate` pasa sin errores.",
            "tips": [
                "**Ejercicio final.** En grupos de dos: ¿qué tabla de su trabajo pasaría por este mismo camino? ¿Quién sería su dueño y qué comentarios necesitaría?",
            ],
            "warningNote": None,
        },
    ],
    "faq": [
        {"question": "Genie Code no encuentra la tabla cruda", "answer": "Escriban la ruta completa en el prompt, `taller_genie.bronce.siniestros_raw`, y verifiquen en Catalog que el esquema existe."},
        {"question": "Mis conteos no coinciden con los de la guía", "answer": "Casi siempre hay una conversión que dejó nulos o una regla de cuarentena distinta. Pídanle a Genie Code que muestre las filas que cambiaron entre el paso anterior y este, y comparen con la lista del perfil."},
        {"question": "Un formato de fecha o de monto no se convierte", "answer": "Pidan a Genie Code las filas donde la conversión da nulo y el texto original. Los tres formatos de fecha y de monto están descritos en el prompt del paso 2."},
        {"question": "Genie Code se equivocó en el código", "answer": "Peguen el error en el chat del asistente y pídanle que lo corrija. Es la forma normal de trabajar con él."},
    ],
}
