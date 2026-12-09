import os
import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from MatrixConverter import MatrixConverter
import itertools

def solutions_equals(original_solution, new_solution, original_columns, new_columns):
    '''
    Le colonne sono prese dalla Map con il formato seguente: aa(bb) ... dove "aa" e' l'indice
    della colonna denominata "bb" nel file ".matrix" originale. Tale approccio serve per
    controllare in fase di analisi se due matrici permutate generano le "stesse" soluzioni,
    quindi se l'algoritmo funziona correttamente.
    '''
    #Per prima cosa controllo se le due soluzioni hanno lo stesso numero di ipotesi.
    if original_solution.shape[0] != new_solution.shape[0]:
        return False
    for new_solution_index in range(len(new_columns)):
        #Per ogni colonna tengo conto di due counters che verranno confrontati alla fine
        c1 = 0
        c2 = 0
        #Possiedo l'indice della colonna del risultato permutato e trovo l'indice della
        #soluzione originale
        n,original_index = new_columns[new_solution_index]
        original_index = original_index-1
        # confronto i due indici
        for i in range(original_solution.shape[0]):
            if new_solution[i,new_solution_index] == 1:
                c1 += 1
            if original_solution[i,original_index] == 1:
                c2 += 1
        #Se sono state trovate un numero diverso di colonne in due soluzioni permutate
        #allora l'algoritmo NON funziona correttamente.        
        if c1 != c2:
            return False
    #Ritorna vero se non ha avuto alcun intoppo.
    return True

def check_if_are_MHS(data):
    '''
    Funzione temporanea utilizzata in fase di test che trova se una soluzione e' presumibilmente
    un minimal hitting set. Confronta ogni combinazione di righe e, se una e' inclusa nell'altra,
    allora ha generato dei valori errati.
    '''
    N = data.shape[0]
    M = data.shape[1]
    combs = itertools.combinations([i for i in range(N)],2)
    for (i,k) in combs:
        n_ok = 0
        n_ones_i = 0
        n_ones_k = 0
        for j in range(M):#Ciclo le colonne
            if data[i,j] == data[k,j]:
                n_ok += 1
            if data[i,j] == 1:
                n_ones_i += 1
            if data[k,j] == 1:
                n_ones_k += 1
        if n_ones_i <= n_ones_k:
            if n_ok == n_ones_i:
                return False
        else:
            if n_ok == n_ones_k:
                return False
    return True

def execute_analysis(name,path,verbose = True):
    #Trovo tutti i files delle soluzioni che iniziano per "name"
    file_names = [i.replace(".mhs","") for i in os.listdir(path)
                  if os.path.isfile(os.path.join(path,i))
                  and name in i
                  and "mhs" in i
                  and i != (name+".mhs")]
    #Carico la soluzione iniziale
    mc = MatrixConverter(name,path)
    base_solution = mc.from_mhs_to_class()#MatrixInfo
    original_columns = base_solution.columns
    original_data = base_solution.data
    
    #Controllo se l'algoritmo funziona correttamente confrontando l'mhs base con quelli
    #risultanti dalle permutazioni
    n_wrong = 0
    if len(file_names) > 0:
        #Ciclo le soluzioni delle permutazioni
        for t_name in file_names:
            if verbose:
                print("Confronto: "+t_name+" con l'originale: "+name)
            #Carico il rispettivo mhs
            mc = MatrixConverter(t_name,path)
            binary_matrix = mc.from_mhs_to_class()#MatrixInfo
            #Confronto le due soluzioni
            if not solutions_equals(original_data, binary_matrix.data,
                             original_columns, binary_matrix.columns):
                if verbose:
                    print("---------------------")
                    print("ERRORE")
                    print("---------------------")
                n_wrong += 1
        if verbose and (n_wrong == 0):
            print("-----------------------------------")
            print("L'algoritmo funziona correttamente.")
            print("-----------------------------------")
        else:
            print("-----------------------------------")
            print("L'algoritmo NON funziona: "+str(n_wrong)+" mhs errati.")
            print("-----------------------------------")
        return n_wrong==0
    else:#Se non esistono permutazioni non eseguo nulla perche' non avrebbe senso.
        if verbose:
            print("Inutile fare l'analisi. Numero files minore di 2. Non posso fare confronti.")
    return False