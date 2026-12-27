"""Tests automatiques. Lancement : python -m unittest -v"""

import json
import unittest
from unittest import mock

from calcul import ErreurCalcul, calculer
from scenarios import SCENARIO_A, SCENARIO_B, SCENARIO_C, SCENARIOS, lire_scenario
from simulation import BLOQUE, DISPONIBLE, Simulation


class TestCalcul(unittest.TestCase):
    def test_operations(self):
        cas = {"2+3*4": "14", "(2+3)*4": "20", "7/2": "3.5", "8/2": "4",
               "0.1+0.2": "0.3", "-5+2": "-3"}
        for expression, attendu in cas.items():
            self.assertEqual(calculer(expression), attendu, expression)

    def test_erreurs(self):
        for expression in ("1/0", "2+", "", "abs(1)", "__import__('os')", "2**9", "1e999"):
            with self.assertRaises(ErreurCalcul, msg=expression):
                calculer(expression)


class TestSimulation(unittest.TestCase):
    def test_f01_bloque_deux_fois_puis_restaure(self):
        sim = Simulation(SCENARIO_C)
        observations = []
        for _ in range(3):
            sim.etape_suivante()
            observations.append((sim.etats["F01"], sim.indisponibles()))
        self.assertEqual(observations, [(BLOQUE, 1), (BLOQUE, 1), (DISPONIBLE, 0)])
        self.assertEqual(sim.tentatives, 2)
        self.assertEqual(sim.blocages_reels, 1)
        self.assertEqual(sim.compteurs_avant["indisponibles"], 0)
        self.assertEqual(sim.compteurs_incident["indisponibles"], 1)

    def test_categorie_absente(self):
        sim = Simulation(SCENARIO_B)
        sim.lire_profil()
        self.assertEqual(sim.lecture, {"identifiants": 1, "cookies": None, "historique": 2})
        self.assertIn("absente", sim.journal[1]["resultat"])

    def test_restauration_complete(self):
        sim = Simulation(SCENARIO_A)
        for _ in range(4):
            sim.etape_suivante()
        self.assertEqual(sim.indisponibles(), 3)
        self.assertFalse(sim.verifier())
        sim.tout_executer()
        self.assertEqual(sim.etats, sim.etats_initiaux)
        self.assertEqual(sim.journal[-1]["resultat"], "registre identique à l'état initial")

    def test_fichier_inconnu(self):
        sim = Simulation(SCENARIO_C)
        sim.bloquer("F99")
        self.assertEqual(sim.indisponibles(), 0)
        self.assertIn("inconnu", sim.journal[0]["resultat"])

    def test_aucun_fichier_reel_ouvert(self):
        with mock.patch("builtins.open", side_effect=AssertionError("fichier réel ouvert")):
            for scenario in SCENARIOS:
                Simulation(scenario).tout_executer()

    def test_journal_sans_mot_de_passe(self):
        sim = Simulation(SCENARIO_A)
        sim.tout_executer()
        self.assertNotIn("FICTIF-", str(sim.journal))


class TestLectureScenario(unittest.TestCase):
    def test_scenarios_fournis_acceptes(self):
        for scenario in SCENARIOS:
            self.assertEqual(lire_scenario(json.dumps(scenario)), scenario)

    def test_scenarios_refuses(self):
        for texte in ("{", "[]", "{}",
                      '{"profil": {}, "fichiers": {}, "etapes": ["supprimer F01"]}',
                      '{"profil": {}, "fichiers": {}, "etapes": ["bloquer"]}',
                      '{"profil": {"cookies": 3}, "fichiers": {}, "etapes": []}',
                      '{"profil": {}, "fichiers": {"F01": "a", "F01": "b"}, "etapes": []}'):
            with self.assertRaises(ValueError, msg=texte):
                lire_scenario(texte)


if __name__ == "__main__":
    unittest.main()
