# Data Automation & Geospatial Systems

Curso propio de preparación técnica en **sistemas GIS, automatización de workflows y bases de datos geoespaciales**, documentado paso a paso con ejercicios prácticos de automatización (n8n), georreferenciación/GIS y datos.

Cada carpeta es un proyecto independiente con teoría, ejercicios, entregable y preguntas de aprendizaje con su respuesta.

## Un proyecto hecho en conjunto con IA

Este curso lo construí de principio a fin junto con **[Claude](https://claude.ai)**, el asistente de IA de Anthropic. Fue mi primer proyecto trabajado de esta forma, y me permitió aprovechar lo que hoy ofrece la IA en un proyecto técnico real.

**Cómo nos repartimos el trabajo:**

| Claude | Yo |
|---|---|
| Diseñó conmigo el plan del curso y el escenario del proyecto final | Definí el alcance y tomé las decisiones del proyecto (escenario, reglas de alerta, qué mostrar y qué dejar por fuera) |
| Explicó cada concepto antes de cada paso y me guió paso a paso | Ejecuté cada paso en mi laptop: Docker, QGIS, DBeaver, n8n y PowerShell |
| Escribió casi todo el código de forma rápida y precisa: Python, SQL/PostGIS, expresiones de n8n y de QGIS | Revisé y probé cada script y cada consulta antes de darlos por buenos, y pedí explicaciones de lo que no entendía |
| Diagnosticó los errores apenas aparecían y propuso la solución | Validé los resultados con capturas, videos y verificaciones en la base de datos |
| Redactó la documentación de cada ejercicio (README y hallazgos) | Revisé y ajusté la documentación hasta que dijera lo que yo quería |

**Lo que más me aportó trabajar así:**
- **Velocidad sin perder el control:** el código llegaba listo y comentado en minutos, y mi tiempo se fue en entender, probar y decidir, no en escribir sintaxis.
- **Errores resueltos en el momento:** problemas como la demora de `localhost` por IPv6, el SRID 6256 que PostGIS no reconocía o un archivo guardado en UTF-16 se diagnosticaron y corrigieron en el mismo paso, y quedaron documentados.
- **Aprender haciendo:** cada bloque de código trae comentarios para releerlo después, y cada proyecto cierra con aprendizajes y preguntas con su respuesta.
- **Un estándar constante:** la misma estructura, el mismo cuidado con las credenciales (siempre en `.env`, nunca en el repo) y la misma documentación en los 15 proyectos.

## Stack tecnológico

| Herramienta | Para qué |
|---|---|
| [QGIS](https://qgis.org/) | Sistema GIS de escritorio |
| [n8n](https://n8n.io/) (self-hosted, Docker) | Automatización de workflows |
| [PostgreSQL](https://www.postgresql.org/) + [PostGIS](https://postgis.net/) (Docker) | Base de datos y análisis espacial |
| Python (geopandas, shapely, psycopg) | Procesamiento geoespacial con código |
| Docker Desktop | Entorno reproducible, instalación mínima en la máquina local |
| Git + GitHub | Versionado y documentación |
| [Claude](https://claude.ai) (Anthropic) | Asistente de IA: guía paso a paso, código, diagnóstico de errores y documentación |

## Estructura del repositorio

| Carpeta | Proyecto |
|---|---|
| `00-dev-environment` | Entorno de desarrollo |
| `01-gis-fundamentals` | Fundamentos GIS (teoría) |
| `02-gis-data-formats` | Formatos de datos geográficos |
| `03-qgis-basics` | QGIS desde cero |
| `04-layers-and-attributes` | Capas y atributos |
| `05-geometry-editing` | Edición de geometrías |
| `06-symbology-visualization` | Simbología y visualización |
| `07-geoprocessing` | Geoprocessing |
| `08-postgresql-fundamentals` | PostgreSQL desde cero |
| `09-postgis` | PostGIS |
| `10-n8n-fundamentals` | n8n desde cero |
| `11-n8n-postgresql` | n8n + PostgreSQL |
| `12-n8n-postgis-geofencing` | n8n + PostGIS (Geofencing) |
| `13-python-geospatial` | Python + datos geoespaciales |
| `14-capstone-geospatial-monitoring` | Capstone: Sistema de alerta temprana por deslizamientos en Manizales |
| `docs/` | Preguntas de aprendizaje recopiladas por proyecto y guía rápida de git |

Cada proyecto sigue la misma plantilla: **Objetivo, Requisitos, Entregable, Conceptos, Ejercicios, Progreso, Aprendizajes, Problemas encontrados y solución, Preguntas de aprendizaje, Evidencia**.

## Cómo correr el entorno

Instrucciones detalladas de instalación (Docker Desktop, `docker-compose.yml` para PostgreSQL/PostGIS y n8n, QGIS) en `00-dev-environment/README.md`.

Inicio rápido:
```bash
cp .env.example .env      # en PowerShell: Copy-Item .env.example .env
# edita .env y reemplaza xxx por una contraseña propia
docker compose up -d
```
Las credenciales viven en `.env`, que está en `.gitignore` y nunca se sube al repositorio. Los puertos (PostgreSQL 5432, n8n 5678) solo escuchan en `127.0.0.1`.

## Progreso

**Curso completado:** los 15 proyectos (0 a 14) están terminados, cada uno con su README, evidencia y preguntas de aprendizaje.

El proyecto final integra todo el stack: un sistema de alerta temprana por deslizamientos en Manizales que cruza la lluvia acumulada (n8n + Open-Meteo), la susceptibilidad del terreno (QGIS + SGC) y la posición de brigadas simuladas (Python + webhook) en PostGIS, con un mapa que se actualiza solo y un reporte diario. Ver [`14-capstone-geospatial-monitoring`](14-capstone-geospatial-monitoring/README.md).

![Sistema de alerta temprana funcionando](14-capstone-geospatial-monitoring/evidence/14.11-demo-final.gif)
