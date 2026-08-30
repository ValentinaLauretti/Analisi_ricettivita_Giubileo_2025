"""
05_estrai_dati_ricettivita.py

Estrae, pulisce e valida i dati ufficiali sulla ricettivita' turistica
di Roma da due fonti:

  1. Roma Capitale (08_TURISMO_Dati_2025.xlsx, Tab.8.5): serie annuale
     di arrivi e presenze suddivisi per tipologia alberghiera ed
     extra-alberghiera - la fonte primaria per la segmentazione
     richiesta dalla domanda di analisi.
  2. ISTAT comunale (2_dati_comunali.xlsx, foglio mensile): serie
     mensile di arrivi e presenze per il Comune di Roma, usata per
     isolare con precisione la finestra del Giubileo e come fonte
     di controllo/benchmark rispetto a Roma Capitale.

NOTA METODOLOGICA - bug nella fonte originale:
le colonne di variazione percentuale del file Roma Capitale contengono
un errore per l'anno 2025 nelle colonne "Esercizi Complementari": il
valore risulta calcolato rispetto al 2023 anziche' al 2024 (probabile
formula non aggiornata correttamente nel file originale). Le variazioni
percentuali vengono quindi ricalcolate autonomamente da questo script
a partire dai valori assoluti, per tutte le colonne e tutti gli anni,
garantendo coerenza.

NOTA METODOLOGICA - discrepanza tra fonti:
i dati ISTAT e quelli di Roma Capitale (fonte EBTR) divergono in modo
sostanziale sugli arrivi assoluti (differenza fino al 70%), mentre le
presenze sono relativamente allineate tra le due fonti. L'ipotesi piu'
plausibile, emersa dall'analisi della permanenza media implicita nelle
due fonti (rispettivamente ~3,7 e ~2,3 giorni), e' una diversa
definizione di "arrivo" tra le due metodologie di rilevazione; non e'
stata reperita una nota metodologica ufficiale che lo confermi in modo
esplicito. Per questo motivo l'analisi privilegia le presenze e le
variazioni percentuali rispetto ai valori assoluti di arrivi.

Input:  08_TURISMO_Dati_2025.xlsx, 2_dati_comunali.xlsx
Output: roma_capitale_annuale.csv, istat_roma_mensile.csv

Requisiti: pip install pandas openpyxl
"""

import openpyxl
import pandas as pd

# =========================================================
# 1. ROMA CAPITALE - split alberghiero / extra-alberghiero (annuale)
# =========================================================
wb = openpyxl.load_workbook("../data/raw/08_TURISMO_Dati_2025.xlsx", read_only=True, data_only=True)
ws = wb["Tab.8.5"]
rows = list(ws.iter_rows(min_row=6, max_row=10, values_only=True))  # righe dati 2021-2025

righe_pulite = []
for r in rows:
    anno = r[0]
    if not isinstance(anno, int):
        continue
    righe_pulite.append({
        "anno": anno,
        "alberghiero_arrivi": r[1],
        "alberghiero_arrivi_var_pct": r[2],
        "alberghiero_presenze": r[3],
        "alberghiero_presenze_var_pct": r[4],
        "alberghiero_permanenza_media": r[5],
        "extra_alberghiero_arrivi": r[6],
        "extra_alberghiero_arrivi_var_pct": r[7],
        "extra_alberghiero_presenze": r[8],
        "extra_alberghiero_presenze_var_pct": r[9],
        "extra_alberghiero_permanenza_media": r[10],
    })

df_roma = pd.DataFrame(righe_pulite).sort_values("anno").reset_index(drop=True)

# Ricalcolo autonomo delle variazioni percentuali (correzione al bug
# scoperto nel file originale). I valori sono lasciati come frazione
# pura (es. 0.0196, non 1.96) per poter applicare correttamente il
# formato "Percentuale" in Excel/Power BI.
for colonna in ["alberghiero_arrivi", "alberghiero_presenze",
                "extra_alberghiero_arrivi", "extra_alberghiero_presenze"]:
    df_roma[colonna + "_var_pct"] = df_roma[colonna].pct_change()

# Colonne derivate: totale e quota di mercato di ciascun segmento
df_roma["totale_arrivi"] = df_roma["alberghiero_arrivi"] + df_roma["extra_alberghiero_arrivi"]
df_roma["totale_presenze"] = df_roma["alberghiero_presenze"] + df_roma["extra_alberghiero_presenze"]
df_roma["quota_alberghiero_arrivi_pct"] = (df_roma["alberghiero_arrivi"] / df_roma["totale_arrivi"]).round(4)
df_roma["quota_extra_alberghiero_arrivi_pct"] = (df_roma["extra_alberghiero_arrivi"] / df_roma["totale_arrivi"]).round(4)
df_roma["quota_alberghiero_presenze_pct"] = (df_roma["alberghiero_presenze"] / df_roma["totale_presenze"]).round(4)
df_roma["quota_extra_alberghiero_presenze_pct"] = (df_roma["extra_alberghiero_presenze"] / df_roma["totale_presenze"]).round(4)

df_roma.to_csv("../data/processed/roma_capitale_annuale.csv", index=False)
print("Salvato roma_capitale_annuale.csv")
print(df_roma[["anno", "alberghiero_presenze_var_pct", "extra_alberghiero_presenze_var_pct",
                "quota_alberghiero_presenze_pct", "quota_extra_alberghiero_presenze_pct"]])

# --- Controlli di qualita': Roma Capitale ---
print("\n--- Controlli di qualita': Roma Capitale ---")
colonne_numeriche = ["alberghiero_arrivi", "alberghiero_presenze",
                      "extra_alberghiero_arrivi", "extra_alberghiero_presenze"]

mancanti = df_roma[colonne_numeriche].isna().sum()
print("Valori mancanti per colonna:")
print(mancanti[mancanti > 0] if mancanti.sum() > 0 else "  Nessun valore mancante.")

for col in colonne_numeriche:
    if not pd.api.types.is_numeric_dtype(df_roma[col]):
        print(f"  ATTENZIONE: la colonna '{col}' non e' numerica come atteso!")
    if (df_roma[col] < 0).sum() > 0:
        print(f"  ATTENZIONE: valori negativi in '{col}' (impossibile per arrivi/presenze)")

print("Controlli Roma Capitale completati.")

# =========================================================
# 2. ISTAT COMUNALE - trend mensile Roma
# =========================================================
wb2 = openpyxl.load_workbook("../data/raw/2_dati_comunali.xlsx", read_only=True, data_only=True)
ws2 = wb2["Comunali Mensili | Monthly data"]

mesi_nomi = ["01", "02", "03", "04", "05", "06", "07", "08", "09", "10", "11", "12"]
righe_mensili = []

for i, r in enumerate(ws2.iter_rows(min_row=1, values_only=True)):
    if i < 4:
        continue
    if r[5] == "Roma":
        anno = r[0]
        arrivi_mesi = r[8:20]     # 12 colonne arrivi
        presenze_mesi = r[20:32]  # 12 colonne presenze
        for mese_num, (arr, pre) in zip(mesi_nomi, zip(arrivi_mesi, presenze_mesi)):
            righe_mensili.append({
                "anno": anno,
                "mese": mese_num,
                "anno_mese": f"{anno}-{mese_num}",
                "arrivi": arr,
                "presenze": pre,
            })

df_istat_mensile = pd.DataFrame(righe_mensili).sort_values("anno_mese").reset_index(drop=True)

# --- Controllo di coerenza interna: la somma dei 12 mesi deve
# coincidere con il totale annuale dichiarato nell'altro foglio dello
# stesso file (verifica di qualita' della fonte, non solo dello script) ---
print("\n--- Controlli di qualita': coerenza mensile vs annuale (ISTAT) ---")

wb_annuale = openpyxl.load_workbook("../data/raw/2_dati_comunali.xlsx", read_only=True, data_only=True)
ws_annuale = wb_annuale["Comunali annuali | Annual data"]

totali_annuali_dichiarati = {}
for i, r in enumerate(ws_annuale.iter_rows(min_row=1, values_only=True)):
    if i < 7:
        continue
    if r[5] == "Roma" and r[0] in (2022, 2023, 2024, 2025):
        totali_annuali_dichiarati[r[0]] = {"arrivi": r[10], "presenze": r[19]}

somma_mensile = df_istat_mensile.groupby("anno")[["arrivi", "presenze"]].sum()

for anno, dichiarati in totali_annuali_dichiarati.items():
    arrivi_somma = somma_mensile.loc[anno, "arrivi"]
    presenze_somma = somma_mensile.loc[anno, "presenze"]
    ok_arrivi = "OK" if arrivi_somma == dichiarati["arrivi"] else "NON COINCIDE"
    ok_presenze = "OK" if presenze_somma == dichiarati["presenze"] else "NON COINCIDE"
    print(f"Anno {anno}: arrivi somma mesi={arrivi_somma:,} vs annuale dichiarato={dichiarati['arrivi']:,} -> {ok_arrivi}")
    print(f"          presenze somma mesi={presenze_somma:,} vs annuale dichiarato={dichiarati['presenze']:,} -> {ok_presenze}")

print("\nControlli ISTAT completati.")

df_istat_mensile.to_csv("../data/processed/istat_roma_mensile.csv", index=False)
print(f"\nSalvato istat_roma_mensile.csv: {len(df_istat_mensile)} righe")

# =========================================================
# 3. ISTAT ANNUALE PER SEGMENTO (alberghiero / extra-alberghiero)
# =========================================================
# Estrae dallo stesso foglio "Comunali annuali" anche la suddivisione
# per tipologia, usata per confrontare i tassi di crescita per segmento
# con quelli di Roma Capitale (vedi nota metodologica nel README sulla
# divergenza tra le due fonti, concentrata nell'extra-alberghiero).
righe_istat_segmento = []
for i, r in enumerate(ws_annuale.iter_rows(min_row=1, values_only=True)):
    if i < 7:
        continue
    if r[5] == "Roma" and r[0] in (2022, 2023, 2024, 2025):
        righe_istat_segmento.append({
            "anno": r[0],
            "alberghiero_arrivi": r[13],
            "alberghiero_presenze": r[22],
            "extra_alberghiero_arrivi": r[16],
            "extra_alberghiero_presenze": r[25],
        })

df_istat_segmento = pd.DataFrame(righe_istat_segmento).sort_values("anno").reset_index(drop=True)

for colonna in ["alberghiero_arrivi", "alberghiero_presenze",
                "extra_alberghiero_arrivi", "extra_alberghiero_presenze"]:
    df_istat_segmento[colonna + "_var_pct"] = df_istat_segmento[colonna].pct_change()

df_istat_segmento.to_csv("../data/processed/istat_roma_annuale_segmento.csv", index=False)
print(f"\nSalvato istat_roma_annuale_segmento.csv: {len(df_istat_segmento)} righe")

# --- Controllo di coerenza: alberghiero + extra-alberghiero deve
# coincidere con il totale gia' validato sopra ---
print("\n--- Controlli di qualita': coerenza segmento vs totale (ISTAT annuale) ---")
for _, riga in df_istat_segmento.iterrows():
    anno = riga["anno"]
    somma_segmenti = riga["alberghiero_presenze"] + riga["extra_alberghiero_presenze"]
    totale_dichiarato = totali_annuali_dichiarati.get(anno, {}).get("presenze")
    if totale_dichiarato is not None:
        ok = "OK" if somma_segmenti == totale_dichiarato else "NON COINCIDE"
        print(f"Anno {anno}: alberghiero+extra presenze={somma_segmenti:,} vs totale dichiarato={totale_dichiarato:,} -> {ok}")

# =========================================================
# 4. CONFRONTO TRA FONTI: Roma Capitale vs ISTAT, per segmento
# =========================================================
# File compatto, pensato per il grafico di confronto nella dashboard
# (pagina "Confronto fonti / Note metodologiche").
confronto = []
for _, riga in df_roma.iterrows():
    confronto.append({
        "anno": int(riga["anno"]), "fonte": "Roma Capitale",
        "alberghiero_var_pct": riga["alberghiero_presenze_var_pct"],
        "extra_alberghiero_var_pct": riga["extra_alberghiero_presenze_var_pct"],
    })
for _, riga in df_istat_segmento.iterrows():
    confronto.append({
        "anno": int(riga["anno"]), "fonte": "ISTAT",
        "alberghiero_var_pct": riga["alberghiero_presenze_var_pct"],
        "extra_alberghiero_var_pct": riga["extra_alberghiero_presenze_var_pct"],
    })

df_confronto = pd.DataFrame(confronto).sort_values(["anno", "fonte"]).reset_index(drop=True)
df_confronto.to_csv("../data/processed/confronto_fonti_ricettivita.csv", index=False)
print(f"\nSalvato confronto_fonti_ricettivita.csv: {len(df_confronto)} righe")
print(df_confronto[df_confronto["anno"] == 2025].to_string(index=False))
