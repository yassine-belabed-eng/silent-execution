# Silent Execution (P4)

Mini-projet de Sécurité Informatique, 3LI ESSTHS, 2026/2027.
Auteur : belabed yassine (travail individuel).

Une calculatrice Python qui rejoue, à la demande, un incident de type
rançongiciel sur des données inventées. Tout se passe en mémoire : le programme
ne lit aucun vrai fichier ni aucun vrai profil de navigateur, ne chiffre rien et
n'utilise pas le réseau.

## Installation

Python 3.10 ou plus récent. Aucune bibliothèque à installer avec pip.
Tkinter est inclus avec Python sous Windows. Sous Ubuntu ou Debian :
`sudo apt install python3-tk`.

## Lancement

```
python calculatrice.py
```

Sous Linux et macOS, remplacer `python` par `python3`.

Sans fenêtre, les trois scénarios dans le terminal : `python demo_console.py`

Tests : `python -m unittest -v`

## Reproduire la démonstration

1. Faire un calcul, par exemple `12*(3+4)` : la calculatrice affiche `84`.
2. Cliquer sur « Simuler un incident (données fictives) ».
3. Choisir un scénario, puis « Étape suivante » ou « Tout exécuter ».
4. Lire les compteurs et le journal. « Réinitialiser » recommence le scénario.

| Scénario | Contenu | Résultat attendu |
|---|---|---|
| A | profil complet, 3 fichiers | 2 identifiants, 3 cookies, 4 pages ; 3 fichiers bloqués puis restaurés |
| B | catégorie « cookies » absente, 2 fichiers | 1 identifiant, 0 cookie (absente), 2 pages ; 2 fichiers bloqués puis restaurés |
| C | F01 bloqué deux fois puis restauré | 2 tentatives, 1 changement d'état, 1 fichier indisponible, puis 0 |

Un exemple de journal horodaté est dans `exemples/journal_exemple.txt`.

## Rejouer un scénario inédit

Cliquer sur « Modifier le scénario », changer le texte JSON, puis « Charger ce
scénario ». Pour une catégorie absente, supprimer sa ligne dans `profil`.
Étapes possibles : `lire_profil`, `bloquer F01`, `restaurer F01`, `verifier`.

## Organisation du code

| Fichier | Rôle |
|---|---|
| `calculatrice.py` | fenêtres (calculatrice et simulation) |
| `calcul.py` | calcul de l'expression, sans `eval()` |
| `simulation.py` | registre, compteurs, blocage, restauration, journal |
| `scenarios.py` | scénarios fictifs et contrôle du JSON saisi |
| `demo_console.py` | démonstration dans le terminal |
| `test_projet.py` | tests automatiques |

## Décision importante

Le nombre de fichiers indisponibles est calculé à partir des états du registre,
et non en ajoutant 1 à chaque tentative. Bloquer deux fois F01 donne donc deux
tentatives, un seul changement d'état et un seul fichier indisponible.

## Limites

- Aucun chiffrement réel : « bloqué » est un mot dans un dictionnaire.
- La restauration réussit toujours, car l'état initial est gardé en mémoire.
  Dans un vrai incident, elle dépend de sauvegardes saines.
- Le journal est perdu à la fermeture, sauf si on utilise « Copier le journal ».

## Aide extérieure

Le code, les tests et ce README ont été écrits avec l'aide de l'IA Claude
(Anthropic), à partir de l'énoncé du cours.
