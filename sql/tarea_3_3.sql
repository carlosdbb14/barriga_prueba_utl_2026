WITH votos_candidato AS (
    SELECT id_candidato, SUM(votos) as votos_cand
    FROM escrutinio_mesas
    GROUP BY id_candidato
),
total_partido AS (
    SELECT codpar, SUM(votos) as total_votos_partido
    FROM escrutinio_mesas e
    INNER JOIN candidatos c ON e.id_candidato = c.id_candidato
    WHERE c.corporacion = 'SENADO'
    GROUP BY codpar
)
SELECT 
    c.nombre,
    (CAST(vc.votos_cand AS REAL) / tp.total_votos_partido) * tp.total_votos_partido AS atencion_atribuida
FROM candidatos c
INNER JOIN votos_candidato vc ON c.id_candidato = vc.id_candidato
INNER JOIN total_partido tp ON c.codpar = tp.codpar
WHERE c.corporacion = 'SENADO';