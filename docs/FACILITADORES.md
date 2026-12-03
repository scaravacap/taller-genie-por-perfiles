# Notas para quien facilita

## Antes de la sesión (30 minutos, con la misma cuenta de los participantes)

1. Clonen el repositorio en un Git folder y ejecuten los tres notebooks de `notebooks/`. Cada uno termina con líneas `OK`. Si algún conteo no coincide con la tabla de abajo, no sigan: el taller depende de que todos vean los mismos números.
2. En Genie Code, peguen el prompt del paso 1 de los tracks 1 y 2 y verifiquen que el asistente encuentra las tablas.
3. En Genie One, hagan la pregunta del paso 2 del track 3 y confirmen que ve el esquema `negocio`.
4. Habiliten Gmail y Google Drive en Customizations de Genie One con una cuenta de prueba y ejecuten la skill del paso 5 del track 3.
5. Si van a usar workspaces compartidos, definan el catálogo de cada participante (`taller_genie_<nombre>`) y avisen que lo escriban en la app.
6. Verifiquen qué está disponible en su workspace: metric views, pipelines declarativos, AI Functions y Model Serving. Los pasos afectados son el 5 y el 7 del track 2, el 7 y el 8 del track 1, y los conectores del track 3. Cada uno tiene una alternativa descrita.

## Distribución del tiempo

Cada track tiene 70 minutos, con pasos opcionales marcados al final para quien termine antes.

| Bloque | Minutos |
|---|---|
| Presentación de los tres caminos y reparto de perfiles | 5 |
| Trabajo guiado en cada track | 60 |
| Cierre en grupo: qué se llevan y qué falta | 5 |

Con tres facilitadores, uno por track, cada grupo avanza a su ritmo. Con uno solo, arranquen el track 3, que es el más autónomo, y atiendan primero a los tracks 1 y 2.

## Cifras de referencia

Todas salen del generador (`python tools/cifras.py`) y son idénticas en cualquier workspace. Las métricas de modelos son rangos, porque dependen del código que escriba Genie Code.

### Track 1. Esquema `ciencia_datos`

| Qué | Valor |
|---|---|
| Filas | polizas 14.000, siniestros 16.035, recaudo_diario 25.560, clientes 9.000, productos 22, sucursales 48 |
| Pólizas con `cancelada_12m` | 8.266 etiquetadas y 5.734 sin etiqueta |
| Tasa de cancelación en las etiquetadas | 16,0% |
| Fraude confirmado | 3,76% de los siniestros cerrados |
| Modelo de cancelación (split por fecha) | AUC-ROC de 0,68 a 0,78 |
| Modelo de fraude | AUC-ROC de 0,80 a 0,88 y AUC-PR de 0,5 a 0,65 |
| Pronóstico Antioquia Autos (30 días de prueba) | R² de 0,80 a 0,92 y MAPE de 6% a 12% |
| Pronóstico por región y ramo (24 series) | MAPE de 7% a 14% y R² de 0,6 a 0,9 |

**Fugas de datos sembradas a propósito.** En cancelación, `estado` y `fecha_cancelacion` revelan la etiqueta. En fraude, `estado`, `monto_pagado_cop`, `dias_resolucion` y `fecha_cierre` se conocen después del reporte. Un AUC de 0,95 o más en cualquiera de los dos modelos indica que el participante usó alguna de ellas.

### Track 2. Esquema `bronce`

La tabla `bronce.siniestros_raw` tiene 16.754 filas, 17 columnas de texto y 3 sistemas de origen.

| Problema sembrado | Cantidad |
|---|---|
| Variantes de `ramo`, `estado` y `ciudad` (mayúsculas, espacios, tildes) | 16, 16 y 78 valores, que son 4, 4 y 24 al normalizar |
| Fechas en tres formatos (`yyyy-MM-dd`, `dd/MM/yyyy`, `dd-MMM-yyyy` en español) | todas las columnas de fecha |
| Montos en tres formatos (`1234000`, `$ 1.234.000`, `$1.234.000,00`) y nulos como `-`, `N/A`, `NULL` | monto_reclamado y monto_pagado |
| `marca_antifraude` con seis valores (N, false, 0, S, true, 1) | 2 valores reales |
| `poliza_id` igual a `SIN-POLIZA` | 66 siniestros |
| `fecha_cierre` anterior a `fecha_ocurrencia` | 101 siniestros |
| Filas duplicadas exactas | 379 |
| Reenvíos del mismo siniestro con otra `fecha_carga` | 340 |
| `poliza_id` en minúscula | varias filas, solo de forma |

Resultado esperado en plata: **16.035** siniestros únicos, **166** en cuarentena y **15.869** válidos (Pagado 9.979, Rechazado 3.310, En revisión 1.461, Cerrado sin pago 1.119; Salud 7.660, Autos 4.843, Hogar 2.244, Vida 1.122).

En oro: tasa de pago 69,3% sobre los siniestros con decisión, monto pagado total $52.918.373.000 y monto reclamado total $101.900.111.000 (173 filas sin monto reclamado, 1.461 sin monto pagado por estar En revisión).

### Track 3. Esquema `negocio`

| Pregunta | Respuesta esperada |
|---|---|
| Pólizas y prima promedio por ramo | Autos 4.213 y $1.783.003, Hogar 2.493 y $920.241, Salud 4.224 y $3.147.631, Vida 3.070 y $944.519 |
| Cancelación por canal | Digital 23,9%, Línea telefónica 17,2%, Aliado 11,3%, Bancaseguros 9,5%, Asesor 6,2% (12,5% en total) |
| Siniestros por estado | Pagado 10.089, Rechazado 3.352, En revisión 1.465, Cerrado sin pago 1.129 |
| Días de resolución por ramo | Vida 33,8, Autos 22,6, Hogar 16,3, Salud 5,0 |
| Días de resolución por región | Caribe 17,1, Bogotá y Cundinamarca 14,9, Santander 13,9, Valle del Cauca 13,1, Eje Cafetero 12,9, Antioquia 12,1 |
| Costo por póliza vendida por canal | WhatsApp $117.567, Correo $208.250, SMS $212.190, Línea telefónica $281.836, Alianza $377.274, Redes sociales $525.678 |
| Aprobación de cursos por modalidad | Presencial 93,3%, Híbrido 86,8%, Virtual 77,9% (3.290 finalizados) |
| Ventas por asesor certificado frente a no certificado | 16,77 contra 8,71 pólizas |
| Asesores que no aprobaron algún curso | 318 (248 si se cuenta una sola escritura de No aprobado) |
| Tasa de pago de siniestros | 69,2% sobre decididos, 75,1% sobre pagados más rechazados, 62,9% sobre todos |
| Marca antifraude | 548 Sí, 14.022 No, 1.465 sin marca (En revisión) |

**Trampas de validación sembradas.** `capacitaciones.resultado` trae "No aprobado" y "No Aprobado". La tasa de pago admite tres definiciones. El promedio de ventas por asesor cambia si no se cuentan los asesores sin ventas. `monto_pagado_cop` tiene nulos en los siniestros En revisión.

## Qué puede salir distinto

Genie Code y Genie One son modelos de lenguaje: no responden igual dos veces. Si una cifra no coincide, la pregunta útil para el grupo es qué definición usó. Esa discusión es parte del taller.

Las funciones de interfaz (conectores, skills, tareas programadas, metric views, pipelines) cambian con las versiones de Databricks. Verifiquen los pasos 5 y 6 del track 3 y los pasos 5, 7 y 8 del track 2 en su workspace antes de la sesión.

## Después de la sesión

Pidan a cada participante que anote una tabla de su trabajo que pasaría por el mismo camino y quién sería su dueño. Esa lista es el insumo para el siguiente taller.
