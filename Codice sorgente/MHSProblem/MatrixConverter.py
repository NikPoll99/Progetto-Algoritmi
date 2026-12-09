import re
import os
from statistics import mean
import numpy as np
import sys

import psutil

class MatrixInfo:
    '''
    Detiene informazioni relative alla matrice ".matrix" e ".mhs"
    '''
    def __init__(self) -> None:
        self.data = None
        self.columns = []
        self.removed_columns = None
        self.card_m_first = -1
        self.M_first = None
        #Numero globale di celle a 1 nella matrice data
        self.GlobalNumCellsEq1 = 0
        #numero medio di celle a 1 per riga della matrice data
        self.MeanNumCellsEq1PerRow = 0.0
        #numero massimo di celle a 1 per riga della matrice data
        self.MaxNumCellsEq1PerRow = 0


class SolutionSummary:
    def __init__(self, in_dim, n, cardinality, h_cardinality = -1, interrupt = False) -> None:
        self.interrupt = interrupt #boolean
        self.h_cardinality = h_cardinality
        self.in_dim = in_dim # (N,M) dimensioni della matrice d'ingresso
        self.n = n # Numero di mhs trovati
        self.cardinality = cardinality # (min,max) cardinalita' minima e massima dei mhs
        self.measure_data = {
            "execute":{
                "elapsed_time":{"min":sys.float_info.max,"mean":0.0,"max":0.0,"count":0}
            },
            "merge_ordinato":{
                "elapsed_time":{"min":sys.float_info.max,"mean":0.0,"max":0.0,"count":0}
            },
            "generate_children":{
                "elapsed_time":{"min":sys.float_info.max,"mean":0.0,"max":0.0,"count":0}
            },
            "__GLOBAL":{
                "cpu_usage":{"min":sys.float_info.max,"mean":0.0,"max":0.0,"count":0},
                "mem_usage":{"min":sys.float_info.max,"mean":0.0,"max":0.0,"count":0}
            }
        }
        #Creo un summary del numero di ipotesi generate per ogni livello
        (N,M) = in_dim
        self.level_hypo = np.zeros(M+1,dtype="int")
        
    def new_deltatime_measure(self,fun_name,elapsed_time):
        '''
        Tengo traccia delle misure temporali
        '''
        min_ = self.measure_data[fun_name]["elapsed_time"]["min"]
        max_ = self.measure_data[fun_name]["elapsed_time"]["max"]
        mean_ = self.measure_data[fun_name]["elapsed_time"]["mean"]
        i = self.measure_data[fun_name]["elapsed_time"]["count"]
        if min_ > elapsed_time:
            self.measure_data[fun_name]["elapsed_time"]["min"] = elapsed_time
        if max_ < elapsed_time:
            self.measure_data[fun_name]["elapsed_time"]["max"] = elapsed_time
        #Utilizzo l'algoritmo incrementale
        #Nuova media = media corrente + (x-media)/x
        if self.measure_data[fun_name]["elapsed_time"]["count"] > 1:      
            self.measure_data[fun_name]["elapsed_time"]["mean"] = mean_ + (elapsed_time - mean_)/i
        else:
            self.measure_data[fun_name]["elapsed_time"]["mean"] = elapsed_time
        self.measure_data[fun_name]["elapsed_time"]["count"] += 1
        
    def new_measure(self):
        '''
        Tengo traccia delle misure di CPU e memoria
        '''
        process = psutil.Process()
        cpu_usage = psutil.cpu_percent(interval=None)
        mem_usage = process.memory_info().rss / (1024 ** 2)
        
        cpu_usage_min_ = self.measure_data["__GLOBAL"]["cpu_usage"]["min"]
        cpu_usage_max_ = self.measure_data["__GLOBAL"]["cpu_usage"]["max"]
        cpu_usage_mean_ = self.measure_data["__GLOBAL"]["cpu_usage"]["mean"]
        cpu_usage_i = self.measure_data["__GLOBAL"]["cpu_usage"]["count"]
        if cpu_usage_min_ > cpu_usage:
            self.measure_data["__GLOBAL"]["cpu_usage"]["min"] = cpu_usage
        if cpu_usage_max_ < cpu_usage:
            self.measure_data["__GLOBAL"]["cpu_usage"]["max"] = cpu_usage
        #Utilizzo l'algoritmo incrementale
        #Nuova media = media corrente + (x-media)/x
        if self.measure_data["__GLOBAL"]["cpu_usage"]["count"] > 1:
            self.measure_data["__GLOBAL"]["cpu_usage"]["mean"] = cpu_usage_mean_ + (cpu_usage - cpu_usage_mean_)/cpu_usage_i
        else:
            self.measure_data["__GLOBAL"]["cpu_usage"]["mean"] = cpu_usage
        self.measure_data["__GLOBAL"]["cpu_usage"]["count"] += 1
        
        #-----------------------------------

        mem_usage_min_ = self.measure_data["__GLOBAL"]["mem_usage"]["min"]
        mem_usage_max_ = self.measure_data["__GLOBAL"]["mem_usage"]["max"]
        mem_usage_mean_ = self.measure_data["__GLOBAL"]["mem_usage"]["mean"]
        mem_usage_i = self.measure_data["__GLOBAL"]["mem_usage"]["count"]
        if mem_usage_min_ > mem_usage:
            self.measure_data["__GLOBAL"]["mem_usage"]["min"] = mem_usage
        if mem_usage_max_ < mem_usage:
            self.measure_data["__GLOBAL"]["mem_usage"]["max"] = mem_usage
        #Utilizzo l'algoritmo incrementale
        #Nuova media = media corrente + (x-media)/x
        if self.measure_data["__GLOBAL"]["mem_usage"]["count"] > 1:    
            self.measure_data["__GLOBAL"]["mem_usage"]["mean"] = mem_usage_mean_ + (mem_usage - mem_usage_mean_)/mem_usage_i
        else:
            self.measure_data["__GLOBAL"]["mem_usage"]["mean"] = mem_usage
        self.measure_data["__GLOBAL"]["mem_usage"]["count"] += 1


class Solution:
    def __init__(self, in_dim):
        self.data = []
        self.summary = SolutionSummary(in_dim,0,(sys.maxsize,0),-1,False)#Inizializza il sunto
    
    def equals(self,other):
        '''
        Confronto due soluzioni. Due soluzioni sono uguali se e solo se per ogni ipotesi della
        prima, esiste un'ipotesi uguale ad essa nella seconda soluzione.
        '''
        n_equals = 0
        for e1 in self.data:
            for g1 in other.data:
                if e1.equals(g1):
                    n_equals = n_equals + 1
        return n_equals == len(self.data) #se tutte le ipotesi sono giuste
            
    
class MatrixConverter:
    def __init__(self,filename, path) -> None:
        self.path = path
        self.filename = filename
        
    def new_permutation(self, s1, data, remapped_cols = None):
        '''
        Scrive su file una permutazione precedentemente identificata tramite il file
        C3Permutations.py.
        "data": matrice permutata
        "s1": stringa da appendere al nome originale
        "remapped_cols": se non nullo genera un nuovo Map generato dalla permutazione delle
        colonne.
        '''
        #Se esiste gia'
        if os.path.exists(self.path + "\\"+self.filename+s1+".matrix"):
            #Elimino il file
            os.remove(self.path + "\\"+self.filename+s1+".matrix")
        #Altrimenti apro il file di ingresso (matrice originale) e quello d'uscita
        with open(self.path + "\\"+self.filename+".matrix", 'r') as infile:
            with open(self.path + "\\"+self.filename+s1+".matrix", 'a') as outfile:
                #Leggo le righe
                lines = infile.readlines()
                #Trovo i commenti
                comments = [line for line in lines if line.startswith(";;;")]
                if remapped_cols == None:
                    #Se remapped_cols e' none significa che sto permutando le righe e quindi
                    #i commenti sono tutti uguali alla matrice originale, quindi li copio
                    #senza alcuna modifica.
                    outfile.writelines(comments)
                else:
                    #Cerco il vecchio Map nei commenti della matrice originale
                    old_map = [line for line in comments if line.startswith(";;; Map")]
                    if len(old_map)>0:
                        #rimuovo Map dai commenti originali
                        comments.remove(old_map[0])
                    # e li riscrivo tutti (senza il map originale)
                    outfile.writelines(comments)
                    #Ricalcolo il nuovo Map e lo scrivo su file
                    outfile.write(";;; Map")
                    for i in range(len(remapped_cols)):
                        (name,index) = remapped_cols[i]
                        outfile.write(" "+str(index)+"("+name+")")
                    outfile.write("\n")
                #ora copio i dati
                for i in range(data.shape[0]):
                    for j in range(data.shape[1]):
                        outfile.write(("1" if data[i,j] == True else "0") + " ")
                    if i-1<data.shape[0]:
                        outfile.write("-\n")  


    def from_matrix_to_class(self, remove_null = True) -> MatrixInfo:
        '''
        Converte un file ".matrix" in una classe python.
        '''
        with open(self.path + "\\"+self.filename+".matrix", 'r') as infile:
            lines = infile.readlines()
            Maps = [line for line in lines if line.startswith(";;; Map")]
            Map = Maps[0].replace(";;; Map ","")
            minfo = MatrixInfo()
            #Trovo i nomi delle M colonne
            columns = re.findall(r'\((.*?)\)',Map)
            columns_indexes = re.findall(r'(\d+)\(\w+\d+\)',Map)
            minfo.columns = [(columns[i],int(columns_indexes[i])) for i in range(len(columns))]
            M = len(minfo.columns)
            #Trovo i dati
            temp_lines = [line for line in lines if not line.startswith(";;;")]
            N = len(temp_lines)
            minfo.data = np.zeros((N,M),dtype='bool')
            for i in range(len(temp_lines)):
                curr_line = [l for l in temp_lines[i].split(" ") if '-' not in l]
                for j in range(M):
                    minfo.data[i,j] = int(curr_line[j])
            if remove_null:
                zero_columns = np.all(minfo.data == 0, axis=0)
                zero_column_indices = np.where(zero_columns)[0]
                cleaned_matrix = np.delete(minfo.data, zero_column_indices, axis=1)
                minfo.data = cleaned_matrix
                minfo.card_m_first = M - len(zero_column_indices)
                minfo.removed_columns = [minfo.columns[i] for i in zero_column_indices]
            else:
                minfo.card_m_first = M
                minfo.removed_columns = []
            return minfo

    def write_to_file_mhs(self, solution:Solution, minfo:MatrixInfo) -> None:
        '''
        Scrive la soluzione in un file ".mhs".
        '''
        if os.path.exists(self.path + "\\"+self.filename+".mhs"):#Ricreo il file
            os.remove(self.path + "\\"+self.filename+".mhs")
        with open(self.path + "\\"+self.filename+".mhs", 'a') as file:
            #Aggiungo i commenti
            file.write(";;; Measurements info: \n")
            file.write(";;; ------------------------\n")
            file.write(";;; |  param_name  |  uof  |\n")
            file.write(";;; ------------------------\n")
            file.write(";;; | elapsed_time |   s   |\n")
            file.write(";;; |  cpu_usage   |   %   |\n")
            file.write(";;; |  mem_usage   |   Mb  |\n")
            file.write(";;; ------------------------\n")
            file.write(";;; Measurements data \n;;; ")
            file.write(str(solution.summary.measure_data))
            file.write("\n")
            
            n_tot_of_ones = np.count_nonzero(minfo.data==1)
            file.write(";;; GlobalNumCellsEq1: "+str(n_tot_of_ones)+"\n")
            n_nonzero_per_line = [np.count_nonzero(minfo.data[i,:]) for i in range(minfo.data.shape[0])]
            n_each_row_max = max(n_nonzero_per_line)
            n_each_row_mean = sum(n_nonzero_per_line)/len(n_nonzero_per_line)
            file.write(";;; MaxNumCellsEq1PerRow: "+str(n_each_row_max)+"\n")
            file.write(";;; MeanNumCellsEq1PerRow: "+str(n_each_row_mean)+"\n")

            file.write(";;; Input matrix shape (N,M): "+str(solution.summary.in_dim)+"\n")
            file.write(";;; Total MHS found: "+str(solution.summary.n)+"\n")
            (cmin,cmax) = solution.summary.cardinality
            if cmin == sys.maxsize:
                cmin = 0
            file.write(";;; Cardinality (min,max): ("+str(cmin)+","+str(cmax)+")\n")
            file.write(";;; Number of generated hypotesis per level: [")
            for i in range(solution.summary.level_hypo.shape[0]):
                file.write("("+str(i)+","+str(solution.summary.level_hypo[i])+")")
                if i+1 < solution.summary.level_hypo.shape[0]:
                    file.write(",")
            file.write("]\n")
            file.write(";;; Interrupted: "+("True" if(solution.summary.interrupt) else "False")+"\n")
            if solution.summary.interrupt:
                file.write(";;; Interrupted at H level index: "+str(solution.summary.h_cardinality)+"\n")
            file.write(";;; |M'|: "+str(minfo.card_m_first)+"\n")
            #Scrivo la mappa delle colonne
            file.write(";;; M' ")
            for i in range(len(minfo.columns)):
                if not minfo.columns[i] in minfo.removed_columns:
                    name,index = minfo.columns[i]
                    file.write(" "+str(index)+"("+name+")")
            file.write("\n")
            file.write(";;; Map")
            for i in range(len(minfo.columns)):
                name,index = minfo.columns[i]
                file.write(" "+str(index)+"("+name+")")
            file.write("\n")
            #prima di scrivere la matrice, la riconverto nel numero di colonne originali
            
            #Converto in matrice
            if len(solution.data)>0:  
                matrix = np.zeros((len(solution.data),solution.data[0].bin.shape[0]),dtype="bool")    
                for i in range(len(solution.data)):
                    for j in range(solution.data[i].bin.shape[0]):
                        matrix[i,j] = solution.data[i].bin[j]
                new_column = np.zeros(len(solution.data), dtype='bool')
                for rem_col in minfo.removed_columns:
                    val = [i for i in range(len(minfo.columns)) if minfo.columns[i] == rem_col]
                    if len(val)>0:
                        matrix = np.insert(matrix, val[0], new_column, axis=1)

                for i in range(matrix.shape[0]):
                    for j in range(matrix.shape[1]):#Ciclo tutte le colonne
                        file.write(("1" if matrix[i,j] == True else "0") + " ")
                    file.write("-\n")

    def from_mhs_to_class(self) -> MatrixInfo:
        '''
        Riconverte un file ".mhs" in una classe python.
        '''
        with open(self.path + "\\"+self.filename+".mhs", 'r') as infile:
            lines = infile.readlines()
            GlobalNumCellsEq1 = [line for line in lines if line.startswith(";;; GlobalNumCellsEq1: ")]
            MeanNumCellsEq1PerRow = [line for line in lines if line.startswith(";;; MeanNumCellsEq1PerRow: ")]
            MaxNumCellsEq1PerRow = [line for line in lines if line.startswith(";;; MaxNumCellsEq1PerRow: ")]
            Maps = [line for line in lines if line.startswith(";;; Map")]
            Map = Maps[0].replace(";;; Map ","")
            minfo = MatrixInfo()
            #Trovo i nomi delle M colonne
            columns = re.findall(r'\((.*?)\)',Map)
            columns_indexes = re.findall(r'(\d+)\(\w+\d+\)',Map)
            minfo = MatrixInfo()
            minfo.MaxNumCellsEq1PerRow = MaxNumCellsEq1PerRow[0]
            minfo.MeanNumCellsEq1PerRow = MeanNumCellsEq1PerRow[0]
            minfo.GlobalNumCellsEq1 = GlobalNumCellsEq1[0]
            
            minfo.columns = [(columns[i],int(columns_indexes[i])) for i in range(len(columns))]
            #Trovo i dati
            temp_lines = [line for line in lines if not line.startswith(";;;")]
            M = len(minfo.columns)
            N = len(temp_lines)
            minfo.data = np.zeros((N,M),dtype='bool')
            for i in range(len(temp_lines)):
                curr_line = [l for l in temp_lines[i].split(" ") if '-' not in l]
                for j in range(len(curr_line)):
                    minfo.data[i,j] = int(curr_line[j])
            return minfo