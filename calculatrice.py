"""Calculatrice avec simulation d'incident à la demande.

Lancement : python calculatrice.py
"""

import json
import tkinter as tk
from tkinter import messagebox, ttk

from calcul import ErreurCalcul, calculer
from scenarios import SCENARIOS, lire_scenario
from simulation import BLOQUE, Simulation, journal_en_texte

TOUCHES = ["C", "(", ")", "/",
           "7", "8", "9", "*",
           "4", "5", "6", "-",
           "1", "2", "3", "+",
           "0", ".", "⌫", "="]


class Calculatrice(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Calculatrice")
        self.resizable(False, False)
        self.fenetre_simulation = None

        self.ecran = tk.Entry(self, font=("Arial", 22), justify="right", width=16)
        self.ecran.grid(row=0, column=0, columnspan=4, padx=8, pady=(8, 0), sticky="ew")
        self.ecran.bind("<Return>", lambda _: self.appuyer("="))
        self.ecran.bind("<KP_Enter>", lambda _: self.appuyer("="))
        self.ecran.bind("<Escape>", lambda _: self.appuyer("C"))
        self.ecran.focus()

        self.message = tk.Label(self, fg="#b00020", anchor="e")
        self.message.grid(row=1, column=0, columnspan=4, padx=8, sticky="ew")

        for i, touche in enumerate(TOUCHES):
            tk.Button(self, text=touche, font=("Arial", 16), width=4,
                      command=lambda t=touche: self.appuyer(t)
                      ).grid(row=2 + i // 4, column=i % 4, padx=3, pady=3, sticky="ew")

        tk.Button(self, text="Simuler un incident (données fictives)",
                  command=self.ouvrir_simulation
                  ).grid(row=7, column=0, columnspan=4, padx=8, pady=8, sticky="ew")

    def appuyer(self, touche):
        self.message.config(text="")
        if touche == "C":
            self.ecran.delete(0, tk.END)
        elif touche == "⌫":
            position = self.ecran.index(tk.INSERT)
            if position > 0:
                self.ecran.delete(position - 1)
        elif touche == "=":
            try:
                resultat = calculer(self.ecran.get())
            except ErreurCalcul as erreur:
                self.message.config(text=str(erreur))
                return
            self.ecran.delete(0, tk.END)
            self.ecran.insert(0, resultat)
        else:
            self.ecran.insert(tk.INSERT, touche)

    def ouvrir_simulation(self):
        if self.fenetre_simulation and self.fenetre_simulation.winfo_exists():
            self.fenetre_simulation.lift()
        else:
            self.fenetre_simulation = FenetreSimulation(self)


class FenetreSimulation(tk.Toplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("Silent Execution - simulation en mémoire")
        self.geometry("1160x720")

        haut = tk.Frame(self)
        haut.pack(fill="x", padx=8, pady=8)
        self.choix = ttk.Combobox(haut, state="readonly", width=38,
                                  values=[s["titre"] for s in SCENARIOS])
        self.choix.current(0)
        self.choix.bind("<<ComboboxSelected>>", lambda _: self.charger(SCENARIOS[self.choix.current()]))
        self.choix.pack(side="left")
        self.bouton_etape = tk.Button(haut, text="Étape suivante", command=self.etape)
        self.bouton_tout = tk.Button(haut, text="Tout exécuter", command=self.tout)
        self.bouton_etape.pack(side="left", padx=4)
        self.bouton_tout.pack(side="left")
        for texte, commande in (("Réinitialiser", lambda: self.charger(self.sim.scenario)),
                                ("Modifier le scénario", self.modifier),
                                ("Copier le journal", self.copier)):
            tk.Button(haut, text=texte, command=commande).pack(side="left", padx=4)

        self.prochaine = tk.Label(self, anchor="w", font=("Arial", 11, "bold"))
        self.prochaine.pack(fill="x", padx=8)

        milieu = tk.Frame(self)
        milieu.pack(fill="x", padx=8, pady=8)
        self.table_profil = self.creer_table(milieu, 5, categorie=("Catégorie du profil", 140),
                                             nombre=("Entrées traitées", 115))
        self.table_fichiers = self.creer_table(milieu, 5, ident=("Fichier", 70), nom=("Nom fictif", 130),
                                               initial=("État initial", 90), actuel=("État actuel", 90))
        self.table_compteurs = self.creer_table(milieu, 5, compteur=("Compteur", 110),
                                                avant=("Avant", 60), incident=("Après blocage", 105),
                                                maintenant=("Maintenant", 90))
        for table in (self.table_profil, self.table_fichiers, self.table_compteurs):
            table.master.pack(side="left", fill="x", expand=True, padx=3)

        self.table_journal = self.creer_table(
            self, 15, numero=("N°", 45), heure=("Heure", 175), action=("Action", 115),
            identifiant=("Identifiant", 100), avant=("Avant", 85), apres=("Après", 85),
            indisponibles=("Indisponibles", 100), resultat=("Résultat", 300))
        self.table_journal.master.pack(fill="both", expand=True, padx=8, pady=(0, 8))
        for table in (self.table_fichiers, self.table_journal):
            table.tag_configure("bloque", background="#f8d0d0", foreground="black")

        self.charger(SCENARIOS[0])

    @staticmethod
    def creer_table(parent, hauteur, **colonnes):
        cadre = tk.Frame(parent)
        table = ttk.Treeview(cadre, columns=list(colonnes), show="headings", height=hauteur)
        for nom, (titre, largeur) in colonnes.items():
            table.heading(nom, text=titre, anchor="w")
            table.column(nom, width=largeur)
        barre = ttk.Scrollbar(cadre, command=table.yview)
        table.configure(yscrollcommand=barre.set)
        barre.pack(side="right", fill="y")
        table.pack(side="left", fill="both", expand=True)
        return table

    # --- Boutons ---------------------------------------------------------

    def charger(self, scenario):
        self.sim = Simulation(scenario)
        self.actualiser()

    def etape(self):
        self.sim.etape_suivante()
        self.actualiser()

    def tout(self):
        self.sim.tout_executer()
        self.actualiser()

    def copier(self):
        self.clipboard_clear()
        self.clipboard_append(journal_en_texte(self.sim.journal))

    def modifier(self):
        """Ouvre l'éditeur JSON pour rejouer un scénario inédit."""
        fenetre = tk.Toplevel(self)
        fenetre.title("Modifier le scénario")
        texte = tk.Text(fenetre, width=90, height=32, undo=True)
        texte.insert("1.0", json.dumps(self.sim.scenario, ensure_ascii=False, indent=2))

        def valider():
            try:
                scenario = lire_scenario(texte.get("1.0", tk.END))
            except ValueError as erreur:
                messagebox.showerror("Scénario refusé", str(erreur), parent=fenetre)
                return
            self.choix.set("Scénario personnalisé")
            self.charger(scenario)
            fenetre.destroy()

        tk.Button(fenetre, text="Charger ce scénario", command=valider).pack(side="bottom", pady=8)
        texte.pack(fill="both", expand=True, padx=8, pady=(8, 0))

    # --- Affichage -------------------------------------------------------

    def actualiser(self):
        sim = self.sim
        self.prochaine.config(text=f"Prochaine étape : {sim.prochaine_etape()}")
        etat_boutons = "disabled" if sim.terminee() else "normal"
        self.bouton_etape.config(state=etat_boutons)
        self.bouton_tout.config(state=etat_boutons)

        self.remplir(self.table_profil, [
            ((categorie, "0 (absente)" if nombre is None else nombre), "")
            for categorie, nombre in sim.lecture.items()])
        self.remplir(self.table_fichiers, [
            ((i, sim.noms[i], sim.etats_initiaux[i], etat), "bloque" if etat == BLOQUE else "")
            for i, etat in sim.etats.items()])
        maintenant = sim.compteurs()
        self.remplir(self.table_compteurs, [
            ((nom, avant, sim.compteurs_incident[nom], maintenant[nom]), "") for nom, avant in sim.compteurs_avant.items()])
        self.remplir(self.table_journal, [
            (tuple(e.values()), "bloque" if e["apres"] == BLOQUE else "") for e in sim.journal])
        if sim.journal:
            self.table_journal.see(self.table_journal.get_children()[-1])

    @staticmethod
    def remplir(table, lignes):
        table.delete(*table.get_children())
        for valeurs, tag in lignes:
            table.insert("", "end", values=valeurs, tags=(tag,))


if __name__ == "__main__":
    Calculatrice().mainloop()
