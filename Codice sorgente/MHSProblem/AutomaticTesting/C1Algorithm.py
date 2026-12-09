import timeit
from Algorithm import MainAlgorithm
import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from MatrixConverter import Solution, MatrixConverter


def execute_main_algorithm_for_matrix(name,path, verbose = True):
    '''
    Dato il nome ("name") del file ".matrix" e il percorso ("path") per raggiungere tale file,
    genera nella medesima cartella un file ".mhs" contenente tutti gli MHS trovati.
    '''
    #Carico il file matrix
    mc = MatrixConverter(name,path)
    matrix = mc.from_matrix_to_class()
    #Inizializzo la soluzione
    solution = Solution((matrix.data.shape[0],matrix.data.shape[1])) #N righe e M colonne
    try:
        algo = MainAlgorithm(solution,matrix)        
        time_start = timeit.default_timer()
        #Eseguo l'algoritmo
        algo.execute()
        #Finche' non viene interrotto da ctrl + c/z
    except KeyboardInterrupt:
        solution.summary.interrupt = True
        print("Interrupted")
        #La cardinalita viene salvata nell'algoritmo principale per ogni ipotesi
    time_end = timeit.default_timer()
    # Calcolo la media di utilizzo della CPU
    duration = time_end - time_start
    solution.summary.new_deltatime_measure("execute",duration)
    #Se NON e' stata interrotta => salva le info di base
    # altrimenti => salva info di interruzione (interrupt + livello di H)    
    mc.write_to_file_mhs(solution,matrix)
    if verbose:
        num = solution.summary.n
        if num > 0:
            print(str(num)+" MHS trovati con successo relativi al file "+name)
        else:
            print("Algoritmo eseguito con successo. Nessun MHS trovato.")