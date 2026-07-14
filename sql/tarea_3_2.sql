with total_candidato as (
    SELECT 
        e.municipio, 
        e.mesa, 
        c.nombre, 
        CAST(e.votos AS REAL) / sum(cast(e.votos as real)) over (partition by municipio, mesa, codpar, corporacion) AS porcentaje
    FROM escrutinio_mesas e
    inner JOIN candidatos c ON e.id_candidato = c.id_candidato
)
SELECT * from total_candidato where porcentaje > 0.6