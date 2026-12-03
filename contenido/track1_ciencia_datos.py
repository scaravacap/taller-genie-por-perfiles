"""Track 1. Científico de Datos e Ingeniero de IA/ML. Herramienta: Genie Code."""

TRACK = {
    "id": "ciencia-datos-ia",
    "numero": 1,
    "title": "Científico de Datos e Ingeniero de IA/ML",
    "subtitle": "De la exploración al modelo registrado con Genie Code",
    "description": (
        "Ustedes construyen modelos. Con Genie Code exploran los datos de una aseguradora, entrenan un modelo de cancelación "
        "de pólizas y otro de fraude, pronostican el recaudo por región, escalan el entrenamiento a muchas series y "
        "aplican IA generativa al texto de los siniestros."
    ),
    "icon": "🧪",
    "color": "#7C3AED",
    "herramienta": "Genie Code",
    "notebook": "notebooks/01_inicializar_track1_ciencia_datos.py",
    "esquemas": ["ciencia_datos"],
    "estimatedMinutes": 70,
    "participantCount": 0,
    "steps": [
        {
            "id": "ds-0",
            "title": "Preparen sus datos",
            "tool": "Notebook",
            "minutes": 5,
            "description": (
                "Creen las seis tablas del esquema `ciencia_datos` con un notebook. No tienen que escribir código: solo lo ejecutan.\n\n"
                "1. En el menú lateral, **Workspace > Create > Git folder**, con la URL del repositorio del taller.\n"
                "2. Abran `notebooks/01_inicializar_track1_ciencia_datos`.\n"
                "3. Conecten el cómputo **Serverless** (arriba a la derecha) y pulsen **Run all**. Tarda 1 minuto.\n"
                "4. La última parte imprime seis líneas `OK`. Si alguna dice `ERROR`, ejecuten el notebook completo otra vez: es seguro repetirlo.\n"
                "5. Creen un notebook nuevo para el resto del track y abran **Genie Code** (el panel del asistente a la derecha, o `Cmd/Ctrl + I` en una celda)."
            ),
            "prompt": None,
            "expectedOutput": "Seis tablas en `taller_genie.ciencia_datos`: polizas (14.000 filas), siniestros (16.035), recaudo_diario (25.560), clientes (9.000), productos (22) y sucursales (48).",
            "tips": [
                "Los datos son sintéticos y deterministas: todos obtienen los mismos números, por eso la guía puede decirles qué esperar.",
            ],
            "warningNote": None,
        },
        {
            "id": "ds-1",
            "title": "Exploración inicial con Genie Code",
            "tool": "Genie Code",
            "minutes": 7,
            "description": "Pídanle a Genie Code un perfil de las tablas y una lectura de la serie de recaudo. La exploración que genera sirve para cualquier otra tabla: cambien el nombre y obtienen un perfil completo.",
            "prompt": (
                "Haz un análisis exploratorio de las tablas taller_genie.ciencia_datos.polizas, taller_genie.ciencia_datos.siniestros y taller_genie.ciencia_datos.recaudo_diario:\n\n"
                "1. Número de filas, nulos por columna y tipos de las tres tablas\n"
                "2. Tasa de cancelación (cancelada_12m) por ramo, canal_venta y forma_pago. Ten en cuenta que la etiqueta es nula en las pólizas cuya ventana de 12 meses no ha cerrado\n"
                "3. Distribución de monto_reclamado_cop por tipo_siniestro (boxplot, escala logarítmica)\n"
                "4. Porcentaje de siniestros con fraude_confirmado por ramo\n"
                "5. Recaudo diario total de Antioquia en Autos: serie de tiempo, y promedio por día de la semana y por día del mes\n"
                "6. Un resumen de 5 hallazgos que me servirían para modelar\n\n"
                "Usa Plotly y deja una celda de texto con las conclusiones."
            ),
            "expectedOutput": "Seis bloques con gráficos. Debe aparecer que cancelada_12m es nula en 5.734 pólizas (las etiquetadas son 8.266), una cancelación general de 16,0% sobre las etiquetadas, 3,76% de fraude confirmado sobre los siniestros ya cerrados, y que el recaudo cae en fin de semana y sube en los primeros días del mes.",
            "tips": [
                "Revisen que Genie Code haya excluido las pólizas sin etiqueta en el punto 2. Si no lo hizo, pídanle: *Excluye las pólizas con cancelada_12m nula*.",
                "Estos hallazgos definen las variables del paso siguiente.",
            ],
            "warningNote": None,
        },
        {
            "id": "ds-2",
            "title": "Variables para predecir la cancelación y cuidado con la fuga de datos",
            "tool": "Genie Code",
            "minutes": 8,
            "description": "Construyan la tabla de entrenamiento. Hay columnas que parecen buenas variables y no lo son, porque se conocen después de que la póliza se cancela.",
            "prompt": (
                "Quiero predecir cancelada_12m (1 si la póliza se canceló dentro de los 12 meses siguientes a su emisión). Crea una tabla de entrenamiento con PySpark a partir de taller_genie.ciencia_datos.polizas:\n\n"
                "1. Usa solo las pólizas con cancelada_12m no nula\n"
                "2. Une con clientes para traer canal_adquisicion\n"
                "3. Genera variables: ramo, canal_venta, forma_pago, region, descuento_pct, prima_anual_cop, edad, canal_adquisicion y mes de emisión\n"
                "4. Explícame qué columnas de polizas NO debo usar como variables porque se conocen después del evento (fuga de datos) y por qué\n"
                "5. Divide en entrenamiento y prueba por fecha_emision: las emitidas antes del 2025-01-01 para entrenar y el resto para probar. Muestra el tamaño de cada parte y la tasa de cancelación en cada una\n"
                "6. Guarda la tabla en taller_genie.ciencia_datos.entrenamiento_cancelacion"
            ),
            "expectedOutput": "8.266 pólizas etiquetadas. Genie Code debe señalar como fuga estado y fecha_cancelacion (y n_siniestros si se calculó con siniestros posteriores a la emisión). La tabla guardada tiene las variables sin esas columnas.",
            "tips": [
                "Una variable con AUC de 0,99 en la prueba casi siempre es una fuga. Si el modelo del paso siguiente llega a ese valor, regresen aquí.",
                "Dividir por fecha imita lo que pasa en producción: entrenar con el pasado y puntuar el futuro.",
            ],
            "warningNote": None,
        },
        {
            "id": "ds-3",
            "title": "Entrenar y registrar el modelo con MLflow",
            "tool": "Genie Code",
            "minutes": 10,
            "description": "Entrenen un clasificador, midan lo que importa en un problema desbalanceado y registren el modelo en Unity Catalog.",
            "prompt": (
                "Entrena un clasificador de cancelación con la tabla taller_genie.ciencia_datos.entrenamiento_cancelacion:\n\n"
                "1. Usa un pipeline de scikit-learn con codificación de las variables categóricas y HistGradientBoostingClassifier (o XGBoost si está disponible)\n"
                "2. Trabaja con MLflow: dentro de mlflow.start_run() registra parámetros, las métricas AUC-ROC y AUC-PR (average precision) en la prueba, el modelo con su firma (signature) y un ejemplo de entrada\n"
                "3. Compara contra una línea base que predice siempre la tasa promedio y dime cuánto mejora el AUC-PR\n"
                "4. Muestra la curva ROC, la curva precisión-recall y la importancia de variables (permutation importance, las 10 principales)\n"
                "5. Registra el modelo en Unity Catalog como taller_genie.ciencia_datos.modelo_cancelacion. Antes, verifica la versión de MLflow: si es anterior a 2.17, ejecuta %pip install -U mlflow y dbutils.library.restartPython() en la primera celda del notebook\n"
                "6. Dime qué porcentaje de las cancelaciones capturaría si el equipo de retención llama al 20% de pólizas con mayor probabilidad"
            ),
            "expectedOutput": "Entrenamiento con 3.702 pólizas y prueba con 4.564. AUC-ROC entre 0,68 y 0,78 en la prueba. El AUC-PR queda por encima de la tasa base (entre 0,30 y 0,40 contra 0,17) y el 20% de pólizas con mayor probabilidad captura entre 40% y 50% de las cancelaciones. Las variables más importantes son forma_pago, canal_venta, ramo y descuento_pct. Un modelo registrado con su versión 1 en Unity Catalog.",
            "tips": [
                "Con una tasa de cancelación de 16%, la exactitud (accuracy) engaña: predecir siempre \"no cancela\" ya da cerca de 84%. Por eso se mira AUC-PR y la captura en el 20% superior.",
                "En Free Edition, el registro en Unity Catalog falla con `AccessDenied` si la versión de MLflow es anterior a 2.17. El prompt ya pide actualizarla. Si aun así falla, ejecuten `%pip install -U mlflow` y `dbutils.library.restartPython()` en la primera celda y repitan el registro.",
                "Genie Code puede escribir el código con una variante diferente a la de este prompt. Si algo falla, peguen el error en el chat del asistente y pídanle que lo corrija.",
            ],
            "warningNote": None,
        },
        {
            "id": "ds-4",
            "title": "Pronóstico del recaudo",
            "tool": "Genie Code",
            "minutes": 10,
            "description": "Pronostiquen el recaudo diario de Antioquia en Autos para los últimos 30 días. La serie tiene fin de semana, inicios de mes, quincena, festivos de Colombia y tendencia.",
            "prompt": (
                "Pronostica el recaudo_cop diario de la región Antioquia en el ramo Autos usando taller_genie.ciencia_datos.recaudo_diario:\n\n"
                "1. Filtra Antioquia y Autos y ordena por fecha\n"
                "2. Genera variables: día de la semana, es_fin_de_semana, día del mes, es_inicio_de_mes (día 5 o menos), es_quincena (días 15 y 16), es_fin_de_mes (día 28 o más), mes, es_festivo_colombia (festivos oficiales de Colombia en 2024, 2025 y 2026), lag_7, lag_14, promedio móvil de 7 y de 28 días (calculados solo con datos anteriores) y un índice de tendencia\n"
                "3. Divide por tiempo: los últimos 30 días para prueba y todo lo anterior para entrenar\n"
                "4. Entrena un HistGradientBoostingRegressor y una línea base que repite el valor de hace 7 días\n"
                "5. Compara RMSE, MAE, MAPE y R² de los dos en la prueba y regístralos en MLflow\n"
                "6. Grafica real contra pronóstico en los 30 días de prueba"
            ),
            "expectedOutput": "Entrenamiento de unas 1.000 filas y prueba de 30. R² del modelo entre 0,80 y 0,92 y MAPE entre 6% y 12%, mejor que la línea base de repetir el valor de hace 7 días. Los fines de semana y los festivos son los puntos más difíciles.",
            "tips": [
                "Las variables lag_7 y de promedio móvil deben calcularse con ventanas que solo miren hacia atrás. Si usan datos del mismo día, el modelo se ve mejor de lo que es.",
                "Nunca mezclen filas al azar entre entrenamiento y prueba en una serie de tiempo.",
            ],
            "warningNote": None,
        },
        {
            "id": "ds-5",
            "title": "Una serie por región y ramo: applyInPandas",
            "tool": "Genie Code",
            "minutes": 8,
            "description": "En la vida real hay decenas de series. Con `applyInPandas`, Spark entrena un modelo por cada combinación de región y ramo en paralelo.",
            "prompt": (
                "Entrena un modelo de pronóstico por cada combinación de región y ramo de taller_genie.ciencia_datos.recaudo_diario usando groupBy(...).applyInPandas:\n\n"
                "1. Define una función que reciba un pandas DataFrame con una sola combinación, genere las variables de calendario (día de la semana, fin de semana, inicio de mes, quincena, fin de mes, mes, festivos de Colombia), lag_7, lag_14, promedios móviles de 7 y 28 días calculados solo con datos anteriores y un índice de tendencia, divida por tiempo (los últimos 30 días para prueba), entrene un HistGradientBoostingRegressor y devuelva region, ramo, filas_entrenamiento, rmse, mape y r2\n"
                "2. Aplícala sobre las 24 combinaciones y guarda el resultado en taller_genie.ciencia_datos.metricas_pronostico\n"
                "3. Muestra la tabla ordenada por MAPE y un gráfico de barras del R² por combinación\n"
                "4. Dime cuáles combinaciones son más difíciles de pronosticar y por qué"
            ),
            "expectedOutput": "Una tabla de 24 filas (6 regiones por 4 ramos), cada una con unas 1.000 filas de entrenamiento. El MAPE va de 7% a 14% y el R² de 0,6 a 0,9 según la combinación. El error no depende del volumen de la serie, depende del ruido de cada una, así que ordenen por MAPE y miren cuáles quedan arriba y cuáles abajo.",
            "tips": [
                "Cada grupo se entrena en un solo nodo, por eso la función debe leer solo el DataFrame que recibe.",
                "Si MLflow dentro de la función da problemas de permisos, registren solo las métricas en la tabla de salida.",
            ],
            "warningNote": None,
        },
        {
            "id": "ds-6",
            "title": "Detección de fraude con pocos positivos",
            "tool": "Genie Code",
            "minutes": 8,
            "description": "El fraude confirmado es el 3,8% de los siniestros cerrados. Con tan pocos positivos importan las variables que ustedes construyen y la métrica que escogen.",
            "prompt": (
                "Entrena un modelo para predecir fraude_confirmado en taller_genie.ciencia_datos.siniestros, usando solo siniestros con fraude_confirmado no nulo:\n\n"
                "1. Une con polizas por poliza_id y construye variables que se conocen al reportar el siniestro: dias_desde_emision (fecha_ocurrencia menos fecha_emision de la póliza), dias_hasta_reporte, razon_monto (monto_reclamado_cop dividido entre la mediana de su tipo_siniestro), ramo, tipo_siniestro, canal_reporte, canal_venta y region\n"
                "2. Excluye las columnas que se conocen después del reporte (estado, monto_pagado_cop, dias_resolucion, fecha_cierre) y explícame por qué\n"
                "3. Entrena un HistGradientBoostingClassifier con un split estratificado 75/25\n"
                "4. Reporta AUC-ROC, AUC-PR y la precisión y el recall si se revisa manualmente el 5% de siniestros con mayor puntaje\n"
                "5. Muestra la importancia de variables y regístralo todo en MLflow"
            ),
            "expectedOutput": "Entre 14.500 y 14.600 siniestros etiquetados y una tasa base de 3,76%. AUC-ROC entre 0,80 y 0,88 y AUC-PR de 0,5 a 0,65, muy por encima de la tasa base. Las variables más importantes son razon_monto, dias_desde_emision, dias_hasta_reporte y ramo (Autos).",
            "tips": [
                "Las pólizas que reclaman en sus primeros 45 días, con montos por encima del doble de la mediana de su tipo y con reportes tardíos, son las que más fraude tienen.",
                "Una revisión manual del 5% superior es una regla de negocio que el equipo de siniestros puede operar.",
            ],
            "warningNote": None,
        },
        {
            "id": "ds-7",
            "title": "IA generativa sobre el texto de los siniestros",
            "tool": "Genie Code",
            "minutes": 6,
            "bonus": True,
            "description": "La columna `descripcion` tiene el relato del siniestro en texto libre. Las AI Functions de Databricks lo clasifican y extraen datos sin entrenar un modelo.",
            "prompt": (
                "Con las AI Functions de Databricks SQL, en taller_genie.ciencia_datos.siniestros:\n\n"
                "1. Toma una muestra de 200 siniestros de Autos y usa ai_classify sobre descripcion con las categorías: choque, robo, daño por clima, falla mecánica, otro. Compara con tipo_siniestro y dime el porcentaje de coincidencia\n"
                "2. Usa ai_extract para sacar el lugar mencionado y si hubo lesionados\n"
                "3. Usa ai_summarize para resumir en una frase las descripciones de los 5 siniestros de mayor monto\n"
                "4. Dime cuánto cuesta aproximadamente ejecutarlo sobre toda la tabla"
            ),
            "expectedOutput": "Tres consultas SQL que usan ai_classify, ai_extract y ai_summarize, y una tabla con la coincidencia de la clasificación contra tipo_siniestro.",
            "tips": [
                "Limiten siempre las pruebas con `LIMIT` o una muestra antes de ejecutar sobre toda la tabla.",
            ],
            "warningNote": None,
        },
        {
            "id": "ds-8",
            "title": "Cierre: servir el modelo y qué se lleva cada uno",
            "tool": "Genie Code",
            "minutes": 8,
            "bonus": True,
            "description": "Pídanle a Genie Code el código para exponer el modelo de cancelación como un servicio y discutan en el grupo dónde lo usarían en su trabajo.",
            "prompt": (
                "Genera el código para desplegar el modelo taller_genie.ciencia_datos.modelo_cancelacion como un endpoint de Model Serving serverless con el SDK de Databricks:\n\n"
                "1. Asigna el alias Champion a la última versión del modelo\n"
                "2. Crea el endpoint con escala a cero\n"
                "3. Escribe una petición de prueba con una póliza realista (ramo Autos, canal Digital, pago Mensual, edad 27) y muestra la llamada con Python y con curl\n"
                "4. Dime qué monitoreo recomiendas para detectar que el modelo se degrada"
            ),
            "expectedOutput": "Código que asigna el alias, crea el endpoint y envía la petición. El endpoint tarda varios minutos en quedar listo.",
            "tips": [
                "**Ejercicio final.** En grupos de dos: ¿qué dato de su área sirve para un modelo como los de este track? ¿Quién usaría la predicción y qué haría con ella?",
                "En Free Edition el endpoint es de CPU y escala a cero, sin GPU. La primera petición tras un periodo sin uso puede tardar unos segundos mientras arranca.",
            ],
            "warningNote": "El primer despliegue de un endpoint tarda varios minutos. Mientras tanto, pasen al ejercicio final del grupo.",
        },
    ],
    "faq": [
        {"question": "Genie Code no encuentra mis tablas", "answer": "Escriban la ruta completa en el prompt, por ejemplo `taller_genie.ciencia_datos.polizas`, y verifiquen en Catalog que el esquema existe. "},
        {"question": "Mis métricas no coinciden con las de la guía", "answer": "Los rangos de la guía suponen el mismo split por fecha y las variables del prompt. Si Genie Code usó otro modelo o otras variables, el resultado cambia un poco. Fuera de los rangos casi siempre hay una fuga de datos o un split aleatorio en una serie de tiempo."},
        {"question": "Falla el registro del modelo en Unity Catalog", "answer": "Si el error menciona `AccessDenied` o `S3UploadFailedError`, la versión de MLflow es anterior a 2.17. Ejecuten `%pip install -U mlflow` y `dbutils.library.restartPython()` en la primera celda del notebook, `mlflow.set_registry_uri('databricks-uc')` y registren de nuevo."},
        {"question": "El cómputo serverless no tiene una librería", "answer": "Instálenla con `%pip install xgboost` en la primera celda, o pídanle a Genie Code que use scikit-learn."},
        {"question": "Genie Code se equivocó en el código", "answer": "Peguen el error en el chat del asistente y pídanle que lo corrija. Es la forma normal de trabajar con él."},
    ],
}
