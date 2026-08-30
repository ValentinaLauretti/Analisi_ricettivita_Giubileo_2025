"""
06_test_statistico_sentiment.py

Verifica se la differenza di sentiment osservata tra il periodo
pre-Giubileo e il periodo Giubileo e' statisticamente significativa,
o se rientra nella normale variabilita' campionaria.

Utilizza il dettaglio a livello di singola recensione
(sentiment_grezzo_campione.csv) anziche' le medie mensili gia'
aggregate, perche' un test statistico ha bisogno di osservazioni
individuali per stimare correttamente la variabilita' interna a
ciascun gruppo.

Si usa il t-test di Welch (varianze non assunte uguali tra i due
gruppi), scelta piu' prudente quando, come in questo caso, i due
campioni hanno numerosita' molto diversa (periodo pre-Giubileo piu'
lungo del periodo Giubileo).

NOTA: la media di sentiment calcolata qui su singole recensioni puo'
differire lievemente (nell'ordine di pochi millesimi) da quella
mostrata nel dashboard, calcolata come media dei valori gia' aggregati
per mese. La differenza deriva dal fatto che i due mesi di confine
della finestra Giubileo (dicembre 2024 e gennaio 2026) sono "parziali"
e contengono meno recensioni degli altri mesi; una media di medie
mensili pesa ogni mese allo stesso modo, mentre una media sulle
singole recensioni pesa naturalmente di piu' i mesi con piu' dati.
Entrambi i calcoli sono corretti per lo scopo a cui sono destinati.

Input:  sentiment_grezzo_campione.csv
Output: risultato_test_statistico.txt

Requisiti: pip install pandas scipy
"""

import pandas as pd
from scipy import stats

INPUT_FILE = "../data/processed/sentiment_grezzo_campione.csv"
OUTPUT_FILE = "../data/processed/risultato_test_statistico.txt"

df = pd.read_csv(INPUT_FILE, parse_dates=["date"])

INIZIO_GIUBILEO = pd.Timestamp("2024-12-24")
FINE_GIUBILEO = pd.Timestamp("2026-01-06")


def assegna_periodo(data):
    if data < INIZIO_GIUBILEO:
        return "pre-Giubileo"
    elif data <= FINE_GIUBILEO:
        return "Giubileo"
    else:
        return "post-Giubileo"


df["periodo"] = df["date"].apply(assegna_periodo)

pre = df[df["periodo"] == "pre-Giubileo"]["sentiment_score"]
giu = df[df["periodo"] == "Giubileo"]["sentiment_score"]

t_stat, p_value = stats.ttest_ind(giu, pre, equal_var=False)

righe_report = [
    "TEST STATISTICO: sentiment pre-Giubileo vs Giubileo",
    "=" * 55,
    "",
    f"Recensioni pre-Giubileo: n = {len(pre)}",
    f"  Media: {pre.mean():.4f}",
    f"  Deviazione standard: {pre.std():.4f}",
    "",
    f"Recensioni Giubileo: n = {len(giu)}",
    f"  Media: {giu.mean():.4f}",
    f"  Deviazione standard: {giu.std():.4f}",
    "",
    f"Differenza tra le medie: {giu.mean() - pre.mean():.4f}",
    "",
    "Welch's t-test (due campioni indipendenti, varianze non assunte uguali):",
    f"  t-statistic = {t_stat:.4f}",
    f"  p-value = {p_value:.4f}",
    "",
    "Interpretazione (soglia di significativita' convenzionale: 0.05):",
]

if p_value < 0.05:
    righe_report.append(
        "  p-value < 0.05 -> la differenza e' statisticamente significativa."
    )
else:
    righe_report.append(
        "  p-value >= 0.05 -> la differenza NON e' statisticamente "
        "significativa: non si puo' escludere che sia dovuta al caso. "
        "La guest experience risulta quindi sostanzialmente stabile tra "
        "i due periodi, senza un cambiamento dimostrabile con sicurezza."
    )

report = "\n".join(righe_report)
print(report)

with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
    f.write(report)

print(f"\nReport salvato in: {OUTPUT_FILE}")
