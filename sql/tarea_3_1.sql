SELECT municipio, mesa, codpar
        , CAST(SUM(case when corporacion = 'SENADO' THEN votos ELSE 0 END) AS REAL) / CAST(NULLIF(SUM(CASE WHEN corporacion = 'CAMARA' THEN votos ELSE 0 END), 0) AS REAL) as ratio_arrastre
    FROM escrutinio_mesas e
    inner JOIN candidatos c ON e.id_candidato = c.id_candidato
    GROUP BY municipio, mesa, codpar
    HAVING NULLIF(SUM(CASE WHEN corporacion = 'CAMARA' THEN votos ELSE 0 END), 0) > 0
