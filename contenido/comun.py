"""Contenido común a los tres tracks: portada, preparación y preguntas generales."""

REPO_URL = "https://github.com/scaravacap/taller-genie-por-perfiles"

APP = {
    "title": "Taller Genie por perfiles",
    "subtitle": "Tres caminos, una misma aseguradora de práctica",
    "intro": (
        "Elijan el camino que corresponde a su trabajo. Los tres usan datos sintéticos de una aseguradora ficticia, "
        "así que pueden experimentar sin riesgo. Cada paso trae el prompt listo para copiar y el resultado esperado, "
        "para que sepan si van bien."
    ),
    "repoUrl": REPO_URL,
    "preparacion": [
        {
            "titulo": "Su propia cuenta de Databricks Free Edition",
            "texto": "Cada participante trabaja en su workspace gratuito: `databricks.com/learn/free-edition`. Los datos del taller se crean en el catálogo `taller_genie`.",
        },
        {
            "titulo": "Un Git folder con el repositorio",
            "texto": "En el workspace, **Workspace > Create > Git folder** y peguen la URL del repositorio. Ahí están los tres notebooks que crean los datos.",
        },
        {
            "titulo": "Cómputo serverless",
            "texto": "Los notebooks de inicialización corren en cómputo serverless y tardan cerca de 1 minuto.",
        },
    ],
    "faq": [
        {
            "question": "¿Los datos son reales?",
            "answer": "No. Son 100% sintéticos y deterministas: una aseguradora ficticia con ramos Vida, Salud, Autos y Hogar. Todos obtienen los mismos números, por eso cada paso indica el resultado esperado.",
        },
        {
            "question": "¿Puedo ejecutar el notebook de datos más de una vez?",
            "answer": "Sí. Recrea las tablas desde cero cada vez.",
        },
        {
            "question": "Genie respondió distinto a la guía, ¿hice algo mal?",
            "answer": "Los modelos de lenguaje no responden igual dos veces. Si la cifra difiere, pidan a Genie que explique cómo la calculó y comparen la definición con la de la guía.",
        },
        {
            "question": "¿Puedo hacer los tres tracks?",
            "answer": "Sí. Los tres comparten el mismo mundo de datos, así que lo que descubran en uno les sirve para entender los otros.",
        },
    ],
}
