"""Calcul d'une expression arithmétique, sans utiliser eval().

eval() exécuterait n'importe quel code Python tapé par l'utilisateur.
Ici, on analyse l'expression avec ast et on n'accepte que les nombres
et les opérations + - * / avec des parenthèses.
"""

import ast
import math
import operator

OPERATIONS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
}


class ErreurCalcul(Exception):
    """Expression impossible à calculer."""


def _evaluer(noeud):
    if isinstance(noeud, ast.Constant) and type(noeud.value) in (int, float):
        return noeud.value
    if isinstance(noeud, ast.UnaryOp) and isinstance(noeud.op, (ast.UAdd, ast.USub)):
        valeur = _evaluer(noeud.operand)
        return -valeur if isinstance(noeud.op, ast.USub) else valeur
    if isinstance(noeud, ast.BinOp) and type(noeud.op) in OPERATIONS:
        gauche = _evaluer(noeud.left)
        droite = _evaluer(noeud.right)
        return OPERATIONS[type(noeud.op)](gauche, droite)
    raise ErreurCalcul("Expression non autorisée")


def calculer(expression):
    """Retourne le résultat de l'expression sous forme de texte."""
    try:
        resultat = _evaluer(ast.parse(expression.strip(), mode="eval").body)
        if isinstance(resultat, float):
            if not math.isfinite(resultat):
                raise ErreurCalcul("Nombre trop grand")
            # 12 chiffres significatifs : 0.1 + 0.2 affiche 0.3
            return f"{resultat:.12g}"
        return str(resultat)
    except ZeroDivisionError:
        raise ErreurCalcul("Division par zéro") from None
    except (SyntaxError, ValueError, OverflowError, RecursionError, MemoryError):
        raise ErreurCalcul("Expression invalide") from None
