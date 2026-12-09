import os
import shutil
import re

# Classe che gestisce l'estrazione di file da una cartella di origine a una cartella di destinazione
class extractor:

    def __init__(self, origin_dir, destination_dir) -> None:
        self.origin_dir = origin_dir  # Cartella di origine
        self.destination_dir = destination_dir  # Cartella di destinazione
    
    # Metodo per impostare la cartella di origine
    def set_origin_dir(self, origin_dir):
        self.origin_dir = origin_dir
    
    # Metodo per impostare la cartella di destinazione
    def set_destination_dir(self, destination_dir):
        self.destination_dir = destination_dir

    # Metodo per svuotare una cartella (file e sottocartelle)
    def empty_dir(self, dir):
        for item in os.listdir(dir):
            percorso = os.path.join(dir, item)
            if os.path.isfile(percorso):
                os.remove(percorso)  # Rimuove file
            elif os.path.isdir(percorso):
                shutil.rmtree(percorso)  # Rimuove directory

    # Estrae i file .mhs che non hanno suffisso R o C
    def extract_mhs(self):
        self.empty_dir(self.destination_dir)  # Svuota la cartella di destinazione
        os.makedirs(self.destination_dir, exist_ok=True)  # Crea la cartella di destinazione se non esiste
        for filename in os.listdir(self.origin_dir):
            estensione = os.path.splitext(filename)[1]  # Ottiene l'estensione del file
            suffisso_match = re.search(r'[RC]\d$', os.path.splitext(filename)[0])  # Verifica se c'è un suffisso

            # Copia solo i file .mhs senza suffisso
            if estensione == '.mhs' and not suffisso_match:
                file_origine = os.path.join(self.origin_dir, filename)
                file_destinazione = os.path.join(self.destination_dir, filename)
                shutil.copy2(file_origine, file_destinazione)
                print(f"File copiato: {filename}")

        print("Operazione completata!")

    # Estrae tutti i file .matrix indipendentemente dal suffisso
    def extract_matrix(self):
        self.empty_dir(self.destination_dir)  # Svuota la cartella di destinazione
        os.makedirs(self.destination_dir, exist_ok=True)  # Crea la cartella di destinazione se non esiste
        for filename in os.listdir(self.origin_dir):
            estensione = os.path.splitext(filename)[1]

            if estensione == '.matrix':
                file_origine = os.path.join(self.origin_dir, filename)
                file_destinazione = os.path.join(self.destination_dir, filename)
                shutil.copy2(file_origine, file_destinazione)
                print(f"File copiato: {filename}")

        print("Operazione completata!")
    
    # Estrae tutti i file .mhs senza suffisso e le loro permutazioni secondo il pattern specificato
    def extract_all_mhs_and_permutations(self, pattern: str):
        self.empty_dir(self.destination_dir)  # Svuota la cartella di destinazione
        os.makedirs(self.destination_dir, exist_ok=True)  # Crea la cartella di destinazione se non esiste

        for filename in os.listdir(self.origin_dir):
            estensione = os.path.splitext(filename)[1]

            if estensione == '.mhs' and not re.search(rf'\.(R|C)\d+', filename):
                base_name = os.path.splitext(filename)[0]
                cartella_destinazione = os.path.join(self.destination_dir, base_name)
                os.makedirs(cartella_destinazione, exist_ok=True)  # Crea una sottocartella per il file

                file_origine = os.path.join(self.origin_dir, filename)
                file_destinazione = os.path.join(cartella_destinazione, filename)
                shutil.copy2(file_origine, file_destinazione)  # Copia il file principale
                print(f"File copiato: {filename} in {cartella_destinazione}")

                # Cerca e copia file correlati con suffisso secondo il pattern
                for related_file in os.listdir(self.origin_dir):
                    related_pattern = re.compile(rf'^{re.escape(base_name)}\.({pattern})\d+\.mhs$')
                    if related_pattern.match(related_file):
                        file_origine = os.path.join(self.origin_dir, related_file)
                        file_destinazione = os.path.join(cartella_destinazione, related_file)
                        shutil.copy2(file_origine, file_destinazione)
                        print(f"File correlato copiato: {related_file} in {cartella_destinazione}")

        print("Operazione completata!")

    # Estrae un file .mhs specifico e le sue permutazioni secondo il pattern
    def extract_mhs_and_permutations_of_one_file(self, fileName: str, pattern: str):
        self.empty_dir(self.destination_dir)  # Svuota la cartella di destinazione
        os.makedirs(self.destination_dir, exist_ok=True)  # Crea la cartella di destinazione se non esiste

        for filename in os.listdir(self.origin_dir):
            estensione = os.path.splitext(filename)[1]

            if estensione == '.mhs' and fileName == os.path.splitext(filename)[0] and not re.search(rf'\.(R|C)\d+', filename):

                file_origine = os.path.join(self.origin_dir, filename)
                file_destinazione = os.path.join(self.destination_dir, filename)
                shutil.copy2(file_origine, file_destinazione)  # Copia il file principale
                print(f"File copiato: {filename} in {self.destination_dir}")

                # Cerca e copia file correlati con suffisso secondo il pattern
                for related_file in os.listdir(self.origin_dir):
                    related_pattern = re.compile(rf'^{re.escape(fileName)}\.({pattern})\d+\.mhs$')
                    if related_pattern.match(related_file):
                        file_origine = os.path.join(self.origin_dir, related_file)
                        file_destinazione = os.path.join(self.destination_dir, related_file)
                        shutil.copy2(file_origine, file_destinazione)
                        print(f"File correlato copiato: {related_file} in {self.destination_dir}")

        print("Operazione completata!")

# Funzione principale che esegue l'estrazione dei file .mhs
def main():
    cartella_origine = "TEST"
    cartella_destinazione = "TESTC2"
    estrattore = extractor(cartella_origine, cartella_destinazione)
    estrattore.extract_mhs()

if __name__ == "__main__":
    main()  # Esegue il programma se il file viene eseguito direttamente
