"""
Proyecto 14 — Capstone / 14.10 Reporte diario
=============================================
Consulta PostGIS y escribe un reporte del día en Markdown:
resumen, estado de cada comuna, brigadas y alertas registradas.

Cómo ejecutarlo (PowerShell):
    1. Docker Desktop abierto y los contenedores corriendo (docker compose ps).
    2. Ir a la carpeta del proyecto:
           cd D:\\Proyectos\\data-automation-geospatial-lab\\14-capstone-geospatial-monitoring
    3. Activar el entorno virtual (en cada ventana nueva de PowerShell):
           .\\.venv\\Scripts\\Activate.ps1
    4. Ejecutar:
           python scripts\\reporte_diario.py
       El reporte queda en reportes\\reporte_AAAA-MM-DD.md (si ya existe, se reemplaza).

Qué lee:
    - plataforma.v_estado_comunas      (14.9) estado ACTUAL de cada comuna, cobertura en vivo
    - plataforma.v_ultimas_posiciones  (14.9) última posición de cada brigada
    - plataforma.alertas               (14.5, 14.8) REGISTRO de las alertas de hoy

Diferencia clave:
    La tabla alertas guarda lo que pasó cuando corrió el workflow de lluvia.
    La vista v_estado_comunas muestra el estado en el momento del reporte.
    Por eso una comuna puede tener una alerta "sin_cobertura" registrada
    y, en el estado actual, estar cubierta (las brigadas reportaron después).

Credenciales: se leen del .env de la raíz del repo (nunca en el código).
"""

# =====================================================================
# 14.10.1 Librerías
# =====================================================================
import os                             # os.environ: lee las variables del .env
from datetime import datetime         # datetime.now: fecha y hora del reporte
from pathlib import Path              # Path: rutas de archivos independientes del sistema operativo
from zoneinfo import ZoneInfo         # ZoneInfo: hora de Colombia

import psycopg                        # psycopg: driver de PostgreSQL
from dotenv import load_dotenv        # load_dotenv: carga el .env


# =====================================================================
# 14.10.2 Configuración
# =====================================================================
ZONA = ZoneInfo("America/Bogota")

# parents[1] → carpeta del proyecto 14 · parents[2] → raíz del repo (donde está el .env)
CARPETA_PROYECTO = Path(__file__).resolve().parents[1]
RAIZ_REPO = Path(__file__).resolve().parents[2]
CARPETA_REPORTES = CARPETA_PROYECTO / "reportes"
load_dotenv(RAIZ_REPO / ".env")

# Texto y orden de gravedad de cada estado (para ordenar la tabla: lo más grave arriba)
ESTADOS = {
    "sin_cobertura": ("🔴 Alerta sin brigada a menos de 1 km", 0),
    "alerta":        ("🟠 Alerta por lluvia (con cobertura)", 1),
    "normal":        ("⚪ Sin alerta", 2),
}


# =====================================================================
# 14.10.3 Consultas
# =====================================================================
# Hoy en hora de Colombia: PostgreSQL corre en UTC y de noche CURRENT_DATE sería mañana.
HOY_SQL = "(now() AT TIME ZONE 'America/Bogota')::date"

# Estado actual de cada comuna + distancia a la brigada activa más cercana que reportó en la última hora
SQL_COMUNAS = """
SELECT e.id_comuna, e.nombre, e.nivel, e.a25_mm, e.umbral_mm, e.estado,
       (SELECT ROUND(MIN(ST_Distance(e.geom, u.geom))::numeric)
        FROM plataforma.v_ultimas_posiciones u
        WHERE u.activa AND u.vigente)                            AS m_brigada
FROM plataforma.v_estado_comunas e
ORDER BY e.id_comuna;
"""

# Última posición de cada brigada
SQL_BRIGADAS = """
SELECT brigada, activa, comuna, registrado_en, minutos, vigente
FROM plataforma.v_ultimas_posiciones
ORDER BY id_brigada;
"""

# Alertas registradas hoy (el historial: lo que pasó cuando corrió el workflow)
SQL_ALERTAS = f"""
SELECT a.creado_en, a.tipo, a.id_comuna, c.nombre, a.a25_mm, a.umbral_mm, a.detalle
FROM plataforma.alertas a
JOIN plataforma.comunas_riesgo c ON c.id_comuna = a.id_comuna
WHERE a.fecha = {HOY_SQL}
ORDER BY a.tipo, a.id_comuna;
"""


def consultar():
    """Ejecuta las 3 consultas y devuelve tres listas de filas (tuplas)."""
    # 127.0.0.1 y no "localhost": en Windows evita la demora de IPv6 (Proyecto 13)
    with psycopg.connect(
        host="127.0.0.1",
        port=5432,
        dbname=os.environ["POSTGRES_DB"],
        user=os.environ["POSTGRES_USER"],
        password=os.environ["POSTGRES_PASSWORD"],
    ) as conexion:
        comunas = conexion.execute(SQL_COMUNAS).fetchall()
        brigadas = conexion.execute(SQL_BRIGADAS).fetchall()
        alertas = conexion.execute(SQL_ALERTAS).fetchall()
    return comunas, brigadas, alertas


# =====================================================================
# 14.10.4 Funciones de formato
# =====================================================================
def tabla_markdown(encabezados, filas):
    """Convierte una lista de filas en una tabla Markdown (la que GitHub muestra con formato)."""
    lineas = ["| " + " | ".join(encabezados) + " |",
              "|" + "|".join("---" for _ in encabezados) + "|"]
    for fila in filas:
        lineas.append("| " + " | ".join(str(valor) for valor in fila) + " |")
    return "\n".join(lineas)


def mm(valor):
    """Milímetros con 1 decimal; '—' si no hay dato (por ejemplo, el workflow no corrió hoy)."""
    return "—" if valor is None else f"{float(valor):.1f}"


def nombre_corto(nombre):
    """'Comuna la Macarena' → 'la Macarena'."""
    return nombre.replace("Comuna ", "")


# =====================================================================
# 14.10.5 Armar el reporte
# =====================================================================
def armar_reporte(comunas, brigadas, alertas, ahora):
    # ----- Resumen -----
    en_alerta = [c for c in comunas if c[5] in ("alerta", "sin_cobertura")]
    sin_cobertura = [c for c in comunas if c[5] == "sin_cobertura"]
    en_servicio = [b for b in brigadas if b[1]]
    reportando = [b for b in brigadas if b[1] and b[5]]
    con_lluvia = [c for c in comunas if c[3] is not None]

    partes = [
        f"# Reporte de monitoreo — {ahora:%d/%m/%Y}",
        "",
        f"Sistema de alerta temprana por deslizamientos · Manizales · generado el {ahora:%d/%m/%Y a las %H:%M} (hora de Colombia).",
        "",
        "## Resumen",
        "",
        tabla_markdown(["Indicador", "Valor"], [
            ["Comunas en alerta por lluvia (A25 sobre su umbral)", f"**{len(en_alerta)}** de {len(comunas)}"],
            ["Comunas en alerta **sin** brigada a menos de 1 km (ahora)", f"**{len(sin_cobertura)}**"],
            ["Brigadas en servicio / reportando en la última hora", f"{len(en_servicio)} / {len(reportando)}"],
            ["Alertas registradas hoy (historial)", f"{len(alertas)}"],
        ]),
        "",
    ]

    # Aviso si hoy no corrió el workflow de lluvia
    if not con_lluvia:
        partes += ["> ⚠️ No hay lluvia A25 de hoy: el workflow de lluvia aún no se ha ejecutado.", ""]

    # ----- Comunas, de la más grave a la menos grave -----
    filas_comunas = []
    for id_comuna, nombre, nivel, a25, umbral, estado, m_brigada in sorted(
            comunas, key=lambda c: (ESTADOS[c[5]][1], c[0])):
        # Margen: cuánto falta (negativo) o cuánto sobra (positivo) respecto al umbral
        margen = "—" if a25 is None else f"{float(a25) - float(umbral):+.1f}"
        distancia = "sin datos" if m_brigada is None else f"{int(m_brigada)} m"
        filas_comunas.append([id_comuna, nombre_corto(nombre), nivel, mm(a25),
                              mm(umbral), margen, ESTADOS[estado][0], distancia])
    partes += [
        "## Estado de cada comuna (ahora)",
        "",
        "Ordenadas de la más grave a la menos grave. **Margen** = lluvia A25 − umbral (positivo = por encima del umbral). "
        "**Brigada más cercana** = distancia a la brigada en servicio más cercana que reportó en la última hora (0 m = dentro de la comuna).",
        "",
        tabla_markdown(["#", "Comuna", "Nivel", "A25 (mm)", "Umbral (mm)", "Margen", "Estado", "Brigada más cercana"],
                       filas_comunas),
        "",
    ]

    # ----- Brigadas -----
    filas_brigadas = []
    for brigada, activa, comuna, registrado_en, minutos, vigente in brigadas:
        servicio = "En servicio" if activa else "Fuera de servicio"
        ubicacion = nombre_corto(comuna) if comuna else "fuera de las comunas"
        hora = registrado_en.astimezone(ZONA).strftime("%d/%m %H:%M")
        reporte = f"hace {int(minutos)} min" + ("" if vigente else " ⚠️ (más de 60 min: no da cobertura)")
        filas_brigadas.append([brigada.replace("Brigada ", ""), servicio, ubicacion, hora, reporte])
    partes += [
        "## Brigadas",
        "",
        tabla_markdown(["Brigada", "Servicio", "Comuna actual", "Último reporte", "Antigüedad"], filas_brigadas),
        "",
    ]

    # ----- Alertas registradas hoy -----
    partes += ["## Alertas registradas hoy (historial)", ""]
    if alertas:
        filas_alertas = []
        for creado_en, tipo, id_comuna, nombre, a25, umbral, detalle in alertas:
            filas_alertas.append([creado_en.astimezone(ZONA).strftime("%H:%M"), tipo,
                                  f"{id_comuna} · {nombre_corto(nombre)}", mm(a25), mm(umbral), detalle or ""])
        partes += [
            "Lo que registró el workflow de lluvia en el momento en que corrió. "
            "Puede diferir del estado actual si después las brigadas se movieron o volvieron a reportar.",
            "",
            tabla_markdown(["Hora", "Tipo", "Comuna", "A25 (mm)", "Umbral (mm)", "Detalle"], filas_alertas),
            "",
        ]
    else:
        partes += ["Sin alertas registradas hoy.", ""]

    partes += [
        "---",
        "",
        "*Fuentes: susceptibilidad SGC (2017) · lluvia Open-Meteo · umbral A25 OMPAD (IDEA-UNAL) · brigadas simuladas. "
        "Reglas: alerta si A25 > umbral del nivel de la comuna; cobertura si hay una brigada en servicio a menos de 1 km "
        "con un reporte de la última hora. Ejercicio académico.*",
        "",
    ]
    return "\n".join(partes)


# =====================================================================
# 14.10.6 Programa principal
# =====================================================================
def main():
    ahora = datetime.now(ZONA)
    comunas, brigadas, alertas = consultar()
    texto = armar_reporte(comunas, brigadas, alertas, ahora)

    CARPETA_REPORTES.mkdir(exist_ok=True)                       # crea la carpeta si no existe
    archivo = CARPETA_REPORTES / f"reporte_{ahora:%Y-%m-%d}.md"
    archivo.write_text(texto, encoding="utf-8")                 # UTF-8: tildes y emojis bien en GitHub

    en_alerta = sum(1 for c in comunas if c[5] != "normal")
    sin_cob = sum(1 for c in comunas if c[5] == "sin_cobertura")
    print(f"Reporte generado: {archivo}")
    print(f"Comunas en alerta: {en_alerta} | sin cobertura ahora: {sin_cob} | alertas registradas hoy: {len(alertas)}")


if __name__ == "__main__":
    main()
