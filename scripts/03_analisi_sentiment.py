"""
03_analisi_sentiment.py

Calcola il sentiment delle recensioni degli ospiti usando un modello di
NLP multilingua pre-addestrato (nlptown/bert-base-multilingual-uncased-
sentiment), in grado di gestire le principali lingue europee presenti
nelle recensioni Airbnb (a differenza di librerie piu' semplici come
VADER, limitate all'inglese).

Campionamento statistico: analizzare l'intero dataset (oltre 1,3 milioni
di recensioni) con un modello Transformer su CPU richiederebbe circa
32 ore di calcolo. Si adotta quindi un campione casuale di massimo 200
recensioni per ogni mese (invece dell'intera popolazione), una pratica
standard quando si stima una media: un campione di questa dimensione e'
sufficiente per stimare il sentiment medio mensile con un margine di
errore contenuto, riducendo il tempo di calcolo a circa 1 ora.

Il modello restituisce un punteggio da 1 a 5 "stelle", che viene poi
normalizzato su una scala da -1 (molto negativo) a +1 (molto positivo).

Input:  reviews_giubileo_2025_pulito.csv
Output: sentiment_grezzo_campione.csv (dettaglio per singola recensione,
            usato anche per i test statistici)
        sentiment_trend_mensile_multilingua.csv (aggregato mensile,
            usato per il dashboard e le query di analisi)

Requisiti: pip install pandas transformers torch
"""

import time
import pandas as pd
from transformers import pipeline

INPUT_FILE = "../data/raw/reviews_giubileo_2025_pulito.csv"
CAMPIONE_MAX_PER_MESE = 200

print("Caricamento del modello di sentiment analysis multilingua...")
sentiment_pipe = pipeline(
    "sentiment-analysis",
    model="nlptown/bert-base-multilingual-uncased-sentiment"
)
print("Modello caricato.\n")

print(f"Carico {INPUT_FILE}...")
df = pd.read_csv(INPUT_FILE, parse_dates=["date"])
df = df[df["comments"].notna()]
df["anno_mese"] = df["date"].dt.to_period("M").astype(str)
print(f"Recensioni totali disponibili: {len(df):,}")

# Campionamento: per ogni mese, un massimo di 200 recensioni casuali
# (se un mese ne ha meno di 200 disponibili, le usa tutte)
pezzi_campione = []
for mese in df["anno_mese"].unique():
    gruppo = df[df["anno_mese"] == mese]
    n = min(len(gruppo), CAMPIONE_MAX_PER_MESE)
    pezzi_campione.append(gruppo.sample(n=n, random_state=42))  # seed fisso per riproducibilita'

df_campionato = pd.concat(pezzi_campione, ignore_index=True)
print(f"Recensioni nel campione: {len(df_campionato):,} "
      f"(su {df['anno_mese'].nunique()} mesi diversi)")

# Stima del tempo di elaborazione su un piccolo sotto-campione di prova
inizio_test = time.time()
_ = sentiment_pipe(df_campionato["comments"].astype(str).head(20).tolist(),
                    truncation=True, max_length=512)
durata_test = time.time() - inizio_test
stima_minuti = durata_test / 20 * len(df_campionato) / 60
print(f"Tempo stimato per l'intero campione: {stima_minuti:.1f} minuti\n")

# Elaborazione a blocchi (batch), pratica standard per modelli di deep
# learning: bilancia velocita' e uso di memoria
print("Avvio analisi sentiment sul campione...")
testi = df_campionato["comments"].astype(str).tolist()
risultati_label = []

BATCH = 32
for i in range(0, len(testi), BATCH):
    blocco = testi[i:i + BATCH]
    output = sentiment_pipe(blocco, truncation=True, max_length=512)
    risultati_label.extend([r["label"] for r in output])
    if (i // BATCH) % 10 == 0:
        print(f"  Elaborate {i + len(blocco):,} / {len(testi):,} recensioni...")

# Il modello restituisce etichette tipo "3 stars"; estraiamo il numero
# e lo normalizziamo su scala -1/+1 (1 stella = -1, 5 stelle = +1)
df_campionato["stelle"] = [int(l[0]) for l in risultati_label]
df_campionato["sentiment_score"] = (df_campionato["stelle"] - 3) / 2

# Salvataggio del dettaglio per singola recensione: serve sia come
# checkpoint (evita di perdere il lavoro se un passaggio successivo
# fallisce) sia come base per i test statistici, che richiedono
# osservazioni individuali e non solo medie gia' aggregate
df_campionato.to_csv("../data/processed/sentiment_grezzo_campione.csv", index=False)
print(f"\nSalvato sentiment_grezzo_campione.csv ({len(df_campionato):,} righe)")

# Aggregazione: sentiment medio per mese (trend generale citta')
trend_mensile = (
    df_campionato.groupby("anno_mese")
    .agg(sentiment_medio=("sentiment_score", "mean"),
         stelle_medie=("stelle", "mean"),
         numero_recensioni_campionate=("sentiment_score", "count"))
    .reset_index()
)
trend_mensile.to_csv("../data/processed/sentiment_trend_mensile_multilingua.csv", index=False)
print(f"Salvato sentiment_trend_mensile_multilingua.csv: {len(trend_mensile)} righe")
