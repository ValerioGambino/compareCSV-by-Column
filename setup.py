# setup.py
"""
Script di setup per il Comparatore CSV
"""

import subprocess
import sys

def install_requirements():
    """Installa le dipendenze necessarie"""
    requirements = [
        "pandas>=1.3.0",
        "pyinstaller>=4.0"
    ]
    
    for requirement in requirements:
        print(f"Installando {requirement}...")
        subprocess.check_call(["py", "-m", "pip", "install", requirement])
    
    print("Tutte le dipendenze sono state installate!")

def main():
    print("Setup Comparatore CSV")
    print("=" * 30)
    
    try:
        install_requirements()
        print("\nIstruzioni:")
        print("1. Salva il codice principale come 'csv_comparator.py'")
        print("2. Esegui 'py build_exe.py' per creare l'eseguibile")
        print("3. L'eseguibile sarà nella cartella 'dist'")
        
    except Exception as e:
        print(f"Errore durante il setup: {e}")

if __name__ == "__main__":
    main()