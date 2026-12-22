"""
TP 2 - Score d'anomalie d'un flux réseau (autoencodeur entraîné sur le trafic normal du lundi).

Utilisation (flux déjà nettoyés par cicids.py) :
    from anomalie_reseau import score_anomalie, est_anormal
    erreurs = score_anomalie(df)         # erreur de reconstruction, flux par flux
    alertes = est_anormal(df)            # True si erreur >= seuil du TP 2
Nécessite TensorFlow (environnement tp2_env).
"""
import os
import json

import numpy as np

_MODELES = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "modeles")
_modele = None
_cfg = None


def _charger():
    """Charge le modèle et la configuration une seule fois."""
    global _modele, _cfg
    if _modele is None:
        from tensorflow import keras
        _modele = keras.models.load_model(os.path.join(_MODELES, "tp2_autoencodeur.keras"), compile=False)
        with open(os.path.join(_MODELES, "tp2_config.json"), encoding="utf-8") as f:
            _cfg = json.load(f)
        _cfg["moyenne"] = np.array(_cfg["moyenne"], dtype="float32")
        _cfg["ecart"] = np.array(_cfg["ecart"], dtype="float32")


def preparer(df):
    """Même préparation qu'à l'entraînement : colonnes, log signé, standardisation (float32)."""
    _charger()
    X = df[_cfg["colonnes"]].to_numpy(dtype="float32")
    X = np.sign(X) * np.log1p(np.abs(X))
    return ((X - _cfg["moyenne"]) / _cfg["ecart"]).astype("float32")


def score_anomalie(df, taille=200_000):
    """Erreur quadratique moyenne de reconstruction pour chaque flux (plus grand = plus anormal)."""
    X = preparer(df)
    sortie = np.empty(len(X), dtype="float32")
    for i in range(0, len(X), taille):
        bloc = X[i:i + taille]
        sortie[i:i + taille] = np.mean((bloc - _modele.predict(bloc, batch_size=8192, verbose=0)) ** 2, axis=1)
    return sortie


def est_anormal(df, seuil=None):
    """True pour les flux dont l'erreur atteint le seuil (par défaut : 99e centile du TP 2)."""
    _charger()
    return score_anomalie(df) >= (_cfg["seuil"] if seuil is None else seuil)
