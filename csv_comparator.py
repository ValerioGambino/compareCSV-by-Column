import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import pandas as pd
import os

class CSVComparator:
    def __init__(self, root):
        self.root = root
        self.root.title("Comparatore CSV - Trova Differenze")
        self.root.geometry("800x600")
        
        # Variabili per i file
        self.file1_path = tk.StringVar()
        self.file2_path = tk.StringVar()
        self.df1 = None
        self.df2 = None
        
        self.setup_style()
        self.setup_gui()
    
    def setup_gui(self):
        # Frame principale
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configurazione del grid
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        # Sezione selezione file
        ttk.Label(main_frame, text="File CSV 1:").grid(row=0, column=0, sticky=tk.W, pady=5)
        ttk.Entry(main_frame, textvariable=self.file1_path, width=50).grid(row=0, column=1, sticky=(tk.W, tk.E), padx=5, pady=5)
        ttk.Button(main_frame, text="Sfoglia", command=lambda: self.select_file(1)).grid(row=0, column=2, pady=5)
        
        ttk.Label(main_frame, text="File CSV 2:").grid(row=1, column=0, sticky=tk.W, pady=5)
        ttk.Entry(main_frame, textvariable=self.file2_path, width=50).grid(row=1, column=1, sticky=(tk.W, tk.E), padx=5, pady=5)
        ttk.Button(main_frame, text="Sfoglia", command=lambda: self.select_file(2)).grid(row=1, column=2, pady=5)
        
        # Sezione selezione colonna
        ttk.Label(main_frame, text="Colonna da confrontare:").grid(row=2, column=0, sticky=tk.W, pady=10)
        self.column_combo = ttk.Combobox(main_frame, state="readonly", style="Dark.TCombobox")
        self.column_combo.grid(row=2, column=1, sticky=(tk.W, tk.E), padx=5, pady=10)
        # Forza colori leggibili anche nel campo chiuso
        self.column_combo.configure(foreground="#e5e7eb")
        
        # Pulsante di confronto
        ttk.Button(main_frame, text="Confronta File", command=self.compare_files).grid(row=3, column=1, pady=10)
        
        # Notebook per i risultati
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.grid(row=4, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=10)
        main_frame.rowconfigure(4, weight=1)
        
        # Tab per i risultati
        self.setup_result_tabs()
        
        # Pulsanti di esportazione e gestione righe
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=5, column=0, columnspan=3, pady=10)
        
        ttk.Button(button_frame, text="Esporta Solo in File1", command=lambda: self.export_results("only_file1")).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Esporta Solo in File2", command=lambda: self.export_results("only_file2")).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Esporta Tutti i Risultati", command=lambda: self.export_results("all")).pack(side=tk.LEFT, padx=5)
        ttk.Button(
            button_frame,
            text="Sposta selezionato in File 2",
            command=self.move_selected_to_file2
        ).pack(side=tk.LEFT, padx=5)
        ttk.Button(
            button_frame,
            text="Sposta selezionato in File 1",
            command=self.move_selected_to_file1
        ).pack(side=tk.LEFT, padx=5)
    
    def setup_style(self):
        style = ttk.Style()
        # Tema di base compatibile con personalizzazioni
        style.theme_use("clam")

        # Palette dark molto scura in toni di grigio
        dark_bg = "#020617"        # sfondo finestra quasi nero
        dark_surface = "#020617"   # superfici / pannelli
        dark_surface_alt = "#030712"
        dark_input = "#020617"     # campi input
        text_primary = "#e5e7eb"   # testo principale chiaro ma non bianco puro
        text_muted = "#9ca3af"
        button_bg = "#3f3f46"      # grigio per i bottoni
        button_hover = "#52525b"   # grigio leggermente più chiaro in hover
        button_border = "#52525b"
        button_disabled_bg = "#27272a"
        button_disabled_fg = "#6b7280"
        border_color = "#1f2933"   # bordi / separatori

        # Sfondo finestra principale
        self.root.configure(bg=dark_bg)

        # Frame, etichette e pulsanti
        style.configure("TFrame", background=dark_surface)
        style.configure("TLabel", background=dark_surface, foreground=text_primary)
        style.configure(
            "TButton",
            background=button_bg,
            foreground=text_primary,
            bordercolor=button_border,
            focusthickness=1,
            focuscolor=button_border,
        )
        style.map(
            "TButton",
            background=[("active", button_hover), ("disabled", button_disabled_bg)],
            foreground=[("disabled", button_disabled_fg)],
        )

        # Notebook (tab)
        style.configure("TNotebook", background=dark_bg, borderwidth=0)
        style.configure(
            "TNotebook.Tab",
            background=dark_surface_alt,
            foreground=text_muted,
            padding=(12, 6),
        )
        style.map(
            "TNotebook.Tab",
            background=[("selected", dark_bg)],
            foreground=[("selected", text_primary)],
        )

        # Treeview (tabella risultati)
        style.configure(
            "Treeview",
            background=dark_surface_alt,
            foreground=text_primary,
            fieldbackground=dark_surface_alt,
            bordercolor=border_color,
            rowheight=22,
        )
        style.map(
            "Treeview",
            background=[("selected", "#374151")],
            foreground=[("selected", text_primary)],
        )
        style.configure(
            "Treeview.Heading",
            background=dark_bg,
            foreground=text_muted,
            bordercolor=border_color,
            relief="flat",
        )
        style.map("Treeview.Heading", background=[("active", dark_bg)])

        # Campi di input (Entry, Combobox)
        style.configure(
            "TEntry",
            fieldbackground=dark_input,
            foreground=text_primary,
            bordercolor=border_color,
            insertcolor=text_primary,
        )
        style.configure(
            "Dark.TCombobox",
            fieldbackground=dark_input,
            foreground=text_primary,
            background=dark_input,
            bordercolor=border_color,
            arrowcolor=text_primary,
        )
        # Forza i colori anche nello stato "readonly" (che altrimenti usa grigio di sistema)
        style.map(
            "Dark.TCombobox",
            fieldbackground=[("readonly", dark_input), ("!disabled", dark_input)],
            background=[("readonly", dark_input), ("!disabled", dark_input)],
            foreground=[("readonly", text_primary), ("!disabled", text_primary)],
        )
        # Forza anche la lista a usare colori scuri e testo chiaro
        self.root.option_add("*TCombobox*Listbox.background", dark_surface_alt)
        self.root.option_add("*TCombobox*Listbox.foreground", text_primary)
        self.root.option_add("*TCombobox*Listbox.selectBackground", "#374151")
        self.root.option_add("*TCombobox*Listbox.selectForeground", text_primary)
    def setup_result_tabs(self):
        # Tab per elementi solo in file1
        self.tab1_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.tab1_frame, text="Solo in File 1")
        
        self.tree1 = ttk.Treeview(self.tab1_frame, show="headings")
        scrollbar1_y = ttk.Scrollbar(self.tab1_frame, orient=tk.VERTICAL, command=self.tree1.yview)
        scrollbar1_x = ttk.Scrollbar(self.tab1_frame, orient=tk.HORIZONTAL, command=self.tree1.xview)
        self.tree1.configure(yscrollcommand=scrollbar1_y.set, xscrollcommand=scrollbar1_x.set)
        
        self.tree1.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar1_y.grid(row=0, column=1, sticky=(tk.N, tk.S))
        scrollbar1_x.grid(row=1, column=0, sticky=(tk.W, tk.E))
        
        self.tab1_frame.columnconfigure(0, weight=1)
        self.tab1_frame.rowconfigure(0, weight=1)
        
        # Tab per elementi solo in file2
        self.tab2_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.tab2_frame, text="Solo in File 2")
        
        self.tree2 = ttk.Treeview(self.tab2_frame, show="headings")
        scrollbar2_y = ttk.Scrollbar(self.tab2_frame, orient=tk.VERTICAL, command=self.tree2.yview)
        scrollbar2_x = ttk.Scrollbar(self.tab2_frame, orient=tk.HORIZONTAL, command=self.tree2.xview)
        self.tree2.configure(yscrollcommand=scrollbar2_y.set, xscrollcommand=scrollbar2_x.set)
        
        self.tree2.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar2_y.grid(row=0, column=1, sticky=(tk.N, tk.S))
        scrollbar2_x.grid(row=1, column=0, sticky=(tk.W, tk.E))
        
        self.tab2_frame.columnconfigure(0, weight=1)
        self.tab2_frame.rowconfigure(0, weight=1)
        
        
        self.tab_stats = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_stats, text="Statistiche")
        
        self.stats_text = tk.Text(self.tab_stats, height=15, width=60)
        # Allinea il box di testo alla palette dark grigia
        self.stats_text.configure(
            bg="#020617",
            fg="#e5e7eb",
            insertbackground="#e5e7eb"
        )
        stats_scrollbar = ttk.Scrollbar(self.tab_stats, orient=tk.VERTICAL, command=self.stats_text.yview)
        self.stats_text.configure(yscrollcommand=stats_scrollbar.set)
        
        self.stats_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        stats_scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        self.tab_stats.columnconfigure(0, weight=1)
        self.tab_stats.rowconfigure(0, weight=1)
    
    def select_file(self, file_num):
        filename = filedialog.askopenfilename(
            title=f"Seleziona File CSV {file_num}",
            filetypes=[("File CSV", "*.csv"), ("Tutti i file", "*.*")]
        )
        
        if filename:
            if file_num == 1:
                self.file1_path.set(filename)
            else:
                self.file2_path.set(filename)
            
            # Carica il file e aggiorna le colonne disponibili
            self.load_files_and_update_columns()
    
    def load_files_and_update_columns(self):
        try:
            if self.file1_path.get() and self.file2_path.get():
                # Carica entrambi i file
                self.df1 = pd.read_csv(self.file1_path.get())
                self.df2 = pd.read_csv(self.file2_path.get())
                
                # Trova colonne comuni
                common_columns = set(self.df1.columns) & set(self.df2.columns)
                columns_list = sorted(common_columns)
                self.column_combo['values'] = columns_list
                
                if columns_list:
                    # Prova a selezionare "Username" in modo case-insensitive
                    default_col = None
                    for col in columns_list:
                        if col == "Username":
                            default_col = col
                            break
                    if default_col is None:
                        for col in columns_list:
                            if col.lower() == "username":
                                default_col = col
                                break
                    if default_col is None:
                        default_col = columns_list[0]

                    self.column_combo.set(default_col)
                    messagebox.showinfo("Successo", f"File caricati correttamente!\nColonne comuni trovate: {len(common_columns)}")
                else:
                    messagebox.showwarning("Attenzione", "Nessuna colonna comune trovata tra i due file!")
                    
        except Exception as e:
            messagebox.showerror("Errore", f"Errore nel caricamento dei file:\n{str(e)}")
    
    def compare_files(self):
        if not self.df1 is not None or not self.df2 is not None:
            messagebox.showerror("Errore", "Carica prima entrambi i file CSV!")
            return
        
        if not self.column_combo.get():
            messagebox.showerror("Errore", "Seleziona una colonna da confrontare!")
            return
        
        try:
            column_name = self.column_combo.get()
            self.current_column = column_name
            
            # Trova le differenze
            set1 = set(self.df1[column_name].astype(str))
            set2 = set(self.df2[column_name].astype(str))
            
            only_in_file1 = set1 - set2
            only_in_file2 = set2 - set1
            
            # Filtra i dataframe per le differenze
            self.df1_unique = self.df1[self.df1[column_name].astype(str).isin(only_in_file1)]
            self.df2_unique = self.df2[self.df2[column_name].astype(str).isin(only_in_file2)]
            
            # Aggiorna la visualizzazione
            self.update_treeview(self.tree1, self.df1_unique)
            self.update_treeview(self.tree2, self.df2_unique)
            self.update_statistics(column_name, len(only_in_file1), len(only_in_file2))
            
            messagebox.showinfo("Confronto completato", 
                              f"Confronto completato!\n"
                              f"Elementi solo in File 1: {len(only_in_file1)}\n"
                              f"Elementi solo in File 2: {len(only_in_file2)}")
            
        except Exception as e:
            messagebox.showerror("Errore", f"Errore durante il confronto:\n{str(e)}")
    
    def update_treeview(self, tree, dataframe):
        # Pulisce il treeview
        for item in tree.get_children():
            tree.delete(item)
        
        if dataframe.empty:
            return
        
        # Configura le colonne
        tree["columns"] = list(dataframe.columns)
        tree["show"] = "headings"
        
        for col in dataframe.columns:
            tree.heading(col, text=col)
            tree.column(col, width=100)
        
        # Inserisce i dati
        for index, row in dataframe.iterrows():
            tree.insert("", "end", values=list(row))
    
    def update_statistics(self, column_name, count1, count2):
        stats = f"""STATISTICHE CONFRONTO
========================

Colonna analizzata: {column_name}

File 1: {os.path.basename(self.file1_path.get())}
- Righe totali: {len(self.df1)}
- Valori unici nella colonna: {self.df1[column_name].nunique()}
- Elementi solo in questo file: {count1}

File 2: {os.path.basename(self.file2_path.get())}
- Righe totali: {len(self.df2)}
- Valori unici nella colonna: {self.df2[column_name].nunique()}
- Elementi solo in questo file: {count2}

RIEPILOGO DIFFERENZE
====================
- Elementi comuni: {self.df1[column_name].nunique() + self.df2[column_name].nunique() - count1 - count2}
- Elementi solo in File 1: {count1}
- Elementi solo in File 2: {count2}
- Totale elementi unici: {count1 + count2 + (self.df1[column_name].nunique() + self.df2[column_name].nunique() - count1 - count2)}
"""
        
        self.stats_text.delete(1.0, tk.END)
        self.stats_text.insert(1.0, stats)
    
    def export_results(self, export_type):
        if not hasattr(self, 'df1_unique') or not hasattr(self, 'df2_unique'):
            messagebox.showerror("Errore", "Esegui prima il confronto!")
            return
        
        try:
            if export_type == "only_file1":
                filename = filedialog.asksaveasfilename(
                    defaultextension=".csv",
                    filetypes=[("File CSV", "*.csv")],
                    title="Salva elementi solo in File 1"
                )
                if filename:
                    self.df1_unique.to_csv(filename, index=False)
                    messagebox.showinfo("Successo", f"Elementi solo in File 1 esportati in:\n{filename}")
            
            elif export_type == "only_file2":
                filename = filedialog.asksaveasfilename(
                    defaultextension=".csv",
                    filetypes=[("File CSV", "*.csv")],
                    title="Salva elementi solo in File 2"
                )
                if filename:
                    self.df2_unique.to_csv(filename, index=False)
                    messagebox.showinfo("Successo", f"Elementi solo in File 2 esportati in:\n{filename}")
            
            elif export_type == "all":
                folder = filedialog.askdirectory(title="Seleziona cartella per i risultati")
                if folder:
                    base_name = "confronto_csv"
                    
                    file1_path = os.path.join(folder, f"{base_name}_solo_file1.csv")
                    file2_path = os.path.join(folder, f"{base_name}_solo_file2.csv")
                    
                    self.df1_unique.to_csv(file1_path, index=False)
                    self.df2_unique.to_csv(file2_path, index=False)
                    
                    messagebox.showinfo("Successo", 
                                      f"Tutti i risultati esportati in:\n"
                                      f"{file1_path}\n"
                                      f"{file2_path}")
        
        except Exception as e:
            messagebox.showerror("Errore", f"Errore durante l'esportazione:\n{str(e)}")

    def move_selected_to_file2(self):
        self._move_by_key(
            source_tree=self.tree1,
            source_df_attr="df1",
            target_df_attr="df2"
        )

    def move_selected_to_file1(self):
        self._move_by_key(
            source_tree=self.tree2,
            source_df_attr="df2",
            target_df_attr="df1"
        )

    def _move_by_key(self, source_tree, source_df_attr, target_df_attr):
        if not hasattr(self, "current_column"):
            messagebox.showerror("Errore", "Esegui prima il confronto.")
            return

        selected = source_tree.focus()
        if not selected:
            messagebox.showerror("Errore", "Seleziona prima una riga.")
            return

        values = list(source_tree.item(selected, "values"))
        if not values:
            messagebox.showerror("Errore", "Impossibile leggere i valori della riga selezionata.")
            return

        source_df = getattr(self, source_df_attr)
        target_df = getattr(self, target_df_attr)

        cols = list(source_df.columns)
        if len(cols) != len(values):
            messagebox.showerror("Errore", "Numero di colonne non corrispondente tra tabella e DataFrame.")
            return

        row_series = pd.Series(values, index=cols).astype(str)

        mask = (source_df.astype(str) == row_series).all(axis=1)
        rows_to_move = source_df[mask]
        if rows_to_move.empty:
            messagebox.showwarning("Attenzione", "Nessuna riga trovata da spostare.")
            return

        source_df = source_df[~mask]
        target_df = pd.concat([target_df, rows_to_move], ignore_index=True)

        setattr(self, source_df_attr, source_df)
        setattr(self, target_df_attr, target_df)

        # Salva le modifiche direttamente nei file originali
        try:
            if self.file1_path.get() and hasattr(self, "df1") and self.df1 is not None:
                self.df1.to_csv(self.file1_path.get(), index=False)
            if self.file2_path.get() and hasattr(self, "df2") and self.df2 is not None:
                self.df2.to_csv(self.file2_path.get(), index=False)
        except Exception as e:
            messagebox.showerror("Errore", f"Errore durante il salvataggio dei file:\n{str(e)}")

        self.compare_files()

def main():
    root = tk.Tk()
    app = CSVComparator(root)
    root.mainloop()

if __name__ == "__main__":
    main()