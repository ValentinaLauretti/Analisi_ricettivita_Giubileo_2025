"""
04_aggiungi_periodo.py

Aggiunge una colonna 'periodo' ai file di sentiment aggregato, classificando
ogni mese come pre-Giubileo, Giubileo o post-Giubileo in base alle date
ufficiali di apertura e chiusura della Porta Santa (Giubileo 2025):
apertura 24 dicembre 2024, chiusura 6 gennaio 2026.

Questa colonna e' il fondamento per tutti i confronti pre/durante Giubileo
usati nell'analisi (dashboard, query SQL, test statistici).

Input/Output (il file viene aggiornato con la nuova colonna):
    sentiment_trend_mensile_multilingua.csv

Requisiti: pip install pandas
"""

import pandas as pd

INIZIO_GIUBILEO = pd.Timestamp("2024-12-24")
FINE_GIUBILEO = pd.Timestamp("2026-01-06")


def assegna_periodo(anno_mese_str):
    """Classifica una stringa 'YYYY-MM' rispetto alla finestra del Giubileo."""
    data = pd.Timestamp(anno_mese_str + "-01")
    if data < INIZIO_GIUBILEO.to_period("M").to_timestamp():
        return "pre-Giubileo"
    elif data <= FINE_GIUBILEO.to_period("M").to_timestamp():
        return "Giubileo"
    else:
        return "post-Giubileo"


file_da_aggiornare = [
    "../data/processed/sentiment_trend_mensile_multilingua.csv",
]

for nome_file in file_da_aggiornare:
    print(f"Elaboro {nome_file}...")
    df = pd.read_csv(nome_file)
    df["periodo"] = df["anno_mese"].apply(assegna_periodo)
    df.to_csv(nome_file, index=False)
    print("Distribuzione periodi:")
    print(df["periodo"].value_counts().to_string())
    print()

print("Completato: il file ha ora la colonna 'periodo'.")
