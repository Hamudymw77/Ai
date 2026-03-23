import tkinter as tk
from tkinter import ttk, messagebox
import joblib
import pandas as pd
import os


# Cesty k souborům modelu
MODEL_PATH = os.path.join('models', 'fotbal_model.pkl')
ENCODER_PATH = os.path.join('models', 'team_encoder.pkl')

class FotbalApp:
    def __init__(self, root):
        self.root = root
        self.root.title("FootyPredictor v1.0 - AI Analýza")
        self.root.geometry("500x450")
        self.root.resizable(False, False)
        
        # Načtení modelu
        self.model = None
        self.le = None
        self.tymy = []
        self.nacti_model()
        
        # --- GRAFICKÉ ROZHRANÍ (GUI) ---
        # Nadpis
        lbl_title = tk.Label(root, text="⚽ Predikce Fotbalových Zápasů", font=("Helvetica", 16, "bold"))
        lbl_title.pack(pady=20)
        
        # Výběr domácích
        frame_home = tk.Frame(root)
        frame_home.pack(pady=5)
        tk.Label(frame_home, text="Domácí tým:", width=15, anchor='e').pack(side=tk.LEFT)
        self.combo_home = ttk.Combobox(frame_home, values=self.tymy, width=30, state="readonly")
        self.combo_home.pack(side=tk.LEFT, padx=5)
        
        # Výběr hostů
        frame_away = tk.Frame(root)
        frame_away.pack(pady=5)
        tk.Label(frame_away, text="Hostující tým:", width=15, anchor='e').pack(side=tk.LEFT)
        self.combo_away = ttk.Combobox(frame_away, values=self.tymy, width=30, state="readonly")
        self.combo_away.pack(side=tk.LEFT, padx=5)
        
        # Zadání kurzů (pro větší realističnost modelu)
        lbl_odds = tk.Label(root, text="Zadejte aktuální kurzy (nepovinné):", font=("Arial", 10, "italic"))
        lbl_odds.pack(pady=(20, 5))
        
        frame_odds = tk.Frame(root)
        frame_odds.pack()
        
        tk.Label(frame_odds, text="1 (Domácí):").grid(row=0, column=0, padx=5)
        self.entry_odds_h = tk.Entry(frame_odds, width=8)
        self.entry_odds_h.insert(0, "2.50") # Výchozí hodnota
        self.entry_odds_h.grid(row=0, column=1, padx=5)
        
        tk.Label(frame_odds, text="0 (Remíza):").grid(row=0, column=2, padx=5)
        self.entry_odds_d = tk.Entry(frame_odds, width=8)
        self.entry_odds_d.insert(0, "3.20")
        self.entry_odds_d.grid(row=0, column=3, padx=5)
        
        tk.Label(frame_odds, text="2 (Hosté):").grid(row=0, column=4, padx=5)
        self.entry_odds_a = tk.Entry(frame_odds, width=8)
        self.entry_odds_a.insert(0, "2.80")
        self.entry_odds_a.grid(row=0, column=5, padx=5)
        
        # Tlačítko Predikce
        self.btn_predict = tk.Button(root, text="VYPOČÍTAT PRAVDĚPODOBNOST", command=self.predikuj, 
                                     bg="#4CAF50", fg="white", font=("Arial", 12, "bold"), height=2)
        self.btn_predict.pack(pady=30, fill=tk.X, padx=50)
        
        # Výsledek
        self.lbl_result = tk.Label(root, text="", font=("Arial", 14), fg="#333")
        self.lbl_result.pack(pady=10)
        
    def nacti_model(self):
        try:
            self.model = joblib.load(MODEL_PATH)
            self.le = joblib.load(ENCODER_PATH)
            # Získáme seznam týmů z enkodéru a seřadíme je abecedně
            self.tymy = sorted(list(self.le.classes_))
            print("Model úspěšně načten.")
        except FileNotFoundError:
            messagebox.showerror("Chyba", "Nenalezeny soubory modelu!\nUjistěte se, že jsou ve složce 'models'.")
            self.tymy = ["Chyba načítání"]
        except Exception as e:
            messagebox.showerror("Chyba", f"Neočekávaná chyba: {e}")

    def predikuj(self):
        domaci = self.combo_home.get()
        hoste = self.combo_away.get()
        
        if not domaci or not hoste:
            messagebox.showwarning("Pozor", "Vyberte prosím oba týmy.")
            return
            
        if domaci == hoste:
            messagebox.showwarning("Pozor", "Tým nemůže hrát sám se sebou.")
            return
            
        try:
            # Příprava dat pro model
            # Musíme převést názvy na čísla pomocí našeho Enkodéru
            team_h_id = self.le.transform([domaci])[0]
            team_a_id = self.le.transform([hoste])[0]
            
            # Načtení kurzů z inputů
            odds_h = float(self.entry_odds_h.get())
            odds_d = float(self.entry_odds_d.get())
            odds_a = float(self.entry_odds_a.get())
            
            # Vytvoření řádku dat (stejný formát jako při trénování!)
            # Pořadí: HomeTeam_Encoded, AwayTeam_Encoded, B365H, B365D, B365A
            vstupni_data = [[team_h_id, team_a_id, odds_h, odds_d, odds_a]]
            
            # Predikce
            vysledek_kod = self.model.predict(vstupni_data)[0]
            pravdepodobnost = self.model.predict_proba(vstupni_data)[0]
            
            # Interpretace výsledku
            mapa_vysledku = {'H': 'Výhra DOMÁCÍCH', 'D': 'REMÍZA', 'A': 'Výhra HOSTŮ'}
            text_vysledku = mapa_vysledku.get(vysledek_kod, "Neznámý")
            
            # Zobrazení
            max_prob = max(pravdepodobnost) * 100
            self.lbl_result.config(text=f"AI Predikce: {text_vysledku}\nJistota modelu: {max_prob:.1f} %", fg="blue")
            
        except ValueError:
             messagebox.showerror("Chyba", "Zkontrolujte zadané kurzy. Musí být čísla (např. 2.5).")
        except Exception as e:
             messagebox.showerror("Chyba", f"Nastala chyba při predikci: {e}")

if __name__ == "__main__":
    root = tk.Tk()
    app = FotbalApp(root)
    root.mainloop()