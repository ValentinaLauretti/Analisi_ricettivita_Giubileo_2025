-- =========================================================
-- 02_query_analisi.sql
--
-- Query di analisi sul database progetto_giubileo.db.
-- A differenza di 01_preparazione_database.sql, queste sono query
-- di sola lettura (SELECT): non modificano mai i dati e possono
-- essere eseguite in qualsiasi ordine, quante volte serve.
--
-- Rispondono alle due domande di analisi del progetto:
--   1. Il Giubileo 2025 ha modificato la domanda ricettiva di Roma
--      rispetto al trend preesistente? Quali segmenti (alberghiero
--      vs extra-alberghiero) ne hanno beneficiato maggiormente?
--   2. Come si e' evoluta la guest experience durante il Giubileo,
--      rispetto al periodo precedente?
-- =========================================================


-- ---------------------------------------------------------
-- QUERY 1: crescita di alberghiero ed extra-alberghiero, anno su anno
-- (domanda 1) - risponde direttamente a quale segmento e' cresciuto
-- di piu' nel 2025, con il confronto con gli anni precedenti come
-- riferimento del trend preesistente
-- ---------------------------------------------------------
SELECT
    anno,
    alberghiero_presenze,
    alberghiero_presenze_var_pct AS alberghiero_crescita,
    extra_alberghiero_presenze,
    extra_alberghiero_presenze_var_pct AS extra_alberghiero_crescita,
    quota_extra_alberghiero_presenze_pct AS quota_extra_alberghiero
FROM roma_capitale_annuale
ORDER BY anno;


-- ---------------------------------------------------------
-- QUERY 2: trend mensile ISTAT (arrivi, presenze, variazione %
-- anno su anno) - permette di individuare l'andamento mese per mese
-- e isolare visivamente la finestra del Giubileo
-- ---------------------------------------------------------
SELECT
    anno_mese,
    arrivi,
    presenze,
    presenze_var_pct_yoy AS crescita_presenze_yoy
FROM istat_roma_mensile
ORDER BY anno_mese;


-- ---------------------------------------------------------
-- QUERY 3: sentiment medio per periodo (domanda 2) - confronto
-- diretto tra pre-Giubileo e Giubileo, la risposta centrale alla
-- seconda domanda di analisi
-- ---------------------------------------------------------
SELECT
    periodo,
    ROUND(AVG(sentiment_medio), 4) AS sentiment_medio_periodo,
    ROUND(AVG(stelle_medie), 2) AS stelle_medie_periodo,
    SUM(numero_recensioni_campionate) AS recensioni_totali_campionate,
    COUNT(*) AS numero_mesi
FROM sentiment_trend_mensile
WHERE periodo IN ('pre-Giubileo', 'Giubileo')
GROUP BY periodo;


-- ---------------------------------------------------------
-- QUERY 4: trend mensile del sentiment, con periodo di appartenenza
-- (base per il grafico a linee del dashboard Power BI)
-- ---------------------------------------------------------
SELECT
    anno_mese,
    sentiment_medio,
    stelle_medie,
    periodo
FROM sentiment_trend_mensile
ORDER BY anno_mese;
