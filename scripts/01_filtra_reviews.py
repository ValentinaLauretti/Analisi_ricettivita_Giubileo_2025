"""
01_filtra_reviews.py

Filtra il dataset completo delle recensioni Airbnb di Roma (Inside Airbnb)
per la finestra temporale di interesse dell'analisi: un periodo di baseline
pre-Giubileo (dal 2023) fino alla fine della finestra Giubileo (inizio 2026),
con margine di sicurezza.

Il file originale reviews.csv contiene diversi anni di storico e milioni
di righe; questo primo filtro riduce il volume di dati da elaborare nei
passaggi successivi (pulizia testo, sentiment analysis) mantenendo un
periodo di confronto sufficientemente ampio da neutralizzare l'effetto
della stagionalita' turistica.

Input:  reviews.csv (dataset Inside Airbnb Roma, non incluso nel
        repository per dimensione - vedi README per il link di download)
Output: reviews_giubileo_2025.csv

Requisiti: pip install pandas
"""

import pandas as pd

INPUT_FILE = "../data/raw/reviews.csv"
OUTPUT_FILE = "../data/raw/reviews_giubileo_2025.csv"

# Finestra di analisi:
#   - inizio: gennaio 2023, per avere una baseline pre-Giubileo di quasi
#     2 anni, sufficiente a confrontare il periodo Giubileo con un trend
#     storico e non con un singolo anno anomalo
#   - fine: febbraio 2026, margine oltre la chiusura ufficiale del
#     Giubileo (6 gennaio 2026). I dati in questo margine non entrano
#     nei confronti finali: vengono esclusi a valle da
#     04_aggiungi_periodo.py e 06_test_statistico_sentiment.py
#     (classificati come periodo "post-Giubileo")
DATA_INIZIO = "2023-01-01"
DATA_FINE = "2026-02-28"

# Lettura a blocchi (chunksize) per non caricare l'intero file in memoria
# in una sola volta, dato il volume elevato del dataset originale
chunks = []
for chunk in pd.read_csv(INPUT_FILE, parse_dates=["date"], chunksize=200_000):
    filtrato = chunk[(chunk["date"] >= DATA_INIZIO) & (chunk["date"] <= DATA_FINE)]
    chunks.append(filtrato)

reviews_filtrate = pd.concat(chunks, ignore_index=True)

print(f"Righe dopo il filtro temporale: {len(reviews_filtrate):,}")
print(f"Colonne disponibili: {list(reviews_filtrate.columns)}")

reviews_filtrate.to_csv(OUTPUT_FILE, index=False)
print(f"File salvato: {OUTPUT_FILE}")
