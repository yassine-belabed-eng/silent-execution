"""Scénarios fictifs. Toutes les données sont inventées.

Étapes possibles : lire_profil, bloquer <id>, restaurer <id>, verifier.
"""

import json

SCENARIO_A = {
    "titre": "A - Profil complet, trois fichiers",
    "profil": {
        "identifiants": [
            {"site": "boutique.example", "utilisateur": "nour.test", "mot_de_passe": "FICTIF-1"},
            {"site": "forum.example", "utilisateur": "nour.test", "mot_de_passe": "FICTIF-2"},
        ],
        "cookies": ["session=fictif-01", "langue=fr", "panier=fictif-02"],
        "historique": ["https://boutique.example/", "https://forum.example/sujet/12",
                       "https://meteo.example/", "https://recettes.example/pain"],
    },
    "fichiers": {"F01": "notes_cours.txt", "F02": "photo_plage.jpg", "F03": "budget.xlsx"},
    "etapes": ["lire_profil", "bloquer F01", "bloquer F02", "bloquer F03",
               "restaurer F01", "restaurer F02", "restaurer F03", "verifier"],
}

SCENARIO_B = {
    "titre": "B - Catégorie « cookies » absente",
    "profil": {
        "identifiants": [
            {"site": "ecole.example", "utilisateur": "sami.test", "mot_de_passe": "FICTIF-3"},
        ],
        "historique": ["https://ecole.example/", "https://biblio.example/"],
    },
    "fichiers": {"F01": "rapport_stage.docx", "F02": "planning.pdf"},
    "etapes": ["lire_profil", "bloquer F01", "bloquer F02",
               "restaurer F01", "restaurer F02", "verifier"],
}

# Vérification complémentaire de l'énoncé : deux tentatives sur un seul fichier.
SCENARIO_C = {
    "titre": "C - F01 bloqué deux fois puis restauré",
    "profil": {"identifiants": [], "cookies": [], "historique": []},
    "fichiers": {"F01": "journal_projet.txt"},
    "etapes": ["bloquer F01", "bloquer F01", "restaurer F01", "verifier"],
}

SCENARIOS = [SCENARIO_A, SCENARIO_B, SCENARIO_C]


def _sans_doublon(paires):
    """Refuse deux clés identiques : json garderait la dernière sans prévenir."""
    resultat = {}
    for cle, valeur in paires:
        if cle in resultat:
            raise ValueError(f"« {cle} » est écrit deux fois")
        resultat[cle] = valeur
    return resultat


def lire_scenario(texte):
    """Transforme le texte JSON saisi dans la fenêtre en scénario vérifié."""
    try:
        scenario = json.loads(texte, object_pairs_hook=_sans_doublon)
    except json.JSONDecodeError as erreur:
        raise ValueError(f"JSON invalide, ligne {erreur.lineno} : {erreur.msg}") from None
    if not isinstance(scenario, dict):
        raise ValueError("Le scénario doit être un objet JSON { ... }")
    for cle, type_attendu in (("profil", dict), ("fichiers", dict), ("etapes", list)):
        if not isinstance(scenario.get(cle), type_attendu):
            raise ValueError(f"« {cle} » est manquant ou mal écrit")
    for categorie, entrees in scenario["profil"].items():
        if not isinstance(entrees, list):
            raise ValueError(f"La catégorie « {categorie} » doit être une liste [ ... ]")
    for etape in scenario["etapes"]:
        mots = etape.split() if isinstance(etape, str) else []
        sans_cible = len(mots) == 1 and mots[0] in ("lire_profil", "verifier")
        avec_cible = len(mots) == 2 and mots[0] in ("bloquer", "restaurer")
        if not (sans_cible or avec_cible):
            raise ValueError(f"Étape inconnue : {etape}")
    return scenario
