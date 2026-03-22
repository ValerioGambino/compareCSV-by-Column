# build_exe.py
"""
Script per creare l'eseguibile del Comparatore CSV
Richiede PyInstaller: pip install pyinstaller
"""

import os
import subprocess
import sys

def create_exe():
    print("Creazione dell'eseguibile...")
    
    # Comando PyInstaller
    cmd = [
        "py", "-m", "PyInstaller",
        "--onefile",  # Crea un singolo file eseguibile
        "--windowed",  # Non mostra la console (solo per Windows)
        "--name", "ComparatoreCSV",  # Nome dell'eseguibile
        "--icon", "icon.ico",  # Opzionale: aggiungi un'icona
        "csv_comparator.py"
    ]
    
    # Rimuovi l'opzione icon se non hai un file icona
    if not os.path.exists("icon.ico"):
        cmd.remove("--icon")
        cmd.remove("icon.ico")
    
    try:
        subprocess.run(cmd, check=True)
        print("Eseguibile creato con successo!")
        print("Trovi il file .exe nella cartella 'dist'")
    except subprocess.CalledProcessError as e:
        print(f"Errore durante la creazione dell'eseguibile: {e}")
    except FileNotFoundError:
        print("PyInstaller non trovato. Installalo con: py -m pip install pyinstaller")

if __name__ == "__main__":
    create_exe()