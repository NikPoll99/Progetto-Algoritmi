import copy
import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from MatrixConverter import MatrixConverter
import numpy as np

class C3Permutations:
    def __init__(self,name,path,n_test,verbose = True):
        self.name = name
        self.path = path
        self.n_test = n_test
        self.verbose = verbose
    
    def shuffle_rows_with_trace(self,matrix):
        """
        Permuta le righe
        """
        #Effettuo la copia della matrice originale
        array = np.array(copy.deepcopy(matrix))
        rows = array.shape[0]
        #Cicla le righe eccetto l'ultima
        for i in range(rows - 1, 0, -1):
            #Trova random l'indice per lo swap
            j = np.random.randint(0, i + 1)
            # Effettuo lo swap tra i e j
            array[[i, j]] = array[[j, i]]
        return array

    def shuffle_columns_with_trace(self,matrix, columns):
        """
        Permuta le colonne. Ritorna la matrice permutata e le colonne rappresentate come lista
        di tuple. Il primo elemento della tupla e' il nome della colonna, mentre il secondo
        rappresenta l'indice della colonna avente medesimo nome nella matrice originale. Infine
        l'ordine nelle quali appaiono queste nuove colonne permutate e' l'ordine delle colonne
        della matrice permutata. Esempio:
        colonne originali = 1(a,1) 2(b,2) 3(c,3)
        colonne permutate = 1(b,2) 2(c,3) 3(a,1)
        """
        #Effettuo la copia della matrice originale
        array = np.array(copy.deepcopy(matrix))
        cols = array.shape[1]
        #Tengo direttamente traccia degli indici delle colonne della permutazione generata.
        new_cols = columns.copy()
        #Ciclo le colonne
        for i in range(cols-1,-1,-1):
            j = np.random.randint(0, i + 1)
            #Scambio la colonna i con la j
            temp = copy.deepcopy(array[:, i])
            array[:, i] = array[:, j]
            array[:, j] = temp
            

            #Scambio i con j anche nell'array delle colonne
            temp = new_cols[i]
            new_cols[i] = new_cols[j]
            new_cols[j] = temp
        return array, new_cols
    
    def test_mapping_cols(self,original_solution, matrix, original_columns, new_columns):
        '''
        Testa se c'e' stato qualche errore nella fase di swap delle colonne (utilizzato
        solo per il testing).
        '''
        for i in range(len(new_columns)):
            _,j = new_columns[i]
            j = j-1
            #Confronto la j nell'originale con la i nel nuovo
            if not np.array_equal(original_solution[:,j],matrix[:, i]):
                return "Errore mapping colonne nelle permutazioni."
        return "Colonne ri-permutate con successo: mapping ok."

    def execute_permutator(self):
        '''
        Genera i file ".matrix" delle permutazioni.
        '''
        #Carico la matrice originale
        mc = MatrixConverter(self.name,self.path)
        matrix = mc.from_matrix_to_class(False)
        for i in range(self.n_test):
            #Genero permutazione di righe
            matrix_with_permuted_rows = self.shuffle_rows_with_trace(matrix.data)
            #Salvo la permutazione nel file ".matrix"
            mc.new_permutation(".R"+str(i),matrix_with_permuted_rows)
            #Genero permutazione di colonne
            matrix_with_permuted_cols, new_cols = self.shuffle_columns_with_trace(matrix.data, matrix.columns)
            #print(self.test_1(matrix.data,matrix_with_permuted_cols,matrix.columns,new_cols))
            #Salvo la permutazione nel file ".matrix"
            mc.new_permutation(".C"+str(i),matrix_with_permuted_cols,new_cols)
        if self.verbose:
            print("Permutazioni create con successo.")
