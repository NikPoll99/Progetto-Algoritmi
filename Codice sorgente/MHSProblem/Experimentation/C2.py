import json
import pandas as pd
import os
import matplotlib.pyplot as plt
import re
import sys
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import PolynomialFeatures
import json
import re
import pandas as pd
import matplotlib.pyplot as plt
import os

def parse_file(file_path):
    """
    Parsea il file di input, estrae le informazioni richieste e crea un DataFrame con i dati pertinenti.
    
    Args:
        file_path (str): Il percorso del file da cui estrarre i dati.
    
    Returns:
        pd.DataFrame: DataFrame con i dati estratti e calcolati.
    """
    with open(file_path, 'r') as file:
        lines = file.readlines()
    
    # Estrai N (dimensione della matrice)
    shape_line = next(line for line in lines if line.startswith(";;; Input matrix shape"))
    shape_match = re.search(r"\((\d+)", shape_line)
    if shape_match:
        N = int(shape_match.group(1))
    
    # Estrai M'
    shape_line2 = next(line for line in lines if line.startswith(";;; |M'|"))
    match = re.search(r'\|M\'\|\s*:\s*(\d+)', shape_line2)
    if match:
        M1 = int(match.group(1))

    # Estrai MeanNumCellsEq1PerRow
    shape_line3 = next(line for line in lines if line.startswith(";;; MeanNumCellsEq1PerRow"))
    match = re.search(r'\s*:\s*(\d+)', shape_line3)
    if match:
        MeanNumCellsEq1PerRow = int(match.group(1))

    # Estrai MaxNumCellsEq1PerRow
    shape_line4 = next(line for line in lines if line.startswith(";;; MaxNumCellsEq1PerRow"))
    match = re.search(r'\s*:\s*(\d+)', shape_line4)
    if match:
        MaxNumCellsEq1PerRow = int(match.group(1))

    # Estrai GlobalNumCellsEq1
    shape_line5 = next(line for line in lines if line.startswith(";;; GlobalNumCellsEq1"))
    match = re.search(r'\s*:\s*(\d+)', shape_line5)
    if match:
        GlobalNumCellsEq1 = int(match.group(1))
    
    # Estrai i dati delle misurazioni
    measurements_index = next(i for i, line in enumerate(lines) if line.startswith(";;; Measurements data"))
    measurements_data = lines[measurements_index + 1].strip()[4:].replace("\'","\"") # sostituzione per JSON
    data = json.loads(measurements_data)

    # Crea un DataFrame vuoto
    df = pd.DataFrame()
    # Appiattisci il dizionario annidato e aggiungi al DataFrame
    for key, value in data.items():
        for metric, measurements in value.items():
            for stat, val in measurements.items():
                df = df._append({'category': key, 'metric': metric, 'stat': stat, 'value': val}, ignore_index=True)
    
    # Estrai i valori di elapsed_time per le varie categorie
    elapsed_time_execute = df[(df['metric'] == 'elapsed_time') & (df['stat'] == 'mean')]
    elapsed_time_execute = elapsed_time_execute.iloc[0]['value'] 

    elapsed_time_merge = data['merge_ordinato']['elapsed_time']
    elapsed_time_generate = data['generate_children']['elapsed_time']
    
    mem_usage_mean = data['__GLOBAL']['mem_usage']['mean']
    mem_usage_max = data['__GLOBAL']['mem_usage']['max']
    cpu_usage_mean = data['__GLOBAL']['cpu_usage']['mean']

    # Crea un DataFrame con le informazioni estratte e calcolate
    plot_df = pd.DataFrame({
        'NxM1': [N*M1],
        "M1": [M1],
        "N": [N],
        "MeanNumCellsEq1PerRow":[MeanNumCellsEq1PerRow],
        "MaxNumCellsEq1PerRow":[MaxNumCellsEq1PerRow],
        "GlobalNumCellsEq1Normalized":GlobalNumCellsEq1/N*M1,
        "GlobalNumCellsEq1Weighted":((MeanNumCellsEq1PerRow*GlobalNumCellsEq1)/N*M1)*0.8+((MaxNumCellsEq1PerRow*GlobalNumCellsEq1)/N*M1)*0.2,
        'elapsed_time_execute': [elapsed_time_execute],
        'elapsed_time_merge': [elapsed_time_merge], # è un dizionario di valori (min, mean, max)
        'elapsed_time_generate': [elapsed_time_generate], # è un dizionario di valori (min, mean, max)
        'mem_usage_mean':[mem_usage_mean],
        'mem_usage_max':[mem_usage_max],
        'cpu_usage':[cpu_usage_mean]
    })
    return plot_df

def plot_elapsed_time(final_df, directory_path):
    """
    Crea e salva un grafico della media del tempo di esecuzione in base alla dimensione dell'input.
    
    Args:
        final_df (pd.DataFrame): DataFrame con i dati da visualizzare.
        directory_path (str): Percorso della directory in cui salvare il grafico.
    """
    plt.figure(figsize=(10, 6))

    plt.plot(final_df['M1'], final_df['elapsed_time_execute'], linestyle='-', color='gray')  # linea di base

    """
    I SEGUENTI GRAFICI SONO PALESATI SOLO A SCOPO VISIVO PER AVERE UN RAFFRONTO CON I POSSIBILI E VARI ANDAMENTI
    __________________________________________________________________________________________________________
    """
    x = np.linspace(0, 58, 200)
    y = x
    plt.plot(x, y, linestyle='-', color='red', label="y=x")  # linea di base
    y = x**2 / 100
    plt.plot(x, y, linestyle='-', color='blue', label="y=x^2")  # linea di base
    y = 2**x / (1e15) / 5
    plt.plot(x, y, linestyle='-', color='green', label="y=2^x")  # linea di base
    """
     __________________________________________________________________________________________________________
    """

    # Aggiungi i punti con i loro colori e etichette
    for i, (x, y) in enumerate(zip(final_df['M1'], final_df['elapsed_time_execute'])):
        plt.plot(x, y, marker='s', linestyle='')

    plt.grid(True)
    plt.legend(title="Asymptotic Functions")

    plt.xlabel('M\'')
    plt.ylabel('Mean Elapsed Time')
    plt.title('Elapsed Time Mean vs Input Size')
    
    # Salva il grafico
    plt.savefig(os.path.join(directory_path, "plot_elapsed_VS_inputsize.png"), format='png')

def plot_mem_usage(final_df, directory_path):
    """
    Crea e salva un grafico dell'uso massimo della memoria in base alla normalizzazione di GlobalNumCellsEq1.
    
    Args:
        final_df (pd.DataFrame): DataFrame con i dati da visualizzare.
        directory_path (str): Percorso della directory in cui salvare il grafico.
    """
    plt.figure(figsize=(10, 6))

    plt.plot(final_df['GlobalNumCellsEq1Normalized'], final_df['mem_usage_max'], linestyle='-', color='gray')  # linea di base

    maxmem = max(final_df['mem_usage_max'])
    x = [final_df['GlobalNumCellsEq1Normalized'].iloc[0], final_df['GlobalNumCellsEq1Normalized'].iloc[-1]]
    y = [maxmem, maxmem]

    plt.plot(x, y, linestyle='-', color='red', label="mem_usage_max=~"+str(round(maxmem,2))+"Mb")  # linea di base

    # Aggiungi i punti con i loro colori e etichette
    for i, (x, y) in enumerate(zip(final_df['GlobalNumCellsEq1Normalized'], final_df['mem_usage_max'])):
        plt.plot(x, y, marker='s', linestyle='')

    plt.grid(True)
    plt.legend(title="")

    plt.xlabel('GlobalNumCellsEq1Normalized')
    plt.ylabel('Mem Usage max ')
    plt.title('Mem Usage Max vs GlobalNumCellsEq1Normalized')
    
    # Salva il grafico
    plt.savefig(os.path.join(directory_path, "plot_mem_usage_max_VS_inputsize.png"), format='png')

def plot_tot_ones(final_df, directory_path):
    """
    Crea e salva un grafico con annessa regressione polinomiale del tempo di esecuzione in base a GlobalNumCellsEq1.
    
    Args:
        final_df (pd.DataFrame): DataFrame con i dati da visualizzare.
        directory_path (str): Percorso della directory in cui salvare il grafico.
    """
    poly = PolynomialFeatures(degree=3)
    x = np.array(final_df['GlobalNumCellsEq1Normalized'])
    y = np.array(final_df['elapsed_time_execute'])
    
    X_poly = poly.fit_transform(x.reshape(-1, 1))

    model = LinearRegression()
    model.fit(X_poly, y)
    y_pred = model.predict(X_poly)

    plt.figure(figsize=(10, 6))
    plt.plot(x, y_pred, color='blue', label='Curva di regressione polinomiale')

    plt.plot(final_df['GlobalNumCellsEq1Normalized'], final_df['elapsed_time_execute'], linestyle='-', color='gray')  # linea di base

    for i, (x, y) in enumerate(zip(final_df['GlobalNumCellsEq1Normalized'], final_df['elapsed_time_execute'])):
        plt.plot(x, y, marker='o', linestyle='')
    
    plt.grid(True)
    plt.legend(title="")

    plt.xlabel('GlobalNumCellsEq1')
    plt.ylabel('Mean Elapsed Time')
    plt.title('Elapsed Time Mean vs Input Ones')
    
    plt.savefig(os.path.join(directory_path, "plot_elapsed_VS_input_ones.png"), format='png')

def normalize_column(values, offset=0.1):
    """
    Normalizza i valori con un offset per evitare valori zero e rendere il contenuto informativo maggiormente intuibile.
    
    Args:
        values (list): Lista dei valori da normalizzare.
        offset (float): Offset aggiuntivo per evitare valori zero.
    
    Returns:
        list: Lista dei valori normalizzati.
    """
    min_value = min(values)
    max_value = max(values)
    # Evita la divisione per zero
    if min_value == max_value:
        return [offset] * len(values)
    return [(value - min_value) / (max_value - min_value) + offset for value in values]

def spider_chart(final_df, file_names, directory_path):
    """
    Crea e salva un grafico radar (spider chart) con valori normalizzati.
    
    Args:
        final_df (list of pd.DataFrame): Lista dei DataFrame con i dati da visualizzare.
        file_names (list): Lista dei nomi dei file per le etichette nel grafico.
        directory_path (str): Percorso della directory in cui salvare il grafico.
    """
    # Impostazione delle etichette
    labels = ['mem usage', 'elapsed time', 'cpu usage', 'N*M\'', 'tot cells =1']

    # Calcolo dell'angolo per ogni asse (pentagono ha 5 lati)
    angles = np.linspace(0, 2 * np.pi, len(labels), endpoint=False).tolist()
    angles += angles[:1]

    # Pre-calcolo dei valori per ogni asse
    mem_usage_values = [df['mem_usage'].iloc[0] for df in final_df]
    elapsed_time_values = [df['elapsed_time_execute'].iloc[0] for df in final_df]
    cpu_usage_values = [df['cpu_usage'].iloc[0] for df in final_df]
    NM_prime_values = [df['NxM1'].iloc[0] for df in final_df]
    GlobalNumCellsEq1_values = [df['GlobalNumCellsEq1'].iloc[0] for df in final_df]

    # Creazione della figura
    _, ax = plt.subplots(figsize=(11, 9), subplot_kw=dict(polar=True))

    # Normalizzazione dei valori per ogni asse
    normalized_values_list = []
    for i in range(len(final_df)):
        normalized_values = [
            normalize_column(mem_usage_values)[i],
            normalize_column(elapsed_time_values)[i],
            normalize_column(cpu_usage_values)[i],
            normalize_column(NM_prime_values)[i],
            normalize_column(GlobalNumCellsEq1_values)[i]
        ]
        normalized_values_list.append(normalized_values + normalized_values[:1])

    # Tracciamento del grafico per ogni file
    for i, normalized_values in enumerate(normalized_values_list):
        ax.plot(angles, normalized_values, 'o-', label=file_names[i], linewidth=1.5, markersize=3.5)

    # Imposta le griglie concentriche con i valori originali
    r_labels = np.linspace(0, 1, 6)
    r_values = [
        [min(mem_usage_values), max(mem_usage_values)],
        [min(elapsed_time_values), max(elapsed_time_values)],
        [min(cpu_usage_values), max(cpu_usage_values)],
        [min(NM_prime_values), max(NM_prime_values)],
        [min(GlobalNumCellsEq1_values), max(GlobalNumCellsEq1_values)]
    ]

    # Aggiunta del "0" al centro del grafico (solo una volta)
    ax.text(0, 0, '0', horizontalalignment='center', verticalalignment='center', size=6, color='black')
    # Aggiungi i valori originali sui cerchi concentrici
    for angle, values in zip(angles[:-1], r_values):
        for r in r_labels[1:]:  # Evita il primo cerchio per avere solo uno 0 al centro
            val = values[0] + r * (values[1] - values[0])
            ax.text(angle, r, f'{val:.3f}', horizontalalignment='center', size=6, color='black')

    # Aggiunta delle etichette agli assi
    ax.set_yticklabels([])
    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(labels)

    # Fix axis to go in the right order and start at 12 o'clock.
    ax.set_theta_offset(np.pi / 2)
    ax.set_theta_direction(-1)

    # Go through labels and adjust alignment based on where it is in the circle.
    for label, angle in zip(ax.get_xticklabels(), angles):
        if angle == 0:
            label.set_horizontalalignment('center')
        elif 0 < angle < np.pi:
            label.set_horizontalalignment('left')
        else:
            label.set_horizontalalignment('right')

    # Mostra il grafico
    plt.title("Spider Chart")
    ax.legend(loc='upper right', bbox_to_anchor=(1.1, 1.1))

    # Salva il grafico
    plt.savefig(os.path.join(directory_path, "spider_chart.png"), format='png')

def spider_chart_perm(final_df, file_names, directory_path):
    """
    Crea e salva un grafico radar (spider chart) con valori normalizzati, senza alcuni dati.
    
    Args:
        final_df (list of pd.DataFrame): Lista dei DataFrame con i dati da visualizzare.
        file_names (list): Lista dei nomi dei file per le etichette nel grafico.
        directory_path (str): Percorso della directory in cui salvare il grafico.
    """
    # Impostazione delle etichette
    labels = ['mem usage', 'elapsed time', 'cpu usage'] # tolti campi NxM', tot cells=1

    # Calcolo dell'angolo per ogni asse
    angles = np.linspace(0, 2 * np.pi, len(labels), endpoint=False).tolist()
    angles += angles[:1]

    # Pre-calcolo dei valori per ogni asse
    mem_usage_values = [df['mem_usage'].iloc[0] for df in final_df]
    elapsed_time_values = [df['elapsed_time_execute'].iloc[0] for df in final_df]
    cpu_usage_values = [df['cpu_usage'].iloc[0] for df in final_df]

    # Creazione della figura
    _, ax = plt.subplots(figsize=(11, 9), subplot_kw=dict(polar=True))

    # Normalizzazione dei valori per ogni asse
    normalized_values_list = []
    for i in range(len(final_df)):
        normalized_values = [
            normalize_column(mem_usage_values)[i],
            normalize_column(elapsed_time_values)[i],
            normalize_column(cpu_usage_values)[i]
        ]
        normalized_values_list.append(normalized_values + normalized_values[:1])

    # Tracciamento del grafico per ogni file
    for i, normalized_values in enumerate(normalized_values_list):
        ax.plot(angles, normalized_values, 'o-', label=file_names[i], linewidth=1.5, markersize=3.5)

    # Imposta le griglie concentriche con i valori originali
    r_labels = np.linspace(0, 1, 6)
    r_values = [
        [min(mem_usage_values), max(mem_usage_values)],
        [min(elapsed_time_values), max(elapsed_time_values)],
        [min(cpu_usage_values), max(cpu_usage_values)]
    ]

    # Aggiunta del "0" al centro del grafico (solo una volta)
    ax.text(0, 0, '0', horizontalalignment='center', verticalalignment='center', size=6, color='black')
    # Aggiungi i valori originali sui cerchi concentrici
    for angle, values in zip(angles[:-1], r_values):
        for r in r_labels[1:]:  # Evita il primo cerchio per avere solo uno 0 al centro
            val = values[0] + r * (values[1] - values[0])
            ax.text(angle, r, f'{val:.3f}', horizontalalignment='center', size=6, color='black')

    # Aggiunta delle etichette agli assi
    ax.set_yticklabels([])
    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(labels)

    # Fix axis to go in the right order and start at 12 o'clock.
    ax.set_theta_offset(np.pi / 2)
    ax.set_theta_direction(-1)

    # Go through labels and adjust alignment based on where it is in the circle.
    for label, angle in zip(ax.get_xticklabels(), angles):
        if angle == 0:
            label.set_horizontalalignment('center')
        elif 0 < angle < np.pi:
            label.set_horizontalalignment('left')
        else:
            label.set_horizontalalignment('right')

    # Mostra il grafico
    plt.title("Spider Chart")
    ax.legend(loc='upper right', bbox_to_anchor=(1.1, 1.1))

    # Salva il grafico
    plt.savefig(os.path.join(directory_path, "spider_chart_perm.png"), format='png')

def main():
    """
    Funzione principale per eseguire l'intero processo di parsing dei file, generazione dei grafici e salvataggio.
    """
    directory_path = "../MHSProblem/TESTC2"  # Percorso della directory contenente i file di input
    plot_path = "../MHSProblem/PLOT"  # Percorso della directory in cui salvare i grafici
    data = []  # Lista per contenere tutti i DataFrame
    file_names = []  # Lista per contenere i nomi dei file per le etichette dei grafici
    
    try:
        for filename in os.listdir(directory_path):
            if filename.endswith(".mhs"):  # Verifica che il file abbia estensione .mhs
                file_path = os.path.join(directory_path, filename)  # Percorso completo del file
                
                name, _ = os.path.splitext(filename)  # Estrae il nome del file senza estensione

                file_names.append(name)  # Aggiunge il nome del file alla lista
                data.append(parse_file(file_path))  # Analizza il file e aggiunge il DataFrame alla lista
    except FileNotFoundError:
        print("Cartella TESTC2 non trovata")  # Messaggio di errore se la cartella non esiste
        sys.exit()

    if not data:
        print("Nessun file mhs trovato")  # Messaggio di errore se nessun file .mhs è stato trovato
        sys.exit()
    
    final_df = pd.concat(data, ignore_index=True)  # Combina tutti i DataFrame in un unico DataFrame

    #--------- Grafici -------------------------------------------------------------

    # Commentato: Plot per i grafici radar (spider charts)


    # spider_chart(data, file_names, plot_path)
    # spider_chart_perm(data, file_names, plot_path)

    # Ordinamento dei dati per grafico
    final_df = final_df.sort_values(by='M1')  # Ordinamento per 'M1'
    
    # Creazione e salvataggio dei grafici
    plot_elapsed_time(final_df, plot_path)  # Grafico del tempo di esecuzione

    final_df = final_df.sort_values(by='GlobalNumCellsEq1Normalized')  # Ordinamento per 'GlobalNumCellsEq1Normalized'

    plot_mem_usage(final_df, plot_path)  # Grafico dell'uso della memoria
    plot_tot_ones(final_df, plot_path)  # Grafico del tempo di esecuzione vs. numero di celle

    print("--------------------------------------")
    print("Grafici salvati nella cartella ..\PLOT")
    print("--------------------------------------")

if __name__ == "__main__":
    main()  
