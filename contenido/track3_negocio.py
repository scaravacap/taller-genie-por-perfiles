"""Track 3. Analista de Negocio. Herramienta: Genie One."""

TRACK = {
    "id": "analista-negocio",
    "numero": 3,
    "title": "Analista de Negocio",
    "subtitle": "Pregúntenle a sus datos en lenguaje natural con Genie One",
    "description": (
        "Ustedes consumen datos, no los construyen. Con Genie One exploran las tablas, hacen preguntas de Comercial, "
        "Siniestros, Mercadeo y Talento Humano, validan las respuestas, le enseñan a Genie cómo habla su equipo "
        "con memoria y skills, y programan un resumen que llega solo."
    ),
    "icon": "💬",
    "color": "#0E7C86",
    "herramienta": "Genie One",
    "notebook": "notebooks/03_inicializar_track3_negocio.py",
    "esquemas": ["negocio"],
    "estimatedMinutes": 70,
    "participantCount": 0,
    "steps": [
        {
            "id": "neg-0",
            "title": "Preparen sus datos",
            "tool": "Notebook",
            "minutes": 5,
            "description": (
                "Creen las siete tablas del esquema `negocio` con un notebook. No tienen que escribir código: "
                "solo lo ejecutan.\n\n"
                "1. En el menú lateral, **Workspace > Create > Git folder**, con la URL del repositorio del taller.\n"
                "2. Abran `notebooks/03_inicializar_track3_negocio`.\n"
                "3. Conecten el cómputo **Serverless** (arriba a la derecha) y pulsen **Run all**. Tarda 1 minuto.\n"
                "4. La última parte imprime siete líneas `OK`. Si alguna dice `ERROR`, ejecuten el notebook completo otra vez: es seguro repetirlo."
            ),
            "prompt": None,
            "expectedOutput": "Siete tablas en `{catalogo}.negocio`: polizas (14.000 filas), siniestros (16.035), campanas_mercadeo (150), asesores (420), capacitaciones (4.336), productos (22) y sucursales (48).",
            "tips": [
                "Si comparten workspace con otras personas, cambien el widget `catalogo` por uno propio, por ejemplo `taller_genie_sunombre`, y escriban el mismo nombre en el campo Catálogo de esta app.",
                "Si no pueden crear catálogos, usen uno donde tengan permiso de crear esquemas y escriban su nombre en el widget.",
            ],
            "warningNote": None,
        },
        {
            "id": "neg-1",
            "title": "Exploren los datos antes de preguntar",
            "tool": "Genie One",
            "minutes": 8,
            "description": (
                "Antes de preguntar, miren qué hay.\n\n"
                "1. Abran **Genie One** en el menú lateral y entren a **Explorar datos** (Discover, según su versión). Busquen `negocio`.\n"
                "2. Abran la tabla `siniestros` y revisen la pestaña **Columns**. Cada columna tiene un comentario en español que Genie usa para interpretar los valores.\n"
                "3. Lean tres comentarios: `estado` y `monto_pagado_cop` de `siniestros`, y `asesor_id` de `polizas`.\n\n"
                "Después le piden a Genie que les explique el esquema, con el prompt de abajo."
            ),
            "prompt": "Cuéntame qué tablas hay en el esquema {catalogo}.negocio, qué contiene cada una y cómo se relacionan entre sí. Dame una tabla con el nombre, qué representa una fila y las llaves para unirla con las demás.",
            "expectedOutput": "Siete tablas. Las llaves principales son poliza_id (polizas y siniestros), asesor_id (polizas, asesores y capacitaciones), producto_id y sucursal_id. campanas_mercadeo no se une con ninguna: es una tabla independiente.",
            "tips": [
                "**Ejercicio 1.** Elijan dos columnas que les sirvan para un informe de su área y anótenlas. Las comparamos entre todos.",
                "Si Genie no encuentra el esquema, agreguen al final de la pregunta: *Usa las tablas de {catalogo}.negocio*.",
            ],
            "warningNote": None,
        },
        {
            "id": "neg-2",
            "title": "Siete preguntas para arrancar",
            "tool": "Genie One",
            "minutes": 15,
            "description": (
                "Elijan al menos cuatro, una de cada área, y hagan las demás si les sobra tiempo. Copien cada pregunta, lean la respuesta y lean también la sección donde Genie explica cómo contó.\n\n"
                "Los números de **Esperado** salen del notebook, que es determinista: si hicieron lo mismo, ven lo mismo."
            ),
            "prompt": None,
            "prompts": [
                {
                    "etiqueta": "Comercial 1",
                    "texto": "¿Cuántas pólizas se vendieron por ramo y cuál es la prima anual promedio de cada ramo? Muéstrame una tabla.",
                    "esperado": "Autos 4.213 pólizas con prima promedio de $1.783.003. Hogar 2.493 y $920.241. Salud 4.224 y $3.147.631. Vida 3.070 y $944.519. Total 14.000.",
                },
                {
                    "etiqueta": "Comercial 2",
                    "texto": "¿Qué canal de venta tiene el mayor porcentaje de pólizas canceladas? Muéstrame el porcentaje de cada canal.",
                    "esperado": "Digital 23,9%, Línea telefónica 17,2%, Aliado 11,3%, Bancaseguros 9,5% y Asesor 6,2%. En total se canceló el 12,5% de las pólizas.",
                },
                {
                    "etiqueta": "Siniestros 1",
                    "texto": "¿Cuántos siniestros hay por estado y cuál es el tiempo promedio de resolución en días por ramo?",
                    "esperado": "Pagado 10.089, Rechazado 3.352, En revisión 1.465 y Cerrado sin pago 1.129. Días promedio: Vida 33,8, Autos 22,6, Hogar 16,3 y Salud 5,0. Los siniestros En revisión no tienen días de resolución.",
                },
                {
                    "etiqueta": "Siniestros 2",
                    "texto": "¿En qué región se demoran más en resolver los siniestros? Muéstrame el promedio de días de cada región.",
                    "esperado": "Caribe 17,1 días, Bogotá y Cundinamarca 14,9, Santander 13,9, Valle del Cauca 13,1, Eje Cafetero 12,9 y Antioquia 12,1. La región sale de unir polizas, siniestros y sucursales.",
                },
                {
                    "etiqueta": "Mercadeo",
                    "texto": "¿Qué canal de campaña tiene el menor costo por póliza vendida? Calcula la inversión total dividida entre las pólizas vendidas de cada canal.",
                    "esperado": "WhatsApp $117.567, Correo electrónico $208.250, SMS $212.190, Línea telefónica $281.836, Alianza $377.274 y Redes sociales $525.678.",
                },
                {
                    "etiqueta": "Talento Humano",
                    "texto": "¿Cuál es el porcentaje de aprobación de los cursos por modalidad, sobre los cursos finalizados?",
                    "esperado": "Presencial 93,3%, Híbrido 86,8% y Virtual 77,9%, sobre 3.290 cursos finalizados.",
                },
                {
                    "etiqueta": "Cruce de áreas",
                    "texto": "¿Los asesores certificados en ventas consultivas venden más pólizas que los no certificados? Dame el promedio de pólizas vendidas por asesor, contando también a los asesores que no vendieron ninguna.",
                    "esperado": "Los 191 asesores certificados venden 16,77 pólizas en promedio y los 229 no certificados 8,71. Si Genie no cuenta a los asesores sin ventas, los promedios suben y la diferencia cambia.",
                },
            ],
            "expectedOutput": None,
            "tips": [
                "Si no tienen una pregunta a la mano, traigan una real de su trabajo y háganla sin indicar la tabla.",
                "Cuatro técnicas que funcionan con cualquier pregunta: estructúrenla en partes (qué quieren saber, a quiénes aplica y cómo la quieren ver), itérenla con pedidos cortos (\"ahora solo 2026\", \"muéstralo en barras\"), corríjanla con la respuesta misma (\"eso cuenta pólizas, quiero clientes\") y pídanle que explique cómo contó.",
                "Una pregunta vaga y una específica, para comparar. Vaga: *Dame los siniestros*. Específica: *¿Cuántos siniestros de Autos se pagaron en 2026 y cuál fue el monto pagado promedio, por tipo de siniestro?*",
            ],
            "warningNote": None,
        },
        {
            "id": "neg-3",
            "title": "Validen una respuesta antes de usarla",
            "tool": "Genie One",
            "minutes": 8,
            "description": (
                "Una respuesta rápida puede ser incorrecta. Antes de usar un número, lean cómo se contó, revisen si cuenta filas o personas, "
                "revisen los valores especiales y contrasten con una cifra que ya conozcan.\n\n"
                "**Ejercicio 2.** Hagan la primera pregunta. Si Genie cuenta una sola de las escrituras del resultado, responde 248 y la cifra correcta es **318**. Encuentren si les pasó con los pasos de abajo."
            ),
            "prompt": None,
            "prompts": [
                {
                    "etiqueta": "Pregunta",
                    "texto": "¿Cuántos asesores no aprobaron alguno de sus cursos?",
                    "esperado": "318 asesores. Si Genie filtra solo una de las dos escrituras del resultado, obtiene 248 o 161.",
                },
                {
                    "etiqueta": "Paso 1",
                    "texto": "¿Qué valores distintos tiene el campo resultado de capacitaciones y cuántas matrículas tiene cada uno?",
                    "esperado": "Aparecen Aprobado, No aprobado y No Aprobado. Las dos últimas son el mismo resultado escrito de dos formas.",
                },
                {
                    "etiqueta": "Paso 2",
                    "texto": "Cuenta No aprobado y No Aprobado como el mismo valor y vuelve a calcular cuántos asesores no aprobaron alguno de sus cursos.",
                    "esperado": "318 asesores.",
                },
                {
                    "etiqueta": "Ejercicio 3",
                    "texto": "¿Cuál es la tasa de pago de los siniestros?",
                    "esperado": "Hay tres respuestas defendibles: 69,2% (pagados sobre los que ya tienen decisión: Pagado, Rechazado y Cerrado sin pago), 75,1% (pagados sobre pagados más rechazados) y 62,9% (pagados sobre todos, incluidos los que están En revisión). Pidan a Genie que diga cuál usó.",
                },
            ],
            "expectedOutput": None,
            "tips": [
                "Si en el ejercicio 2 Genie filtró por una sola escritura, dejó fuera a 70 asesores (248 contra 318). Las formas en que un dato real llega sucio se encuentran leyendo cómo se contó.",
                "El ejercicio 3 no tiene una respuesta única. Decidan entre todos qué definición usa su equipo y úsenla en el paso siguiente.",
            ],
            "warningNote": None,
        },
        {
            "id": "neg-4",
            "title": "Memoria: enséñenle cómo habla su equipo",
            "tool": "Genie One",
            "minutes": 7,
            "description": (
                "Genie One puede guardar datos que ustedes le piden recordar y usarlos en conversaciones futuras. Las memorias son privadas, de cada persona. "
                "Cada respuesta cita la memoria que usó, y con el pulgar arriba o abajo le dicen si les sirvió. Si una memoria quedó vieja, piden actualizarla o borrarla en el mismo chat.\n\n"
                "Díganle la definición que acordaron en el paso anterior y repitan la pregunta del ejercicio 3 sin explicar nada."
            ),
            "prompt": None,
            "prompts": [
                {
                    "etiqueta": "Memoria 1",
                    "texto": "Recuerda que cuando digo \"tasa de pago\" me refiero a los siniestros Pagados sobre los siniestros con decisión (Pagado, Rechazado y Cerrado sin pago), sin contar los que están En revisión. Recuerda también que \"No aprobado\" y \"No Aprobado\" significan lo mismo.",
                    "esperado": "Genie confirma que guardó la memoria.",
                },
                {
                    "etiqueta": "Memoria 2",
                    "texto": "Recuerda que prefiero ver los montos en millones de pesos con un decimal y las tablas ordenadas de mayor a menor.",
                    "esperado": "Genie confirma que guardó la memoria.",
                },
                {
                    "etiqueta": "Prueba",
                    "texto": "¿Cuál es la tasa de pago de los siniestros por ramo?",
                    "esperado": "Genie usa la definición guardada, cita la memoria y entrega 69,2% en total. Los montos que muestre aparecen en millones.",
                },
            ],
            "expectedOutput": None,
            "tips": [
                "**Ejercicio 4.** Definan dos memorias propias: un término de su equipo y una forma preferida de ver los resultados. Repitan una pregunta anterior sin explicar nada y comparen.",
            ],
            "warningNote": None,
        },
        {
            "id": "neg-5",
            "title": "Skill: un informe en Google Docs enviado por Gmail",
            "tool": "Genie One",
            "minutes": 15,
            "description": (
                "Una skill es un conjunto de instrucciones, escritas en lenguaje natural, para una tarea que ustedes repiten. Genie la carga cuando su pedido la necesita, "
                "o ustedes la invocan escribiendo `/` y su nombre. Pueden tener hasta 50 skills activas.\n\n"
                "Esta skill usa dos **conectores**, integraciones MCP con otras aplicaciones: crea un Google Doc con el resultado de una consulta, lo comparte y envía el enlace por correo.\n\n"
                "1. Abran **Customizations**, pestaña **Connectors** (o el botón **+** del chat), habiliten **Gmail** y **Google Drive** y autoricen con su cuenta de Google. Cada uno aparece con una marca verde cuando queda conectado.\n"
                "2. Pídanle a Genie que cree la skill, con el primer prompt.\n"
                "3. Pruébenla con `/` usando el resultado de una pregunta anterior y su propio correo como destinatario."
            ),
            "prompt": None,
            "prompts": [
                {
                    "etiqueta": "Crear la skill",
                    "texto": "Crea un skill llamado informe-doc-correo que genere un Google Doc con resultados SQL, lo comparta con un destinatario y envíe el link del doc por Gmail. Inputs: título, email, contenido. Tools: google_file_create, gmail_send_email",
                    "esperado": "Genie crea la skill y la muestra en Customizations con sus instrucciones, que pueden editar en lenguaje natural.",
                },
                {
                    "etiqueta": "Probar la skill",
                    "texto": "/informe-doc-correo Toma la tasa de pago de los siniestros por ramo, con la definición que te pedí recordar, y envíala a mi correo con el título \"Tasa de pago por ramo\".",
                    "esperado": "Llega un correo con el enlace a un Google Doc que contiene la tabla de tasa de pago por ramo.",
                },
            ],
            "expectedOutput": None,
            "tips": [
                "**Ejercicio 5.** En grupos de dos, creen la skill, pruébenla con el resultado de una consulta del ejercicio anterior y ajústenla hasta que el documento y el correo lleguen como los usarían en su trabajo.",
                "Si no ven la opción de conectores, el administrador del workspace debe activarla. Si su cuenta de correo es corporativa de Microsoft, usen una cuenta personal de Gmail o sigan la demostración del facilitador.",
            ],
            "warningNote": "Los conectores dependen de la interfaz web y de que el administrador los haya activado. Pruébenlos antes de la sesión con la misma cuenta que van a usar.",
        },
        {
            "id": "neg-6",
            "title": "Tarea programada: el resumen que llega solo",
            "tool": "Genie One",
            "minutes": 8,
            "description": (
                "Una tarea programada ejecuta una pregunta a la hora que ustedes definan y publica el resultado en un chat.\n\n"
                "1. Descríbanla con el primer prompt. Genie puede preguntarles la hora o la zona horaria y crea la tarea. También pueden crearla a mano, con título, instrucciones y horario.\n"
                "2. Pruébenla con **Run now**, sin esperar al lunes. Cada corrida queda en un chat que pueden abrir.\n"
                "3. Creen una segunda tarea que use la skill del paso anterior y revisen el correo que les llega."
            ),
            "prompt": None,
            "prompts": [
                {
                    "etiqueta": "Tarea 1",
                    "texto": "Todos los lunes a las 8:00 envíame la tasa de pago de los siniestros por ramo, con la definición que te pedí recordar.",
                    "esperado": "Genie crea la tarea. Con Run now aparece un chat con la tabla de tasa de pago por ramo.",
                },
                {
                    "etiqueta": "Tarea 2",
                    "texto": "Todos los lunes a las 8:00 usa el skill informe-doc-correo para enviarme a mi correo un Google Doc con el porcentaje de pólizas canceladas por canal de venta.",
                    "esperado": "Con Run now llega un correo con el enlace al documento.",
                },
            ],
            "expectedOutput": None,
            "tips": [
                "Los datos del taller terminan el 30 de noviembre de 2026, por eso las preguntas de las tareas no dependen de la fecha de ejecución.",
            ],
            "warningNote": None,
        },
        {
            "id": "neg-7",
            "title": "Datos sensibles y sus propias preguntas",
            "tool": "Genie One",
            "minutes": 5,
            "bonus": True,
            "description": (
                "Genie One no abre datos nuevos: respeta los permisos de Unity Catalog de cada usuario. Si ustedes tienen acceso a una columna, Genie también responde sobre ella.\n\n"
                "La tabla `siniestros` trae `marca_antifraude`, un dato sensible. Hagan la pregunta de abajo y piensen quién de su equipo debería ver ese resultado."
            ),
            "prompt": "¿Cuántos siniestros tienen marca antifraude Sí, por canal de reporte y por ramo? Muéstrame una tabla.",
            "expectedOutput": "548 siniestros con marca antifraude Sí y 14.022 con No. Los 1.465 que están En revisión no tienen marca.",
            "tips": [
                "Si el equipo no necesita una columna sensible, se oculta con una vista o con una máscara de columna en Unity Catalog, y Genie la respeta de inmediato.",
                "Cierren con una pregunta real de su trabajo. Guarden como skill la que más repitan y anoten lo que no funcionó, para ajustar comentarios y definiciones.",
            ],
            "warningNote": None,
        },
    ],
    "faq": [
        {"question": "Genie One no encuentra mis tablas", "answer": "Agreguen al final de la pregunta: *Usa las tablas de {catalogo}.negocio*. Verifiquen en Catalog que el esquema existe y que ejecutaron el notebook completo."},
        {"question": "Genie respondió distinto a la cifra de la guía", "answer": "Genie no siempre responde igual. Pídanle que explique cómo contó y comparen la definición. Si usó otra definición razonable, esa diferencia es parte del ejercicio de validación."},
        {"question": "No veo Customizations ni los conectores", "answer": "El administrador del workspace debe activarlos. Mientras tanto, hagan el paso de memoria y de tareas y sigan la demostración del facilitador para la skill."},
        {"question": "La skill no se invoca con /", "answer": "Escriban `/` y esperen la lista. Si no aparece, revisen en Customizations que la skill quedó activa y que el nombre es exactamente el que le pidieron."},
        {"question": "Una tarea programada no corrió", "answer": "Ábranla y pulsen Run now. Cada corrida deja un chat con el resultado o con el error."},
    ],
}
