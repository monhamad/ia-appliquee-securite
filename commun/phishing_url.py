"""
TP 3 - Score d'hameçonnage d'une URL (modèle B hôte : TF-IDF + régression logistique).

Utilisation :
    from phishing_url import score_url, est_suspecte
    score_url("http://paypal-secure-login.xyz/verify")   # -> probabilité entre 0 et 1
    est_suspecte("https://www.ujkz.bf")                   # -> True / False (seuil du TP 3)
"""
import os
import json
from urllib.parse import urlsplit

import joblib

# Dossier 'modeles' : à la racine du dépôt, un niveau au-dessus de 'commun'
_MODELES = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "modeles")
_modele = None
_config = None


def hote_normalise(url):
    """Hôte en minuscules, sans schéma, sans 'www.', sans chemin (identique à l'entraînement)."""
    url = str(url).strip()
    if "://" not in url:                     # accepte aussi 'ujkz.bf/actualites'
        url = "http://" + url
    h = (urlsplit(url).hostname or "").lower()
    return h[4:] if h.startswith("www.") else h


def _charger():
    """Charge le modèle et la configuration une seule fois (au premier appel)."""
    global _modele, _config
    if _modele is None:
        _modele = joblib.load(os.path.join(_MODELES, "tp3_score_url.joblib"))
        with open(os.path.join(_MODELES, "tp3_config.json"), encoding="utf-8") as f:
            _config = json.load(f)


def score_url(url):
    """Probabilité (0 à 1) que l'URL soit de l'hameçonnage."""
    _charger()
    return float(_modele.predict_proba([hote_normalise(url)])[0, 1])


def est_suspecte(url, seuil=None):
    """True si le score atteint le seuil (par défaut : celui retenu au TP 3)."""
    _charger()
    return score_url(url) >= (_config["seuil"] if seuil is None else seuil)
