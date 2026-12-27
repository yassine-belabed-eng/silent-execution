"""Moteur de la simulation : registre de fichiers fictifs, profil et journal.

Tout reste en mémoire. Ce module n'ouvre aucun fichier, n'utilise pas le
réseau et ne chiffre rien : « bloquer » change seulement un mot dans un
dictionnaire.
"""

from datetime import datetime

DISPONIBLE = "disponible"
BLOQUE = "bloqué"
CATEGORIES = ("identifiants", "cookies", "historique")


class Simulation:
    def __init__(self, scenario, horloge=datetime.now):
        self.scenario = scenario
        self.horloge = horloge  # remplaçable dans les tests
        self.profil = scenario["profil"]
        self.noms = dict(scenario["fichiers"])  # identifiant -> nom fictif
        self.etats_initiaux = {ident: DISPONIBLE for ident in self.noms}
        self.etats = dict(self.etats_initiaux)
        self.tentatives = 0  # demandes de blocage
        self.blocages_reels = 0  # passages disponible -> bloqué
        self.lecture = {}  # catégorie -> nombre d'entrées, ou None si absente
        self.journal = []
        self.position = 0  # prochaine étape du scénario
        self.compteurs_avant = self.compteurs()
        self.compteurs_incident = self.compteurs()  # photo après le dernier blocage

    # --- Compteurs -------------------------------------------------------

    def indisponibles(self):
        """Nombre de fichiers DISTINCTS bloqués.

        On compte les états du registre, pas les tentatives : bloquer deux
        fois F01 donne donc 1 et non 2.
        """
        return sum(etat == BLOQUE for etat in self.etats.values())

    def compteurs(self):
        bloques = self.indisponibles()
        return {
            "disponibles": len(self.etats) - bloques,
            "indisponibles": bloques,
            "tentatives": self.tentatives,
            "blocages réels": self.blocages_reels,
        }

    # --- Journal ---------------------------------------------------------

    def _noter(self, action, identifiant, resultat, avant="-", apres="-"):
        self.journal.append({
            "numero": f"E{len(self.journal) + 1:02d}",
            "heure": self.horloge().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3],
            "action": action,
            "identifiant": identifiant,
            "avant": avant,
            "apres": apres,
            "indisponibles": self.indisponibles(),
            "resultat": resultat,
        })

    # --- Actions ---------------------------------------------------------

    def lire_profil(self):
        """Compte les entrées de chaque catégorie du profil fictif.

        Une catégorie absente est signalée, elle ne provoque pas d'erreur.
        Les valeurs (mots de passe fictifs...) ne sont jamais journalisées.
        """
        autres = [c for c in self.profil if c not in CATEGORIES]
        for categorie in (*CATEGORIES, *autres):
            if categorie in self.profil:
                nombre = len(self.profil[categorie])
                self.lecture[categorie] = nombre
                resultat = f"{nombre} entrée(s) traitée(s)"
            else:
                self.lecture[categorie] = None
                resultat = "catégorie absente, 0 entrée traitée"
            self._noter("LECTURE", categorie, resultat)

    def bloquer(self, identifiant):
        self.tentatives += 1
        avant = self.etats.get(identifiant, "-")
        if identifiant not in self.etats:
            resultat = "échec : fichier inconnu"
        elif avant == BLOQUE:
            resultat = "déjà bloqué, aucun changement"
        else:
            self.etats[identifiant] = BLOQUE
            self.blocages_reels += 1
            resultat = "changement d'état"
        self._noter("BLOCAGE", identifiant, resultat, avant, self.etats.get(identifiant, "-"))
        self.compteurs_incident = self.compteurs()

    def restaurer(self, identifiant):
        if identifiant not in self.etats:
            self._noter("RESTAURATION", identifiant, "échec : fichier inconnu")
            return
        avant = self.etats[identifiant]
        apres = self.etats_initiaux[identifiant]
        self.etats[identifiant] = apres
        resultat = "aucun changement" if avant == apres else "retour à l'état initial"
        self._noter("RESTAURATION", identifiant, resultat, avant, apres)

    def verifier(self):
        """Compare chaque fichier à son état initial et note la conclusion."""
        differents = [i for i in self.etats if self.etats[i] != self.etats_initiaux[i]]
        if differents:
            resultat = "différent de l'état initial : " + ", ".join(differents)
        else:
            resultat = "registre identique à l'état initial"
        self._noter("VERIFICATION", "registre", resultat)
        return not differents

    # --- Déroulement du scénario -----------------------------------------

    def terminee(self):
        return self.position >= len(self.scenario["etapes"])

    def prochaine_etape(self):
        return "aucune" if self.terminee() else self.scenario["etapes"][self.position]

    def etape_suivante(self):
        """Exécute une étape, par exemple « bloquer F01 »."""
        if self.terminee():
            return
        action, *cible = self.scenario["etapes"][self.position].split()
        self.position += 1
        if action == "lire_profil":
            self.lire_profil()
        elif action == "bloquer":
            self.bloquer(cible[0])
        elif action == "restaurer":
            self.restaurer(cible[0])
        elif action == "verifier":
            self.verifier()

    def tout_executer(self):
        while not self.terminee():
            self.etape_suivante()


def journal_en_texte(journal):
    """Met le journal en colonnes pour l'affichage ou la copie."""
    ligne = "{:<4} {:<24} {:<13} {:<13} {:<11} {:<11} {:<6} {}"
    lignes = [ligne.format("N°", "Heure", "Action", "Identifiant",
                           "Avant", "Après", "Indis.", "Résultat")]
    for e in journal:
        lignes.append(ligne.format(e["numero"], e["heure"], e["action"], e["identifiant"],
                                   e["avant"], e["apres"], e["indisponibles"], e["resultat"]))
    return "\n".join(lignes)
