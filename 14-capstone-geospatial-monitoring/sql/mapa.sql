-- =========================================================
-- Proyecto 14 — Capstone
-- Vistas para el mapa de monitoreo (14.9)
-- Base de datos: gisdb | Esquema: plataforma
--
-- Una vista es una consulta guardada con nombre: QGIS la lee como una tabla,
-- y cada vez que el mapa se dibuja la consulta se ejecuta de nuevo (datos actuales).
-- CREATE OR REPLACE VIEW es re-ejecutable. Los bloques 14.9.1 a 14.9.4 no modifican datos.
-- CUIDADO: el bloque 14.9.5 BORRA posiciones; no ejecutar el script completo (Alt + X),
-- ejecutar cada bloque por separado (seleccionarlo y Ctrl + Enter).
-- =========================================================


-- ===== 14.9.1 Estado de cada comuna (polígonos) =====
-- Una fila por comuna con: nivel, lluvia A25 de hoy, si está en alerta por lluvia
-- y si tiene cobertura AHORA (misma regla del 14.8, calculada en vivo).
-- estado: 'sin_cobertura' (alerta y sin brigada cerca) > 'alerta' > 'normal'.
CREATE OR REPLACE VIEW plataforma.v_estado_comunas AS
WITH hoy AS (
    -- Fecha de hoy en hora de Colombia (PostgreSQL corre en UTC)
    SELECT (now() AT TIME ZONE 'America/Bogota')::date AS fecha
),
ultimas AS (
    -- Última posición de cada brigada activa, si es de los últimos 60 minutos
    SELECT DISTINCT ON (p.id_brigada) p.id_brigada, p.geom
    FROM plataforma.posiciones p
    JOIN plataforma.brigadas b ON b.id_brigada = p.id_brigada AND b.activa
    WHERE p.registrado_en >= now() - INTERVAL '60 minutes'
    ORDER BY p.id_brigada, p.registrado_en DESC
),
base AS (
    SELECT cr.id_comuna, cr.nombre, cr.nivel, u.umbral_mm,
           l.a25_mm,
           (a.id IS NOT NULL) AS en_alerta,                       -- alerta por lluvia hoy
           EXISTS (SELECT 1 FROM ultimas ul
                   WHERE ST_DWithin(cr.geom, ul.geom, 1000)) AS cubierta,   -- brigada a menos de 1 km
           cr.geom
    FROM plataforma.comunas_riesgo cr
    CROSS JOIN hoy
    JOIN plataforma.umbrales u        ON u.nivel = cr.nivel
    LEFT JOIN plataforma.lluvia_a25 l ON l.id_comuna = cr.id_comuna AND l.fecha = hoy.fecha
    LEFT JOIN plataforma.alertas a    ON a.id_comuna = cr.id_comuna
                                     AND a.tipo = 'riesgo_lluvia'
                                     AND a.fecha = hoy.fecha
)
SELECT id_comuna, nombre, nivel, umbral_mm, a25_mm, en_alerta, cubierta,
       CASE WHEN en_alerta AND NOT cubierta THEN 'sin_cobertura'
            WHEN en_alerta                  THEN 'alerta'
            ELSE 'normal'
       END AS estado,
       geom
FROM base;


-- ===== 14.9.2 Última posición de cada brigada (puntos) =====
-- Una fila por brigada (activas e inactivas), con su comuna y hace cuántos minutos reportó.
-- vigente = reportó en los últimos 60 minutos (la misma ventana de la cobertura).
CREATE OR REPLACE VIEW plataforma.v_ultimas_posiciones AS
SELECT DISTINCT ON (p.id_brigada)
       p.id_brigada,
       b.nombre                                                   AS brigada,
       b.activa,
       p.id_comuna,
       c.nombre                                                   AS comuna,
       p.registrado_en,
       ROUND(EXTRACT(EPOCH FROM now() - p.registrado_en) / 60)    AS minutos,   -- edad de la posición
       (p.registrado_en >= now() - INTERVAL '60 minutes')         AS vigente,
       p.geom
FROM plataforma.posiciones p
JOIN plataforma.brigadas b             ON b.id_brigada = p.id_brigada
LEFT JOIN plataforma.comunas_riesgo c  ON c.id_comuna = p.id_comuna      -- LEFT: la brigada puede estar fuera
ORDER BY p.id_brigada, p.registrado_en DESC;


-- ===== 14.9.3 Recorrido de la última hora (líneas) =====
-- Une las posiciones de cada brigada, en orden de tiempo, en una sola línea.
-- HAVING COUNT >= 2: una línea necesita al menos dos puntos.
-- ::geometry(LineString, 6256) le dice a QGIS el tipo y el CRS de la capa.
CREATE OR REPLACE VIEW plataforma.v_recorridos AS
SELECT p.id_brigada,
       b.nombre                                                   AS brigada,
       COUNT(*)                                                   AS posiciones,
       MIN(p.registrado_en)                                       AS desde,
       MAX(p.registrado_en)                                       AS hasta,
       ST_MakeLine(p.geom ORDER BY p.registrado_en)::geometry(LineString, 6256) AS geom
FROM plataforma.posiciones p
JOIN plataforma.brigadas b ON b.id_brigada = p.id_brigada
WHERE p.registrado_en >= now() - INTERVAL '60 minutes'
GROUP BY p.id_brigada, b.nombre
HAVING COUNT(*) >= 2;


-- ===== 14.9.4 Verificación (solo lectura) =====
SELECT id_comuna, nombre, nivel, a25_mm, umbral_mm, en_alerta, cubierta, estado
FROM plataforma.v_estado_comunas
ORDER BY estado DESC, id_comuna;

-- ===== 14.9.5 Preparar la demo: borrar los recorridos de las brigadas activas =====
-- Deja el mapa "en ceros" para grabar el refresco automático: los recorridos
-- vuelven a dibujarse desde el inicio. Se conserva la última posición de las
-- brigadas inactivas (Occidente), para que el mapa siga mostrándola fuera de servicio.
-- CUIDADO: borra el historial de posiciones de las brigadas activas.
DELETE FROM plataforma.posiciones
WHERE id_brigada IN (SELECT id_brigada FROM plataforma.brigadas WHERE activa)
RETURNING id_brigada;
