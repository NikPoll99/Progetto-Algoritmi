import copy
import timeit

import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from MatrixConverter import MatrixInfo, Solution
import numpy as np
from functools import wraps

def measure_cpu_usage(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        #Salvo l'istante di tempo
        time_start = timeit.default_timer()
        #eseguo la funzione
        result = func(*args, **kwargs)
        #Salvo l'istante finale
        time_end = timeit.default_timer()
        duration = time_end - time_start
        #Aggiungo una nuova misura di tempo per la funzione func.__name__
        args[0].solution.summary.new_deltatime_measure(func.__name__,duration)
        return result
    return wrapper

class Hypotesis:
    def __init__(self,N,M,data) -> None:
        self.bin = np.zeros(M,dtype='bool')
        self.vector = np.zeros(N,dtype='bool')
        self.data = data

    def set(self,i,val):
        '''
        Scrive nella posizione "i" il valore val
        '''
        self.bin[i] = val
        
    def greater_than(self,other):
        '''
        Confronta se l'ipotesi corrente e' maggiore dell'ipotesi "other".
        '''
        for i in range(len(self.bin)):
            if self.bin[i] != other.bin[i]:
                return True if self.bin[i] == 1 else False
        return False
    
    def less_than(self,other):
        '''
        Confronta se l'ipotesi corrente e' minore dell'ipotesi "other".
        '''
        for i in range(len(self.bin)):
            if self.bin[i] != other.bin[i]:
                return True if self.bin[i] == 0 else False
        return False
    
    def equals(self,other):
        '''
        Confronta se l'ipotesi corrente e' uguale all'ipotesi "other".
        '''
        for i in range(len(self.bin)):
            if self.bin[i] != other.bin[i]:
                return False
        return True

    def dist(self,other):
        '''
        Effettua la distanza di Hamming tra due ipotesi.
        '''
        count = 0
        for i in range(len(self.bin)):
            if self.bin[i] != other.bin[i]:
                count += 1
        return count
    
    def card(self):
        '''
        Conta il numero di "uno" presenti nell'array binario
        '''
        return np.count_nonzero(self.bin)
    
    def is_empty(self):
        '''
        Controlla se non sono presenti "uno" nel array binario === cardinalita' nulla.
        '''
        return self.card() == 0
    
    def check(self):
        '''
        Se il vettore e' composto da tutti uno allora ritorna vero.
        '''
        return np.all(self.vector)
    

class MainAlgorithm():
    def __init__(self,solution:Solution,matrix_info:MatrixInfo) -> None:
        self.solution = solution # Passa il riferimento della soluzione inizializzata
        # nel main. Tale soluzione e' possibile (obbligatorio) utilizzarla nell'execute
        # il quale esegue effettivamente l'algoritmo per ogni matrice. Ogni valore
        # dell'istanza solution modificato in questa classe, viene modificato anche
        # globalmente (gia' testato)
        self.matrix_info = matrix_info
        
    def on_generated_hypotesis(self,h:Hypotesis):
        '''
        Aggiorna il sommario: e' stata generata una nuova ipotesi di livello h.card().
        '''
        self.solution.summary.level_hypo[h.card()] += 1
    
    def set_fields(self,h:Hypotesis):
        if h.card() == 1: #se e' un successore immediato dell'ipotesi nulla
            index = np.where(h.bin==1)[0][0].item()
            #colonna della matrice rilevante al singleton h
            h.vector = self.matrix_info.data[:,index]
        else:
            #Vettore nullo
            h.vector = np.zeros(h.vector.shape, dtype='bool')
    
    def propagate(self,h:Hypotesis,h1:Hypotesis):
        #h predecessore immediato di h1
        for i in range(len(h.vector)):
            h1.vector[i] = h1.vector[i] | h.vector[i] #Bitwise OR
    
    @measure_cpu_usage
    def generate_children(self,h:Hypotesis,current):

        #--------------SEND MEASURES---------------
        self.solution.summary.new_measure()
        #------------------------------------------
        (N,M) = self.solution.summary.in_dim
        children = []
        if h.is_empty():
            for i in range(M):
                h1 = Hypotesis(N,M,self.matrix_info.data)#Nuova ipotesi
                h1.set(i,1)
                self.set_fields(h1)
                children.append(h1)
            #--------------SEND MEASURES---------------
            self.solution.summary.new_measure()
            #------------------------------------------
            return children
        
        hp = current[0]
        for i in range(self.LM1(h)):
            h1 = Hypotesis(N,M,self.matrix_info.data)
            h1.bin = copy.deepcopy(h.bin)
            h1.set(i,1)
            #--------------SEND MEASURES---------------
            self.solution.summary.new_measure()
            #------------------------------------------
            self.set_fields(h1)
            self.propagate(h,h1)
            #Data un'ipotesi h e un'ipotesi h1 app succL
            # (h), con initial(h,h')
            # e final(h,h1) si indicano rispettivamente il
            # predecessore immediato di h1 piu' a sx e piu' a
            # dx fra tutti i predecessori immediati di h'
            # distinti da h (posti necessariamente a sx di 
            # h). Se h appartiene al primo livello di H,
            # allora initial(h,h1) = final(h,h1)
            hi2 = self.initial(h,h1)
            hf2 = self.final(h,h1)
            #--------------SEND MEASURES---------------
            self.solution.summary.new_measure()
            #------------------------------------------
            cont = 0
            while (not hp.greater_than(hi2)) and (not hp.less_than(hf2)):
                if (hp.dist(h1) == 1) and (hp.dist(h) == 2):
                    self.propagate(hp,h1)
                    cont += 1
                hp = self.prox(hp,current)
            if cont == h.card():
                children.append(h1)
            #--------------SEND MEASURES---------------
            self.solution.summary.new_measure()
            #------------------------------------------
        return children
    
    def initial(self,h:Hypotesis,h1:Hypotesis):
        # initial(h,h') indica rispettivamente il predecessore 
        # immediato di h' piu' a sx fra tutti i predecessori 
        # immediati di h' distinti da h
        h3 = copy.deepcopy(h1)
        for i in range(len(h3.bin)-1,-1,-1):
            if h3.bin[i] == 1:
                h3.bin[i] = 0
                if h3.greater_than(h):# non deve essere uguale ad h e deve stare a sx di h (>h)
                    return h3
                h3.bin[i] = 1#resetto a 1 e vado avanti
        return h3
    
    def final(self,h:Hypotesis,h1:Hypotesis):
        # final(h,h') indica rispettivamente il predecessore 
        # immediato di h' piu' a dx fra tutti i predecessori 
        # immediati di h' distinti da h
        h3 = copy.deepcopy(h1)
        for i in range(len(h3.bin)):
            if h3.bin[i] == 1:
                h3.bin[i] = 0
                if h3.greater_than(h):# non deve essere uguale ad h e deve stare a sx di h (>h)
                    return h3
                h3.bin[i] = 1#resetto a 1 e vado avanti
        return h3

    def prox(self,hp:Hypotesis,current):
        #Se il current non e' nullo e il primo elemento del current non e' inferiore ad hp
        # avvio il ciclo e ritorno l'elemento successivo ad hp nel current.
        if len(current)>0 and not current[0].less_than(hp):
            for succ in current:
                if succ.less_than(hp): #Non puo' essere uguale
                    return succ
        return -1
    
    def LM1(self,h:Hypotesis): #Precondizioni: deve esserci almeno un 1 in bin(h)
        #indice dell'1 piu' a sinistra di bin(h)
        for i in range(len(h.bin)):
            if h.bin[i] == 1:
                return i
        return -1 # Fittizio data la precondizione
    
    def globalInitial(self,h:Hypotesis):# Precondizione: bin(h)[1] = 0
        hs2 = copy.deepcopy(h)
        #Se c'e' un 1 lo complementa, altrimenti non fa niente
        for i in range(len(h.bin)-1,-1,-1):# pseudocode: for i = M to 1
            if h.bin[i] == 1:
                hs2.bin[i] = 0
                break
        #Indipendentemente modifico bin(h)[1] da 0 a 1
        hs2.bin[0] = 1
        return hs2
    
    #Rimuovere dal current tutte le ipotesi hr tali che bin(hr) > bin(hs2)   
    def remove_h_greater_hs(self, current, hs2:Hypotesis):
        i = 0
        while i < len(current):
            hr = current[i]
            if not hr.greater_than(hs2):
                break
            i = i + 1
            
        #Arrivati a questo punto, avendo current gia' ordinato, si ha a disposizione
        #l'indice i che corrisponde al primo elemento piu' piccolo rispetto a hs2,
        #ovvero si devono eliminare tutti gli elementi da 0 a i
        if i != 0:
            del current[0:i]# rimuove in loco gli elementi
        return i#ritorno il numero di elementi eliminati

    @measure_cpu_usage
    def merge_ordinato(self,s1,s2):#precondizione: s1,s2 ordinati
        #--------------SEND MEASURES---------------
        self.solution.summary.new_measure()
        #------------------------------------------
        #Se s1 o s2 sono nulli ritorno l'altro poiche' inutile effettuare il merge.
        if len(s1) == 0:
            return s2
        if len(s2) == 0:
            return s1
        #Inizializzo la nuova lista
        s3 = []
        i = 0
        j = 0
        while (i < len(s1)) and (j < len(s2)):
            #Se s1[i] e' maggiore di s2[j]
            if s1[i].greater_than(s2[j]):
                #aggiungo ad s3 l'elemento maggiore
                s3.append(s1[i])
                #incremento i
                i += 1
            else:
                #aggiungo ad s3 l'elemento maggiore
                s3.append(s2[j])
                #incremento j
                j += 1
                #NB: s1[i]==s2[j] non e' teoricamente possibile averlo
        #Ora uno dei due e' stato aggiunto interamente ad s3.
        if i == len(s1):
            #Aggiunto s1 interamente, quindi aggiungo s2 a s3
            s3.extend(s2[j:])
        else:
            #Altrimenti s2 e' stato aggiunto interamente
            s3.extend(s1[i:])
        return s3
    

    def execute(self):
        #--------------SEND MEASURES---------------
        self.solution.summary.new_measure()
        #------------------------------------------
        (N,M) = self.solution.summary.in_dim
        h0 = Hypotesis(N,M,self.matrix_info.data)
        self.on_generated_hypotesis(h0)
        self.set_fields(h0)
        current = [h0]
        self.solution.data = [] # = delta
        while True:#Simuliamo un do while (repeat until)
            #--------------SEND MEASURES---------------
            self.solution.summary.new_measure()
            #------------------------------------------
            next_ = []
            i = 0
            while i < len(current):#left to right
                #--------------SEND MEASURES---------------
                self.solution.summary.new_measure()
                #------------------------------------------
                h = current[i] #leftmost
                #Salvo la cardinalita' per eventuali interrupt
                curr_card = h.card()
                if curr_card != self.solution.summary.h_cardinality:
                    self.solution.summary.h_cardinality = curr_card
                if h.check():
                    self.solution.data.append(h)
                    #Setup additional data
                    self.solution.summary.n += 1
                    (t_min, t_max) = self.solution.summary.cardinality
                    if curr_card < t_min:
                        self.solution.summary.cardinality = (curr_card , t_max)
                    (t_min, t_max) = self.solution.summary.cardinality
                    if curr_card > t_max:                        
                        self.solution.summary.cardinality = (t_min, curr_card)
                    #rimuovo h
                    current.remove(h)
                    i = i - 1
                    #--------------SEND MEASURES---------------
                    self.solution.summary.new_measure()
                    #------------------------------------------
                elif h.is_empty():#insieme vuoto
                    gen_child_hypo = self.generate_children(h,current)
                    for t_h in gen_child_hypo:
                        self.on_generated_hypotesis(t_h)
                    next_ = next_ + gen_child_hypo
                    #--------------SEND MEASURES---------------
                    self.solution.summary.new_measure()
                    #------------------------------------------
                elif self.LM1(h) != 0:
                    hs2 = self.globalInitial(h)                    
                    count_rem = self.remove_h_greater_hs(current, hs2)
                    i = i - count_rem #siccome ho eliminato "count_rem" elementi, riduco la i del numero di
                    #elementi stessi
                    hp = current[0]
                    if not hp.equals(h):#Confronto tra bin
                        gen_child_hypo = self.generate_children(h,current)
                        for t_h in gen_child_hypo:
                            self.on_generated_hypotesis(t_h)
                        next_ = self.merge_ordinato(next_,gen_child_hypo)
                    #--------------SEND MEASURES---------------
                    self.solution.summary.new_measure()
                    #------------------------------------------
                i += 1
            current = next_
            if len(current) == 0:
                break
        #--------------SEND MEASURES---------------
        self.solution.summary.new_measure()
        #------------------------------------------