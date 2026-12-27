"""Rejoue les scénarios dans le terminal, sans fenêtre.

Lancement : python demo_console.py
"""

import sys

from scenarios import SCENARIOS
from simulation import Simulation, journal_en_texte


def main():
    sys.stdout.reconfigure(encoding="utf-8")  # accents sous Windows
    for scenario in SCENARIOS:
        sim = Simulation(scenario)
        sim.tout_executer()
        print(f"=== Scénario {scenario['titre']} ===")
        print("Avant l'incident   :", sim.compteurs_avant)
        print("Après blocage      :", sim.compteurs_incident)
        print("Après restauration :", sim.compteurs())
        print(journal_en_texte(sim.journal))
        print()


if __name__ == "__main__":
    main()
