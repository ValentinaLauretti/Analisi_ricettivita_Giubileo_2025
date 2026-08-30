# Il Giubileo 2025 e la domanda ricettiva di Roma

Il Giubileo 2025 (Porta Santa aperta dal 24 dicembre 2024 al 6 gennaio
2026) è un evento su scala eccezionale per Roma, con un forte richiamo
di pellegrini e turisti. Questo progetto analizza se e come questo
evento abbia modificato la domanda ricettiva della città e l'esperienza
degli ospiti, usando dati ufficiali di turismo e recensioni Airbnb. È un progetto end-to-end che copre
l'intero ciclo di analisi — raccolta, pulizia, analisi, visualizzazione
— con Excel, SQL, Python e Power BI.

## Domande di analisi

1. **Il Giubileo ha modificato la domanda ricettiva di Roma rispetto al
   trend preesistente? Quali segmenti — alberghiero ed extra-alberghiero
   — ne hanno beneficiato maggiormente?**
2. **Come si è evoluta la guest experience durante il Giubileo, rispetto
   al periodo precedente?**

## Fonti dati e perché sono state scelte

| Fonte | Contenuto | Perché questa fonte |
|---|---|---|
| Roma Capitale, Annuario Statistico (Cap. 8 Turismo) | Arrivi/presenze annuali, per tipologia alberghiera/extra-alberghiera, 2021-2025 | Unica fonte che scende al dettaglio di segmento richiesto dalla domanda 1 |
| ISTAT | Arrivi/presenze mensili, Comune di Roma, 2022-2025 | Roma Capitale pubblica solo dati annuali; ISTAT permette di isolare la finestra Giubileo mese per mese |
| Inside Airbnb — Roma | Testo e data di ogni recensione, 2023-2026 | Unica fonte con dati testuali analizzabili per il sentiment degli ospiti |

**Nota sui file mancanti:** il dataset originale delle recensioni
(`reviews.csv`) non è incluso in questo repository — va scaricato da
[insideairbnb.com/rome](https://insideairbnb.com/rome/) (sezione
"reviews.csv.gz", listing Roma) e posizionato **in locale, sul proprio
computer**, dentro `data/raw/`, per poter eseguire gli script.
Eseguendo gli script dalla cartella `scripts/`, `01_filtra_reviews.py`
genera `reviews_giubileo_2025.csv` e `02_pulisci_testo.py` genera
`reviews_giubileo_2025_pulito.csv`, entrambi salvati in `data/raw/`.

## Metodologia

Il progetto segue il ciclo completo di analisi: raccolta e validazione
dati, pulizia, calcolo di KPI (variazione percentuale anno su anno,
quota di mercato alberghiero/extra-alberghiero, sentiment medio per
periodo), test statistico, visualizzazione. Il nucleo dell'elaborazione è in Python. Excel/Power Query è stato usato
per l'ispezione esplorativa iniziale dei file e per verificare la
formattazione dei dati puliti. I CSV puliti sono poi organizzati in un
database SQLite (`progetto_giubileo.db`), interrogabile con le query in
`sql/02_query_analisi.sql`, che rispondono alle due domande di analisi
direttamente in SQL; la tabella ISTAT mensile viene inoltre arricchita
con la variazione percentuale anno su anno, calcolata in SQL
confrontando ogni riga con la riga dello stesso mese dell'anno
precedente. Power BI è il livello finale di visualizzazione, collegato
direttamente ai CSV puliti per costruire la dashboard.

**Un principio applicato in tutto il progetto:** ogni confronto
temporale (crescita ricettività, sentiment) mette a paragone lo stesso
mese con l'anno precedente, non periodi di lunghezza diversa — la scelta
che permette il confronto più affidabile possibile tra due momenti
diversi.
[Approfondimento nella nota a fine sezione.](#nota-sulla-stagionalità)

### 1. Sentiment analysis (recensioni Airbnb)

| Script | Cosa fa |
|---|---|
| `01_filtra_reviews.py` | Filtra le recensioni sulla finestra 2023-2026 |
| `02_pulisci_testo.py` | Rimuove traduzioni duplicate, testo di sistema, duplicati |
| `03_analisi_sentiment.py` | Calcola il sentiment con un modello NLP multilingua, su un campione statistico |
| `04_aggiungi_periodo.py` | Classifica ogni mese come pre-Giubileo / Giubileo |

Il modello (`nlptown/bert-base-multilingual-uncased-sentiment`) gestisce
più lingue europee, a differenza di librerie più semplici come VADER
(solo inglese). Per contenere i tempi di calcolo — l'intero dataset
avrebbe richiesto ~32 ore su CPU — si usa un campione di massimo 200
recensioni per mese, sufficiente a stimare una media affidabile.

### 2. Dati di ricettività (Roma Capitale / ISTAT)

`05_estrai_dati_ricettivita.py` estrae le tabelle chiave dai file Excel
ufficiali e produce quattro file:

| Output | Contenuto |
|---|---|
| `roma_capitale_annuale.csv` | Arrivi/presenze per segmento, Roma Capitale, 2021-2025 — usato nei primi due grafici della dashboard |
| `istat_roma_mensile.csv` | Arrivi/presenze mensili totali, ISTAT, 2022-2025 |
| `istat_roma_annuale_segmento.csv` | Arrivi/presenze per segmento, ISTAT, 2022-2025 (file di supporto, non usato direttamente in dashboard) |
| `confronto_fonti_ricettivita.csv` | Variazioni percentuali di Roma Capitale e ISTAT affiancate — usato nel terzo grafico della dashboard |

Lo script include controlli automatici di qualità: assenza di valori
mancanti o negativi, coerenza tra la somma dei 12 mesi ISTAT e il totale
annuale dichiarato nello stesso file, e coerenza tra la somma
alberghiero+extra-alberghiero e il totale (sempre verificate).

### 3. Database e query SQL

I CSV puliti sono caricati in SQLite (`progetto_giubileo.db`).
`sql/01_preparazione_database.sql` aggiunge la variazione percentuale
anno su anno ai dati mensili ISTAT; `sql/02_query_analisi.sql` contiene
le query che rispondono alle due domande di analisi.

### 4. Test statistico

`06_test_statistico_sentiment.py` verifica con un t-test se la
differenza di sentiment tra i due periodi è un segnale reale o rientra
nella normale variabilità campionaria.

### 5. Dashboard

`dashboard/progetto_giubileo.pbix`, tre pagine: domanda ricettiva
(Roma Capitale), sentiment analysis, e confronto tra fonti (Roma
Capitale vs ISTAT sulla crescita per segmento).

---

###### Nota sulla stagionalità

Confrontare due periodi di lunghezza diversa (es. 23 mesi pre-Giubileo
contro 14 mesi di Giubileo) è rischioso: il periodo più lungo copre una
combinazione di mesi diversa da quello più corto (es. il periodo di 14
mesi contiene due volte dicembre e gennaio, avendo superato un anno
intero). Se i due periodi hanno un mix diverso di mesi "alti" e "bassi"
per il turismo, la differenza tra le loro medie rifletterebbe in parte
solo questo squilibrio, non un vero cambiamento nel tempo. Confrontando
invece lo stesso mese con l'anno precedente (es. marzo 2025 con marzo
2024), la stagionalità dei due termini di paragone è sempre identica,
ed è più corretto attribuire un'eventuale differenza a un cambiamento
reale.

## Risultati

### Ricettività: l'extra-alberghiero cresce di più, ma l'entità resta incerta

| Anno | Alberghiero (presenze, YoY) | Extra-alberghiero (presenze, YoY) |
|---|---|---|
| 2023 | +46,1% | +34,2% |
| 2024 | +3,9% | +5,9% |
| **2025 (Giubileo)** | **+2,0%** | **+4,5%** |

*(tabella basata su Roma Capitale; per il confronto con ISTAT vedi sotto)*

Le due fonti disponibili concordano su due punti: l'alberghiero è
cresciuto poco nel 2025 (Roma Capitale +2,0%, ISTAT +1,6% — coerenti tra
loro), e l'extra-alberghiero è cresciuto più dell'alberghiero in
entrambe le fonti. Ma non concordano su **quanto**: a livello aggregato,
la crescita totale delle presenze 2025 risulta +2,9% secondo Roma
Capitale e +18,0% secondo ISTAT — uno scarto enorme, quasi interamente
riconducibile all'extra-alberghiero (+4,5% Roma Capitale contro +51,5%
ISTAT; dettaglio nella nota metodologica più sotto).

**Conclusione:** il progetto può affermare con sicurezza che
l'extra-alberghiero ha beneficiato più dell'alberghiero della domanda
del 2025, un risultato confermato da entrambe le fonti indipendentemente
dalla loro divergenza sui numeri assoluti. Non può invece quantificare
con certezza l'entità di questa crescita, né stabilire se sia
attribuibile al Giubileo, alla prosecuzione di un trend di mercato già
in corso, o a un cambiamento nella copertura statistica delle fonti
stesse (es. l'emersione di strutture in seguito all'obbligo di CIN per
gli affitti brevi, introdotto nel 2024).

### Guest experience: nessun cambiamento dimostrabile

| Periodo | Sentiment medio (scala -1/+1) |
|---|---|
| Pre-Giubileo | 0,835 |
| Giubileo | 0,844 |

Un t-test a due campioni indipendenti (Welch, p=0,090) indica che questa
differenza **non è statisticamente significativa** (soglia convenzionale
p<0,05): non si può escludere che sia dovuta al caso. La guest
experience risulta quindi stabile durante il periodo del Giubileo — un
segnale di tenuta del sistema ricettivo, non un miglioramento
dimostrato. Dettaglio del test in
`data/processed/risultato_test_statistico.txt`.

## Scoperte metodologiche

- **Bug nel file ufficiale di Roma Capitale**: la colonna di variazione
  percentuale 2025 per l'extra-alberghiero risultava calcolata contro il
  2023 anziché il 2024 (+10,6% dichiarato contro +4,5% ricalcolato).
  Probabile errore di formula non aggiornata nel file originale dopo
  l'inserimento della nuova riga annuale. Tutte le variazioni
  percentuali del progetto sono ricalcolate autonomamente dai valori
  assoluti, non lette dal file originale.
- **Discrepanza tra fonti ISTAT e Roma Capitale**: gli arrivi 2025
  secondo Roma Capitale (22,97M) sono quasi il doppio di quelli ISTAT
  (13,48M), ma le presenze sono relativamente allineate tra le due fonti
  (52,9M contro 50,4M). Dividendo presenze per arrivi si ottiene la
  permanenza media implicita: circa 3,7 giorni secondo ISTAT, circa 2,3
  giorni secondo Roma Capitale — uno scarto troppo ampio per essere
  spiegato da semplice sotto-copertura statistica, che indica più
  probabilmente una diversa definizione di "arrivo" tra le due fonti
  (non confermata da una nota metodologica ufficiale reperita). Per
  questo l'analisi si basa su presenze e variazioni percentuali, non sui
  valori assoluti di arrivi.
- **Le due fonti divergono anche sui tassi di crescita, non solo sui
  livelli — concentrata nell'extra-alberghiero**: a livello aggregato,
  la crescita 2025 delle presenze totali è +2,9% secondo Roma Capitale
  contro +18,0% secondo ISTAT. Scomponendo per segmento, l'alberghiero è
  coerente tra le due fonti (Roma Capitale +2,0%, ISTAT +1,6%), mentre
  l'extra-alberghiero mostra uno scarto enorme (Roma Capitale +4,5%,
  ISTAT +51,5%) — quasi tutta la divergenza sul totale deriva da questo
  segmento. Entrambe le fonti concordano sulla direzione (l'extra-
  alberghiero cresce più dell'alberghiero) ma non sull'entità. Una
  possibile spiegazione è l'introduzione dell'obbligo di Codice
  Identificativo Nazionale (CIN) per gli affitti brevi nel 2024, che
  potrebbe aver portato ISTAT a intercettare improvvisamente più
  strutture extra-alberghiere già esistenti ma prima non censite,
  gonfiando il tasso di crescita misurato senza che corrisponda a un
  reale aumento della domanda; non è stato possibile verificarlo con i
  dati disponibili. Entrambi i confronti sono allo stesso livello
  geografico (Comune di Roma), escludendo una spiegazione legata alla
  provincia. Dettaglio completo, per anno e segmento, in
  `data/processed/confronto_fonti_ricettivita.csv`, generato da
  `05_estrai_dati_ricettivita.py` insieme agli altri output — non è un
  calcolo estemporaneo, ma parte della pipeline riproducibile.

## Limiti e ambiti volutamente esclusi

- **Causalità non dimostrabile**: la coincidenza temporale con il
  Giubileo non implica che il Giubileo ne sia la causa; l'analisi è
  osservazionale, non un esperimento controllato.
- **Segmentazione per quartiere e tipo di alloggio, scartata**: è stata
  testata una segmentazione più fine (recensioni Airbnb per quartiere ×
  tipo di stanza), ma abbandonata perché in molti segmenti il campione
  era troppo piccolo per un confronto affidabile (in alcuni casi solo 2
  mesi su 14 con dati sufficienti), con rischio concreto di percentuali
  di crescita costruite su rumore statistico più che su un segnale reale.
- **Periodo post-Giubileo non incluso nei confronti principali**: il
  dataset copre un solo mese dopo la chiusura ufficiale (gennaio 2026),
  insufficiente per un confronto statisticamente solido.
- **Sentiment stimato su un campione**, non sull'intero volume di
  recensioni, per vincoli di tempo di calcolo del modello NLP; il
  campionamento è comunque stratificato per mese, con almeno 200
  osservazioni dove disponibili.

## Come riprodurre l'analisi

```bash
pip install -r requirements.txt
```

1. Scaricare `reviews.csv` da Inside Airbnb Roma
2. Eseguire in ordine: `01_filtra_reviews.py` → `02_pulisci_testo.py` →
   `03_analisi_sentiment.py` → `04_aggiungi_periodo.py` →
   `05_estrai_dati_ricettivita.py` → `06_test_statistico_sentiment.py`
3. Importare i CSV di `data/processed/` in un nuovo database SQLite con
   [DB Browser for SQLite](https://sqlitebrowser.org/)
4. Eseguire `sql/01_preparazione_database.sql`, poi le query in
   `sql/02_query_analisi.sql`
5. Aprire `dashboard/progetto_giubileo.pbix` in Power BI Desktop

## Struttura del repository

```
data/raw/          File Excel originali (Roma Capitale, ISTAT)
data/processed/    CSV puliti, confronto tra fonti, risultato del test statistico
scripts/           Script Python, in ordine di esecuzione
sql/               Query SQL e database SQLite
dashboard/         File Power BI e screenshot del report
```

## Strumenti

Excel / Power Query · SQLite / DB Browser · Python (pandas, scipy,
transformers) · Power BI Desktop
