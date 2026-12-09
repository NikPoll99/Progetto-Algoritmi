import os
import glob
import re
from C3Analysis import execute_analysis
from C3Permutations import C3Permutations
from C1Algorithm import execute_main_algorithm_for_matrix
import sys
from os.path import exists

if len(sys.argv)==3:
    path = sys.argv[1]
    n_perm_str = sys.argv[2]
else:
    path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'TEST'))
    n_perm_str = "5"
    
if not exists(path):
    print("Path '{}.matrix' not exists.".format(path))
    sys.exit()
if not n_perm_str.isdigit():
    print("Third argument must be a number.")
    sys.exit()
n_perm = int(n_perm_str)

pattern = os.path.join(path, "*.matrix")
files = glob.glob(pattern)

regex_pattern = re.compile(rf"^[a-zA-Z0-9]+\.[0-9]+\.matrix$")
print()
print("-----------------------------------")
print("GENERAZIONE PERMUTAZIONI")
print("-----------------------------------")
for file in files:
    filename = os.path.basename(file)
    if regex_pattern.match(filename):
        #Creo permutazioni
        only_name = filename.replace(".matrix","")
        permutator = C3Permutations(only_name,path,int(n_perm),verbose=False)
        permutator.execute_permutator()
print("Permutazioni generate con successo.")
print("-----------------------------------")
print()
print()
print("-----------------------------------")
print("TROVO MHS PER OGNI FILE GENERATO")
print("-----------------------------------")
#Trovo MHS per ogni file .matrix
pattern = os.path.join(path, "*.matrix")
files = glob.glob(pattern)    
for file in files:
    filename = os.path.basename(file)
    only_name = filename.replace(".matrix","")
    execute_main_algorithm_for_matrix(only_name,path,verbose=True)
print("MHS trovati per ogni file \".matrix\"")
print("-----------------------------------")
print()
print()
print("-----------------------------------")
print("TESTO IL SOFTWARE - FASE DI ANALISI")
print("-----------------------------------")
#Effettuo il confronto di ogni risultato trovato
pattern = os.path.join(path, "*.matrix")
files = glob.glob(pattern)
all_ok = True
for file in files:
    filename = os.path.basename(file)
    if regex_pattern.match(filename):
        only_name = filename.replace(".matrix","")
        if not execute_analysis(only_name,path):
            print("Il file "+only_name+" ha riscontrato errori nella fase di analisi.")
            all_ok = False
if all_ok:
    print("Il software funziona correttamente.")
    print("-----------------------------------")
    print()