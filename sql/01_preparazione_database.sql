-- =========================================================
-- 01_preparazione_database.sql
--
-- Query di preparazione del database, da eseguire una sola volta
-- dopo aver importato i CSV puliti in SQLite (vedi README per la
-- procedura di importazione tramite DB Browser for SQLite).
--
-- A differenza delle query di analisi (query_analisi.sql), queste
-- query MODIFICANO la struttura e i dati del database (ALTER TABLE,
-- UPDATE) e vanno quindi eseguite una volta sola, in ordine.
--
-- Obiettivo: aggiungere alla tabella istat_roma_mensile la variazione
-- percentuale anno su anno di arrivi e presenze, confrontando ogni
-- mese con lo stesso mese dell'anno precedente. Questo approccio
-- neutralizza l'effetto della stagionalita' turistica (nel dataset,
-- le presenze mensili variano fino al 66% tra il mese piu' basso e
-- quello piu' alto dello stesso anno), a differenza di un confronto
-- tra periodi di lunghezza diversa che risulterebbe distorto.
-- =========================================================

-- Passo 1: crea le due colonne di variazione, inizialmente vuote
ALTER TABLE istat_roma_mensile ADD COLUMN arrivi_var_pct_yoy REAL;
ALTER TABLE istat_roma_mensile ADD COLUMN presenze_var_pct_yoy REAL;

-- Passo 2: le popola confrontando ogni riga con lo stesso mese
-- dell'anno precedente, tramite self-join (la tabella e' incrociata
-- con se stessa: "corrente" e "precedente" sono due viste della
-- stessa tabella, collegate dalla condizione anno-1)
UPDATE istat_roma_mensile AS corrente
SET
    arrivi_var_pct_yoy = (corrente.arrivi - precedente.arrivi) * 1.0 / precedente.arrivi,
    presenze_var_pct_yoy = (corrente.presenze - precedente.presenze) * 1.0 / precedente.presenze
FROM istat_roma_mensile AS precedente
WHERE precedente.mese = corrente.mese
  AND precedente.anno = corrente.anno - 1;

-- Verifica: i valori di variazione risultano popolati da gennaio 2023
-- in poi (il 2022 resta NULL, non essendoci un anno precedente
-- disponibile nel dataset per calcolare il confronto)
SELECT anno_mese, arrivi, arrivi_var_pct_yoy, presenze, presenze_var_pct_yoy
FROM istat_roma_mensile
ORDER BY anno_mese;
