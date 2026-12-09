# Calcolo degli hitting set minimali

Implementazione in Python di un algoritmo esatto per enumerare gli hitting set
minimali di una collezione finita di insiemi. Il progetto include strumenti per
convertire matrici, generare permutazioni, analizzare i risultati e misurare
tempi di esecuzione e uso delle risorse.

## Struttura

- `Codice sorgente/MHSProblem/MHSSolver/` — solver principale.
- `Codice sorgente/MHSProblem/MatrixConverter.py` — lettura e scrittura dei
  formati `.matrix` e `.mhs`.
- `Codice sorgente/MHSProblem/Permutator/` — generazione di permutazioni.
- `Codice sorgente/MHSProblem/Analyser/` — confronto e analisi delle soluzioni.
- `Codice sorgente/MHSProblem/AutomaticTesting/` — script per esperimenti e
  test automatici.
- `Codice sorgente/MHSProblem/Experimentation/` — analisi sperimentale e grafici.
- `Sperimentazione/` — matrici di benchmark e risultati di riferimento.

I file `.matrix` contengono matrici binarie con metadati di mappatura; il solver
scrive i risultati e le misure in un file `.mhs` con lo stesso nome base.

## Requisiti

È richiesto Python 3. Le dipendenze Python sono elencate in
[`requirements.txt`](requirements.txt). Dalla cartella principale del progetto,
installarle con:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Esecuzione del solver

Il solver riceve il nome del file senza estensione e il percorso della cartella
che contiene il `.matrix`. Questo esempio copia un benchmark in una cartella
temporanea, così da preservare i risultati versionati:

```powershell
$work = Join-Path $env:TEMP "mhs-run"
New-Item -ItemType Directory -Force $work | Out-Null
Copy-Item "Sperimentazione\NoPermutations\matrix\74181.007.matrix" $work
python "Codice sorgente\MHSProblem\MHSSolver\MHSSolver.py" 74181.007 $work
```

Il risultato viene scritto in `$work\74181.007.mhs`. Il solver elimina un
eventuale file `.mhs` con lo stesso nome nella cartella di input prima di
riscriverlo: usare una copia di lavoro se si vogliono conservare risultati
esistenti. L'enumerazione completa può richiedere tempo e memoria crescenti con
la dimensione dell'istanza.

## Nota sui documenti

La relazione e i relativi sorgenti non sono inclusi nella versione pubblica
perché riportano dati identificativi degli autori.
