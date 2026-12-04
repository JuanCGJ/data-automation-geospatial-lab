# Preguntas de aprendizaje

Recopilatorio de preguntas clave por proyecto, con su respuesta, para repasar lo aprendido. Cada README de proyecto tiene la lista completa; aquí van las 2-3 más importantes de cada uno.

## Proyecto 0 — Entorno de desarrollo
- **¿Por qué usar Docker para este stack?** Porque PostgreSQL/PostGIS y n8n corren aislados y de forma reproducible, sin instalarlos en el sistema operativo. Cualquiera clona el repo, ejecuta `docker compose up -d` y tiene el mismo entorno.
- **¿Diferencia entre PostgreSQL y PostGIS?** PostgreSQL es el motor de base de datos relacional; PostGIS es una extensión que le agrega tipos (`geometry`, `geography`) y funciones espaciales (`ST_Distance`, `ST_Contains`...).

## Proyecto 1 — Fundamentos GIS
- **¿Qué es un CRS y por qué importa?** Es el sistema que define cómo las coordenadas se ubican en el mundo real. Si dos capas tienen CRS distintos no se alinean, aunque los datos sean correctos: hay que llevarlas al mismo CRS antes de cruzarlas.
- **¿Diferencia entre vector y raster?** Vector representa entidades discretas con puntos, líneas y polígonos (calles, lotes); raster es una grilla de celdas para fenómenos continuos (elevación, lluvia, imágenes).

## Proyecto 2 — Formatos de datos geográficos
- **¿Cuándo usar GeoPackage en vez de shapefile?** Cuando se quieren varias capas en un solo archivo, sin el límite de 10 caracteres en los nombres de campo ni los múltiples archivos asociados del shapefile.
- **¿Diferencia entre definir y reproyectar un CRS?** Definir declara en qué sistema están las coordenadas, sin moverlas; reproyectar las transforma a otro sistema.

## Proyecto 3 — QGIS desde cero
- **¿Diferencia entre el CRS del proyecto y el de una capa?** El de la capa es el sistema en que está guardado el dato; el del proyecto es en el que QGIS dibuja todas las capas, reproyectándolas al vuelo.
- **¿Por qué una capa se deforma al cambiar el CRS del proyecto?** Porque cada proyección conserva unas propiedades a costa de otras y está pensada para una región; lejos de su zona, deforma las formas aunque los datos no cambien.

## Proyecto 4 — Capas y atributos
- **¿Qué es un campo calculado?** Un campo nuevo generado con una expresión sobre otros campos o sobre la geometría (como `area_km2` con `$area`), para no calcular valores derivados a mano.
- **¿Diferencia entre seleccionar y filtrar?** Seleccionar resalta las entidades que cumplen una condición sin ocultar las demás; filtrar oculta las que no la cumplen.

## Proyecto 5 — Edición de geometrías
- **¿Qué es el modo edición y por qué hay que guardar?** Es el estado que permite modificar geometrías y atributos; los cambios quedan en memoria hasta guardarlos, lo que protege los datos de cambios accidentales.
- **¿Qué riesgo tiene editar geometrías con campos calculados?** Que queden desactualizados: al dividir una comuna, cada parte heredó el área total y hubo que recalcularla.

## Proyecto 6 — Simbología y visualización
- **¿Graduada o categorizada?** Graduada para magnitudes numéricas (área, lluvia); categorizada para tipos o estados (tipo de activo, nivel de alerta). Usar una por la otra produce un mapa engañoso.
- **¿Qué debe tener un mapa para presentarlo?** Título, leyenda, escala, norte y fuente con su CRS.

## Proyecto 7 — Geoprocessing
- **¿Diferencia entre intersect y union?** Intersect devuelve solo lo que se superpone; union devuelve todo, combinando atributos.
- **¿Qué hacer si una herramienta falla por geometría inválida?** Identificar las entidades inválidas, corregirlas con *Fix geometries* sobre una copia, repetir la operación y validar el resultado (por ejemplo, comparando áreas con el valor esperado).

## Proyecto 8 — PostgreSQL desde cero
- **¿Qué es una llave foránea?** Una columna que referencia la llave primaria de otra tabla y mantiene la integridad: una lectura no puede existir sin su activo.
- **¿INNER JOIN o LEFT JOIN?** INNER devuelve solo las filas con pareja en ambas tablas; LEFT devuelve todas las de la izquierda, con NULL donde no hay pareja.
- **¿WHERE o HAVING?** WHERE filtra filas antes de agrupar; HAVING filtra grupos después de agrupar y puede usar `MAX()` o `AVG()`.

## Proyecto 9 — PostGIS
- **¿Qué es un índice espacial?** Una estructura (GiST) que descarta rápido las geometrías que no pueden cumplir una condición espacial, sin comparar fila por fila.
- **¿geography o geometry?** geography para distancias largas sobre la curvatura de la Tierra; geometry con una proyección local en metros (EPSG:6256) para una ciudad, más simple y rápida.
- **¿Qué hacer si PostGIS no reconoce un SRID?** Revisar `spatial_ref_sys`. EPSG:6256 no venía registrado; se registró con su definición WKT2 y PROJ y se validó reproyectando un punto conocido.

## Proyecto 10 — n8n desde cero
- **¿Trigger schedule o webhook?** Schedule corre a intervalos fijos (pull); webhook corre en el momento en que llega una petición externa (push, tiempo real).
- **¿Cómo probar un webhook antes de producción?** Con la URL de prueba: *Execute workflow* y una petición desde la terminal (`Invoke-RestMethod`), revisando lo que llega en `body`. Cuando funciona, se publica y se usa la URL de producción.

## Proyecto 11 — n8n + PostgreSQL
- **¿Por qué n8n no se conecta a PostgreSQL con `localhost`?** Porque dentro del contenedor de n8n, `localhost` es el propio n8n; en la red de Docker Compose cada servicio se resuelve por su nombre (`postgis`) y el puerto interno.
- **¿TIMESTAMP o TIMESTAMPTZ?** TIMESTAMPTZ: guarda un instante absoluto. Con PostgreSQL en UTC y la API en hora de Colombia, la misma fila parecía tener horas de días distintos.

## Proyecto 12 — n8n + PostGIS (Geofencing)
- **¿Por qué transformar la coordenada antes de `ST_Contains`?** El GPS envía WGS 84 (grados) y las comunas están en EPSG:6256 (metros); hay que declarar el sistema del punto (`ST_SetSRID`) y llevarlo al de las zonas (`ST_Transform`).
- **¿Cómo evitar inyección SQL con datos externos?** Con consultas parametrizadas (`$1`, `$2`): el SQL queda fijo y los valores viajan aparte, siempre como datos.
- **¿Por qué `LEFT JOIN` en la consulta espacial?** Con `INNER JOIN`, un punto fuera de todas las comunas devuelve cero filas y el workflow se detiene; con `LEFT JOIN` siempre hay una fila, con comuna NULL.

## Proyecto 13 — Python + datos geoespaciales
- **¿Por qué un entorno virtual y un `requirements.txt`?** Cada proyecto tiene sus propias librerías sin chocar con otros, y cualquiera recrea el mismo entorno con `pip install -r requirements.txt`.
- **¿Cómo manejar credenciales en un script?** En un `.env` fuera del repo (en `.gitignore`), leído con `python-dotenv`; el código solo usa `os.environ[...]`.
- **¿Centroide o `representative_point()`?** El centroide puede caer fuera de un polígono irregular (2 de 12 comunas); `representative_point()` siempre cae dentro.

## Proyecto 14 — Capstone: Sistema de alerta temprana por deslizamientos
- **¿Cómo explicarías el proyecto de principio a fin?** Cada día, n8n consulta en Open-Meteo la lluvia de los últimos 25 días (A25) en cada comuna y la compara con un umbral que depende de la susceptibilidad del terreno (calculada en QGIS con el mapa del SGC). Un simulador en Python envía posiciones GPS de las brigadas a un webhook de n8n, que identifica su comuna con PostGIS. Una consulta con `ST_DWithin` detecta las comunas en alerta sin brigada a menos de 1 km. QGIS muestra el estado en un mapa que se actualiza solo, y un script genera el reporte del día.
- **¿Por qué el umbral depende de la susceptibilidad?** Porque la misma lluvia es más peligrosa donde el terreno es más inestable: alta 150 mm, media 200 mm (el valor oficial de OMPAD) y baja 250 mm. Con 214 mm, una comuna de nivel medio entra en alerta y una de nivel bajo no.
- **¿Qué cambiarías con más tiempo?** Usar pluviómetros locales en vez de una cuadrícula de varios kilómetros, cerrar las alertas cuando se resuelven y mostrar el monitoreo en un mapa web en lugar de QGIS de escritorio.
