"""
02_pulisci_testo.py

Pulisce il testo delle recensioni prima dell'analisi del sentiment.
Il dataset Inside Airbnb presenta alcune criticita' tipiche dei testi
generati da piattaforme multilingua che vanno gestite prima di qualsiasi
elaborazione NLP:

  1. Testo tradotto duplicato: alcune recensioni riportano lo stesso
     contenuto due volte, in due lingue diverse (es. "(Translated by
     Google) ... (Original) ..."), che raddoppierebbe artificialmente
     il peso di quella recensione nell'analisi.
  2. Tag HTML residui (<br/>, entita' come &amp;) dall'esportazione dati.
  3. Recensioni "di sistema" generate automaticamente dalla piattaforma
     (es. cancellazioni), che non riflettono un'opinione reale
     dell'ospite e andrebbero escluse dal calcolo del sentiment.
  4. Righe duplicate esatte.

Input:  reviews_giubileo_2025.csv
Output: reviews_giubileo_2025_pulito.csv

Requisiti: pip install pandas
"""

import re
import pandas as pd

INPUT_FILE = "../data/raw/reviews_giubileo_2025.csv"
OUTPUT_FILE = "../data/raw/reviews_giubileo_2025_pulito.csv"

print(f"Carico {INPUT_FILE}...")
df = pd.read_csv(INPUT_FILE, parse_dates=["date"])
df = df[df["comments"].notna()].copy()
print(f"Righe iniziali: {len(df):,}")


def pulisci_testo(testo):
    """Rimuove traduzioni duplicate, tag HTML e spazi superflui da un testo."""
    testo = str(testo)

    # Tiene solo la parte tradotta, scarta il testo originale ripetuto
    testo = re.split(r"\(Original\)", testo, flags=re.IGNORECASE)[0]
    testo = re.sub(r"\(Translated by Google\)", "", testo, flags=re.IGNORECASE)

    # Rimuove tag HTML ed entita' comuni
    testo = re.sub(r"<br\s*/?>", " ", testo)
    testo = re.sub(r"<[^>]+>", " ", testo)
    testo = testo.replace("&amp;", "&").replace("&quot;", '"').replace("&#39;", "'")

    # Normalizza gli spazi bianchi
    testo = re.sub(r"\s+", " ", testo).strip()

    return testo


df["comments"] = df["comments"].apply(pulisci_testo)

# Esclude le recensioni generate automaticamente dalla piattaforma
# (non rappresentano un'opinione reale dell'ospite)
frasi_di_sistema = [
    "automated posting",
    "canceled this reservation",
    "cancelled this reservation",
    "reservation was canceled",
]
pattern_sistema = "|".join(frasi_di_sistema)
maschera_sistema = df["comments"].str.contains(pattern_sistema, case=False, na=False)
print(f"Recensioni di sistema rimosse: {maschera_sistema.sum():,}")
df = df[~maschera_sistema]

# Esclude testi troppo corti (rimasti vuoti o quasi dopo la pulizia)
df = df[df["comments"].str.len() > 3]

# Rimuove duplicati esatti (stesso alloggio, stesso testo)
prima = len(df)
df = df.drop_duplicates(subset=["listing_id", "comments"])
print(f"Duplicati esatti rimossi: {prima - len(df):,}")

print(f"Righe finali dopo pulizia: {len(df):,}")

df.to_csv(OUTPUT_FILE, index=False)
print(f"File salvato: {OUTPUT_FILE}")
