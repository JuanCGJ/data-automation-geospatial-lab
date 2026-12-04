# Proyecto 14 — Capstone: Sistema de alerta temprana por deslizamientos en Manizales

> Estado: completado

*Plataforma de monitoreo y automatización de activos geoespaciales.*

## Objetivo
Integrar todo lo aprendido en un proyecto final: un sistema que, a partir de la lluvia acumulada y de la susceptibilidad del terreno de cada comuna, genera alertas de deslizamiento y verifica si las brigadas de emergencia cubren las comunas en alerta.

## Requisitos
- Proyectos 0 a 13 completados: Docker con PostgreSQL/PostGIS y n8n, QGIS, DBeaver y el entorno virtual de Python del Proyecto 13.
- Tablas de lectura: `monitoreo.comunas` (Proyecto 9) y `monitoreo.comunas_centroides` (Proyecto 13).
- Mapa Nacional de Susceptibilidad por Movimientos en Masa del SGC (`SuscMM_100k.tif`), guardado fuera del repo.

**Decisión de diseño:** el capstone usa un **esquema nuevo** en `gisdb` (`plataforma`) con tablas y workflows propios. Las tablas de los proyectos anteriores no se modifican; `monitoreo.comunas` y `monitoreo.comunas_centroides` se usan solo como lectura. Así los proyectos 8-13 siguen coincidiendo con su documentación, y el capstone se puede recrear o borrar de una vez sin afectar nada más.

**Escenario, datos y fuentes:** [`docs/escenario-y-fuentes.md`](docs/escenario-y-fuentes.md).

**Arquitectura:** [`docs/arquitectura.md`](docs/arquitectura.md).

**Tablas de la base de datos:** [`docs/tablas.md`](docs/tablas.md).

## Entregable
Repo completo + diagrama de arquitectura + video corto (1-2 min) mostrando el flujo funcionando de principio a fin.

## Conceptos
**Arquitectura de un pipeline geoespacial de punta a punta:** fuentes de datos (API, raster y un simulador) alimentan procesos de automatización (n8n y Python), que guardan y analizan los datos en una base espacial (PostGIS), la cual se visualiza en un cliente GIS (QGIS).

**Riesgo = detonante × condición del terreno:** la lluvia acumulada (indicador **A25**: lluvia de los últimos 25 días, umbral oficial de 200 mm en Manizales) es el detonante; la susceptibilidad del terreno define cuánta lluvia aguanta cada comuna. El umbral es inverso a la susceptibilidad: más frágil → menos lluvia para alertar.

**Raster y estadística zonal:** un raster es una cuadrícula de celdas con valores (aquí, clases de susceptibilidad). La estadística zonal resume las celdas que caen dentro de cada polígono (por ejemplo, la clase predominante por comuna) y convierte un dato raster en un atributo vectorial.

**Simulación de la fuente de datos:** para probar un pipeline sin dispositivos reales, un script genera datos realistas (posiciones de brigadas) y los envía igual que lo haría la fuente real.

**Enriquecimiento de datos:** combinar datos propios (comunas, brigadas) con una fuente externa (lluvia de Open-Meteo) para tomar decisiones que ninguna de las dos permite por separado.

**Análisis de cobertura:** determinar si un recurso (brigada) está a una distancia aceptable de una zona que lo necesita (`ST_DWithin`).

## Ejercicios
1. Definir el escenario del sistema de alerta: documentar el problema, los datos que se usarán, la regla de alerta y sus fuentes en `docs/escenario-y-fuentes.md`.
2. Diseñar el diagrama de arquitectura que muestre las fuentes de datos (Open-Meteo, raster del SGC y simulador de brigadas), los procesos (n8n y Python), la base de datos (PostGIS) y la visualización (QGIS), y cómo fluyen los datos entre ellos.
3. Calcular la susceptibilidad de cada comuna: recortar el raster del SGC a Manizales, aplicar estadística zonal en QGIS para obtener la clase predominante por comuna y compararla con las comunas que señala la literatura.
4. Crear el esquema `plataforma` en PostGIS con sus tablas (susceptibilidad y umbral por comuna, brigadas, posiciones, lluvia y alertas) y cargar la susceptibilidad calculada en el 14.3.
5. Construir el workflow de lluvia en n8n: consultar en Open-Meteo la lluvia diaria de los últimos 25 días en el punto interior de cada comuna, calcular el A25, guardarlo y registrar una alerta cuando supere el umbral de la comuna.
6. Programar en Python un simulador de brigadas: generar recorridos por la ciudad y enviar cada posición al webhook de n8n, como lo haría un GPS real.
7. Construir el workflow de posiciones en n8n: recibir cada posición por webhook, identificar con `ST_Contains` en qué comuna está la brigada y guardarla.
8. Detectar las comunas en alerta sin cobertura: identificar con `ST_DWithin` las comunas en alerta que no tienen ninguna brigada a menos de X km y registrarlas como alerta de cobertura.
9. Diseñar el mapa de monitoreo en QGIS: comunas por susceptibilidad y estado de alerta, posiciones de las brigadas y comunas sin cobertura.
10. Programar en Python un reporte automático que resuma por comuna la lluvia A25, las alertas generadas y la cobertura de brigadas.
11. Grabar un video corto (1-2 min) del sistema funcionando de principio a fin con los datos del día: workflow de lluvia, mapa, simulador de brigadas y reporte.
12. Consolidar en `docs/preguntas-de-aprendizaje.md` 2-3 preguntas clave por proyecto, con sus respuestas.

## Progreso (checklist)
- [x] **14.1** — Definir el escenario del sistema de alerta: documentar el problema, los datos que se usarán, la regla de alerta y sus fuentes en `docs/escenario-y-fuentes.md`. Evidencia: [escenario y fuentes](docs/escenario-y-fuentes.md)
- [x] **14.2** — Diseñar el diagrama de arquitectura que muestre las fuentes de datos (Open-Meteo, raster del SGC y simulador de brigadas), los procesos (n8n y Python), la base de datos (PostGIS) y la visualización (QGIS), y cómo fluyen los datos entre ellos. Evidencia: [arquitectura](docs/arquitectura.md), [hallazgos](evidence/hallazgos.md)
- [x] **14.3** — Calcular la susceptibilidad de cada comuna: recortar el raster del SGC a Manizales, aplicar estadística zonal en QGIS para obtener la clase predominante por comuna y compararla con las comunas que señala la literatura. Evidencia: [GeoPackage final](data/comunas_susceptibilidad_hist.gpkg), [hallazgos](evidence/hallazgos.md)
- [x] **14.4** — Crear el esquema `plataforma` en PostGIS con sus tablas (susceptibilidad y umbral por comuna, brigadas, posiciones, lluvia y alertas) y cargar la susceptibilidad calculada en el 14.3. Evidencia: [script](sql/plataforma.sql), [hallazgos](evidence/hallazgos.md)
- [x] **14.5** — Construir el workflow de lluvia en n8n: consultar en Open-Meteo la lluvia diaria de los últimos 25 días en el punto interior de cada comuna, calcular el A25, guardarlo y registrar una alerta cuando supere el umbral de la comuna. Evidencia: [script](sql/lluvia_a25.sql), [workflow](workflows/lluvia-a25.json), [hallazgos](evidence/hallazgos.md)
- [x] **14.6** — Programar en Python un simulador de brigadas: generar recorridos por la ciudad y enviar cada posición al webhook de n8n, como lo haría un GPS real. Evidencia: [script](scripts/simulador_brigadas.py), [requirements](requirements.txt), [hallazgos](evidence/hallazgos.md)
- [x] **14.7** — Construir el workflow de posiciones en n8n: recibir cada posición por webhook, identificar con `ST_Contains` en qué comuna está la brigada y guardarla. Evidencia: [script](sql/simulador_brigadas.sql), [workflow](workflows/posiciones-brigadas.json), [hallazgos](evidence/hallazgos.md)
- [x] **14.8** — Detectar las comunas en alerta sin cobertura: identificar con `ST_DWithin` las comunas en alerta que no tienen ninguna brigada a menos de X km y registrarlas como alerta de cobertura. Evidencia: [script](sql/cobertura.sql), [workflow](workflows/lluvia-a25.json), [hallazgos](evidence/hallazgos.md)
- [x] **14.9** — Diseñar el mapa de monitoreo en QGIS: comunas por susceptibilidad y estado de alerta, posiciones de las brigadas y comunas sin cobertura. Evidencia: [mapa](evidence/14.9-mapa-monitoreo.png), [video](evidence/14.9-refresco-automatico.mp4), [script](sql/mapa.sql), [hallazgos](evidence/hallazgos.md)
- [x] **14.10** — Programar en Python un reporte automático que resuma por comuna la lluvia A25, las alertas generadas y la cobertura de brigadas. Evidencia: [script](scripts/reporte_diario.py), [reporte de ejemplo](reportes/reporte_2026-12-04.md), [hallazgos](evidence/hallazgos.md)
- [x] **14.11** — Grabar un video corto (1-2 min) del sistema funcionando de principio a fin con los datos del día: workflow de lluvia, mapa, simulador de brigadas y reporte. Evidencia: [video](evidence/14.11-demo-final.mp4), [GIF](evidence/14.11-demo-final.gif), [hallazgos](evidence/hallazgos.md)
- [x] **14.12** — Consolidar en `docs/preguntas-de-aprendizaje.md` 2-3 preguntas clave por proyecto, con sus respuestas. Evidencia: [preguntas de aprendizaje](../docs/preguntas-de-aprendizaje.md)

## Aprendizajes
- Definir un escenario con fuentes verificables antes de construir: el indicador oficial A25 de Manizales (200 mm en 25 días), las comunas con evidencia publicada y qué datos son supuestos del proyecto.
- Diferenciar **susceptibilidad** (condición del terreno) de **amenaza** (que ya incluye detonantes como la lluvia), y por qué el umbral de lluvia es inverso a la susceptibilidad.
- Diseñar y documentar una arquitectura por capas (fuentes, procesamiento, almacenamiento, salidas) con un diagrama en Mermaid versionado como texto.
- Organizar datos pesados: los crudos en `data/raw/` ignorados por Git (límite de 100 MB de GitHub) y solo los procesados en el repo.
- Leer la ficha técnica de un raster antes de usarlo: tamaño de celda, CRS y rango de valores, y descubrir que sus valores eran **códigos** que una tabla de valores (`.vat.dbf`) traduce a clases.
- Recortar y reproyectar un raster en un solo paso, con remuestreo por **vecino más cercano** para datos categóricos, y verificar el resultado (el área con datos coincidió con la suma de las comunas).
- Reclasificar un raster con una tabla (*Reclassify by layer*) y simbolizar un raster categórico (*Paletted/Unique values*).
- Convertir un raster en un atributo por polígono con **estadística zonal** e **histograma zonal**; en datos categóricos se usa la mayoría y no el promedio, aunque la mayoría puede esconder la variación interna.
- Construir un criterio de nivel defendible: dato oficial (% del área en alta + muy alta) más un ajuste conservador por evidencia local, separado en columnas para que se vea qué viene de cada fuente.
- Asignar el CRS del proyecto de QGIS: el primer raster cargado tenía un CRS sin código EPSG y el proyecto quedó como *Unknown CRS*; se fijó en EPSG:6256.
- Diseñar un modelo de datos antes de escribir SQL: tablas, llaves primarias y foráneas, normalización (y cuándo romperla a propósito para conservar historial).
- Proteger la calidad del dato desde la base de datos con `CHECK`, `UNIQUE` y llaves foráneas, y escribir scripts re-ejecutables con `IF NOT EXISTS`, `ON CONFLICT DO NOTHING` y *upsert* (`ON CONFLICT DO UPDATE`).
- La diferencia entre el índice de la llave primaria (B-tree, búsqueda por valor) y un índice espacial GiST (búsqueda por ubicación).
- Cargar datos uniendo atributos de un archivo con geometrías que ya están en la base, evitando un problema de CRS en lugar de pelear con él.
- Construir un workflow programado en n8n que procesa una lista de comunas: un item por comuna, una llamada a la API por item y `$('Nodo').item.json` para recuperar datos de un nodo anterior.
- Calcular rangos de fechas con Luxon en la zona horaria correcta y sumar una lista con `reduce`, tratando los días sin dato como 0.
- Guardar resultados con consultas parametrizadas y *upsert*, para que el workflow se pueda ejecutar varias veces sin duplicar datos.
- Verificar un dato de una API contra una prueba manual; una API en cuadrícula da el mismo valor a los puntos que caen en la misma celda.
- Simular una fuente de datos en tiempo real: interpolación lineal entre puntos, ruido aleatorio y rutas en círculo con el residuo (`%`).
- Dar opciones a un script con `argparse` (`--prueba`, `--pasos`, `--intervalo`) para cambiar su comportamiento sin editar el código, y incluir un modo prueba que no envía nada.
- Separar entornos virtuales por proyecto, con solo las librerías que cada uno necesita.
- Recibir datos en tiempo real con un webhook POST y guardarlos en PostGIS con `ST_Contains`, usando `LEFT JOIN` para no perder las posiciones que caen fuera de las comunas.
- Combinar `INSERT ... RETURNING` dentro de un `WITH` para guardar y devolver en una sola consulta datos de otra tabla (el nombre de la comuna).
- La diferencia entre la Test URL y la Production URL de un webhook; un workflow publicado deja sus ejecuciones en la pestaña *Executions*.
- GET y POST describen lo que hace quien envía la petición: GET pide datos, POST los entrega.
- Cruzar dos fuentes en el espacio con `ST_DWithin` (alertas de lluvia y posiciones de brigadas), quedándome con la última posición de cada brigada con `DISTINCT ON` y descartando las viejas con una ventana de tiempo.
- Usar `NOT EXISTS` para encontrar lo que no tiene pareja (comunas sin ninguna brigada cerca).
- Probar una alerta creando un caso real (una brigada fuera de servicio) en lugar de cambiar la regla que se quiere probar.
- Ejecutar un nodo de n8n una sola vez aunque reciba varios items, con *Execute Once*.
- Crear vistas en PostGIS para que QGIS muestre siempre los datos actuales, y elegir su *Feature id* porque una vista no tiene llave primaria.
- Calcular un estado en vivo dentro de una vista (cobertura actual) y dejar la tabla de alertas como registro histórico.
- Simbolizar por categoría con colores que comunican gravedad, y separar lo que decide el color (*Symbology*) de lo que decide el texto (*Labels*).
- Refrescar capas automáticamente en QGIS para seguir datos que llegan en tiempo real.
- Armar una composición de impresión con fecha automática y exportarla a 300 dpi; comprimir un video de pantalla de 70 MB a 1,3 MB con H.264 sin perder legibilidad.
- Generar un reporte en Markdown desde Python reutilizando las vistas de PostGIS: la lógica queda en SQL y Python solo consulta y da formato.
- Separar en un reporte el estado actual (vistas) del historial (tabla de alertas), porque pueden diferir según cuándo corrió cada proceso.
- Agregar un margen (A25 − umbral) que distingue una alerta al límite de una holgada, algo que el color solo no muestra.
- Integrar de punta a punta un sistema con piezas que corren a ritmos distintos (workflow diario, posiciones en tiempo real, mapa que se refresca y reporte a demanda), donde el orden en que corren cambia el resultado.
- Contar el funcionamiento de un sistema en un video corto con un guion: estado inicial limpio, el evento que lo cambia y el resultado.

## Problemas encontrados y solución
**14.1 — No se pudo buscar la capa de amenaza de la Alcaldía.** El directorio de servicios ArcGIS REST respondió `403: The administrator has disabled the Services Directory`. Solución: usar el Mapa Nacional de Susceptibilidad del SGC, oficial y descargable.

**14.4 — `SRID must be <= 998999` al importar el GeoPackage del 14.3 con DB Manager.** El GeoPackage guarda el SRID 6256 sin definición y QGIS lo trata como un CRS personalizado con un número interno que PostGIS no acepta. Solución: tomar la geometría de `monitoreo.comunas`, ya en PostGIS, y cargar solo los atributos con un `INSERT ... SELECT` en el script.

**14.5 — `Inserts were batched` en los nodos Postgres.** n8n enviaba todos los items en una sola operación y la salida no se podía emparejar con cada comuna. Solución: *Query Batching* = **Independently**, una consulta por item.

**14.6 — `requirements.txt` aparecía como binario en GitHub.** `pip freeze > requirements.txt` en Windows PowerShell 5 guarda en UTF-16. Solución: convertirlo a UTF-8; en adelante, `pip freeze | Out-File -Encoding ascii requirements.txt`.

**14.7 — Filas de prueba repetidas.** Al ejecutar el script SQL completo (Alt + X), la prueba de San José se insertaba otra vez en cada ejecución. Solución: ejecutar cada bloque por separado (seleccionarlo y Ctrl + Enter), con una advertencia en el encabezado del script, y limpiar con `TRUNCATE ... RESTART IDENTITY`.

**14.9 — Los puntos de las brigadas no se dibujaban.** En *Symbology* quedó la expresión de la etiqueta en lugar de la columna `activa`, y ningún valor coincidía con las categorías `true`/`false`. Solución: `activa` en *Symbology → Value* y la expresión en *Labels → Value*.

## Preguntas de aprendizaje
- **¿Cómo explicarías este proyecto de principio a fin?** Cada día, n8n consulta en Open-Meteo la lluvia de los últimos 25 días (A25) en el punto interior de cada comuna y la compara con un umbral que depende de la susceptibilidad del terreno, calculada en QGIS a partir del mapa del SGC. Un simulador en Python envía las posiciones GPS de las brigadas a un webhook de n8n, que identifica su comuna con `ST_Contains`. Con `ST_DWithin` se detectan las comunas en alerta sin brigada a menos de 1 km. Todo vive en el esquema `plataforma` de PostGIS; QGIS lo muestra en un mapa que se refresca solo y un script en Python genera el reporte del día.
- **¿Por qué el umbral de lluvia depende de la susceptibilidad de cada comuna?** Porque la misma lluvia es más peligrosa donde el terreno es más inestable. El umbral oficial de OMPAD (200 mm) se usó para el nivel medio, y se ajustó a 150 mm para alta y 250 mm para baja. En las pruebas se vio el efecto: con 214 mm, Cerro de Oro (nivel medio) entró en alerta y Estación y Nuevo Horizonte (nivel bajo) no.
- **¿Cómo convertiste un mapa raster nacional en un atributo por comuna?** Recorté y reproyecté el raster del SGC a Manizales con vecino más cercano (son clases, no valores continuos), lo reclasifiqué con su tabla de valores, y con estadística e histograma zonal calculé el porcentaje del área de cada comuna en susceptibilidad alta o muy alta. Con ese porcentaje y un ajuste por evidencia local asigné el nivel de cada comuna.
- **¿Por qué simulaste las brigadas y cómo conectarías una fuente real?** Porque no hay datos públicos de GPS de brigadas. El simulador envía exactamente lo que enviaría un GPS (id, lat, lon y hora con zona) por POST al webhook. Para una fuente real bastaría con que los dispositivos o su plataforma enviaran ese mismo JSON a la Production URL: el workflow y la base de datos no cambian.
- **¿Qué parte del stack cambiarías o mejorarías si tuvieras más tiempo, y por qué?** Tres cosas que salieron de limitaciones reales: (1) la lluvia de Open-Meteo viene en una cuadrícula de varios kilómetros, así que varias comunas reciben el mismo valor; usaría los pluviómetros locales. (2) Las alertas quedan registradas pero no se cierran; agregaría un campo `resuelta_en`. (3) QGIS de escritorio sirve para analizar, pero el monitoreo en vivo iría en un mapa web o un dashboard (por ejemplo, Power BI sobre las mismas vistas).

## Evidencia
En la carpeta `evidence/` de este proyecto se guarda la evidencia visual (capturas de pantalla y, cuando aplica, gifs o videos cortos) del trabajo realizado en cada ejercicio.
- `14.2-arquitectura.png`: diagrama de arquitectura del sistema.
- `hallazgos.md`: hallazgos de los ejercicios, con sus capturas.
- `14.3-raster-colombia.png`, `14.3-raster-comunas.png`, `14.3-raster-crs-pixel.png`, `14.3-raster-banda.png`, `14.3-tabla-valores.png`: raster del SGC, su ficha técnica y su tabla de valores.
- `14.3-raster-recortado.png`, `14.3-recorte-informacion.png`, `14.3-recorte-crs.png`, `14.3-recorte-bandas.png`: raster recortado y reproyectado, y su verificación.
- `14.3-reclasificacion-log.png`, `14.3-reclasificado-bandas.png`, `14.3-susceptibilidad-clases.png`: reclasificación código → clase y raster por clases.
- `14.3-estadistica-zonal.png`, `14.3-histograma-zonal.png`, `14.3-nivel-por-comuna.png`, `14.3-mapa-nivel.png`: estadística e histograma zonal, nivel final y mapa por comuna.
- `14.4-esquema-plataforma.png`, `14.4-tablas-plataforma.png`, `14.4-umbrales.png`, `14.4-brigadas.png`, `14.4-comunas-riesgo.png`, `14.4-qgis-comunas-riesgo.png`: esquema y tablas del modelo de datos, datos cargados y verificación en QGIS.
- `14.5-puntos-interiores.png`, `14.5-open-meteo-respuesta.png`: punto interior de cada comuna en lat/lon y prueba de la API.
- `14.5-nodo-leer-comunas.png`, `14.5-nodo-open-meteo.png`, `14.5-nodo-calcular-a25.png`, `14.5-nodo-guardar-a25.png`, `14.5-nodo-if.png`, `14.5-nodo-registrar-alerta.png`, `14.5-workflow-completo.png`: nodos del workflow y ejecución completa.
- `14.5-dbeaver-lluvia.png`, `14.5-dbeaver-alertas.png`: lluvia A25 y alertas guardadas, verificadas en DBeaver.
- `14.6-puntos-por-longitud.png`, `14.6-simulador-prueba.png`: reparto de comunas entre brigadas y simulador en modo prueba.
- `14.7-prueba-dentro.png`, `14.7-prueba-fuera.png`, `14.7-posiciones-prueba.png`: consulta con `ST_Contains` probada en DBeaver (dentro, fuera y filas de prueba).
- `14.7-nodo-webhook.png`, `14.7-webhook-recibido.png`, `14.7-powershell-eco.png`: webhook configurado y primera posición recibida.
- `14.7-nodo-guardar-posicion.png`, `14.7-workflow-dentro.png`, `14.7-powershell-dentro.png`, `14.7-powershell-fuera.png`: nodo que guarda la posición y respuestas dentro y fuera.
- `14.7-workflow-publicado.png`, `14.7-simulador-enviando.png`, `14.7-executions.png`, `14.7-dbeaver-posiciones.png`: workflow publicado, simulador conectado, ejecuciones de producción y posiciones guardadas.
- `14.8-simulador-inicio.png`, `14.8-simulador-final.png`: posiciones de la última hora enviadas por el simulador.
- `14.8-cobertura-consulta.png`, `14.8-brigada-fuera-de-servicio.png`, `14.8-cobertura-sin-occidente.png`, `14.8-alertas-sin-cobertura.png`, `14.8-brigada-reactivada.png`: cobertura con las 4 brigadas, prueba con una brigada fuera de servicio y alertas registradas.
- `14.8-workflow-cobertura.png`, `14.8-nodo-evaluar-cobertura.png`: nodo *Evaluar cobertura* en el workflow de lluvia A25.
- `14.9-vista-estado-comunas.png`, `14.9-capas.png`: vistas en PostGIS y capas simbolizadas en QGIS.
- `14.9-refresco-automatico.gif`, `14.9-refresco-automatico.mp4`: brigadas moviéndose en el mapa con refresco automático.
- `14.9-mapa-monitoreo.png`: mapa final exportado desde la composición.
- `14.10-powershell.png`: ejecución del reporte diario.
- `14.11-demo-final.gif`, `14.11-demo-final.mp4`: video final del sistema funcionando de principio a fin.
- `sql/plataforma.sql`, `sql/lluvia_a25.sql`, `sql/simulador_brigadas.sql`, `sql/cobertura.sql`, `sql/mapa.sql`, `scripts/simulador_brigadas.py`, `scripts/reporte_diario.py`, `reportes/reporte_2026-12-04.md`, `requirements.txt`, `workflows/lluvia-a25.json`, `workflows/posiciones-brigadas.json`: scripts, librerías y workflows exportados (fuera de `evidence/`).
