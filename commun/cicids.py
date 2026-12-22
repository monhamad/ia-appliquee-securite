"""
Chargement et nettoyage de CICIDS2017 (version MachineLearningCVE), identiques au TP 1.

Utilisation :
    from cicids import charger_cicids, caracteristiques
    df = charger_cicids(r"...\\donnees\\MachineLearningCVE")
    FEATS = caracteristiques(df)

Étapes (dans l'ordre du TP 1) :
  1. lecture en UTF-8, espaces retirés des noms de colonnes ;
  2. étiquettes : le caractère U+FFFD des attaques web est remplacé par '-' ;
  3. suppression de 'Fwd Header Length.1' (copie exacte de 'Fwd Header Length', vérifié au TP 1) ;
  4. suppression des flux contenant une valeur infinie ou manquante ;
  5. suppression des doublons (mêmes caractéristiques, même étiquette, même jour) ;
  6. passage des caractéristiques en float32.
Le nettoyage est fait jour par jour pour limiter la mémoire ; le résultat est le même
que sur le jeu complet, car les doublons sont définis à l'intérieur d'un même jour.
"""
import os
import glob

import numpy as np
import pandas as pd

NON_CARACTERISTIQUES = ("Label", "jour", "fichier")
ORDRE_JOURS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]


def _jour(chemin):
    """'Friday-WorkingHours-Morning.pcap_ISCX.csv' -> 'Friday'."""
    return os.path.basename(chemin).split("-")[0]


def _lire(chemin):
    """Lit un fichier CSV et applique les étapes 1 à 3."""
    d = pd.read_csv(chemin, encoding="utf-8", low_memory=False)
    d.columns = d.columns.str.strip()
    d["Label"] = d["Label"].str.replace("\ufffd", "-").str.strip()
    if "Fwd Header Length.1" in d.columns:
        d = d.drop(columns=["Fwd Header Length.1"])
    d["fichier"] = os.path.basename(chemin)
    d["jour"] = _jour(chemin)
    return d


def caracteristiques(df):
    """Liste des colonnes de caractéristiques (tout sauf Label, jour, fichier)."""
    return [c for c in df.columns if c not in NON_CARACTERISTIQUES]


def charger_cicids(dossier, jours=None, verbose=True):
    """Charge et nettoie CICIDS2017. 'jours' : liste de jours à garder (par défaut, tous)."""
    par_jour = {}
    for f in sorted(glob.glob(os.path.join(dossier, "*.csv"))):
        par_jour.setdefault(_jour(f), []).append(f)
    if not par_jour:
        raise FileNotFoundError(f"Aucun fichier CSV dans {dossier}")
    jours = [j for j in ORDRE_JOURS if j in par_jour and (jours is None or j in jours)]

    morceaux = []
    for j in jours:
        d = pd.concat([_lire(f) for f in par_jour[j]], ignore_index=True)
        n_brut = len(d)
        feats = caracteristiques(d)
        d[feats] = d[feats].replace([np.inf, -np.inf], np.nan)
        d = d.dropna(subset=feats)                                   # étape 4
        n_inf = n_brut - len(d)
        d = d.drop_duplicates(subset=feats + ["Label", "jour"])      # étape 5
        n_dup = n_brut - n_inf - len(d)
        d[feats] = d[feats].astype("float32")                        # étape 6
        morceaux.append(d)
        if verbose:
            print(f"{j:<10} {n_brut:>8} lus | {n_inf:>5} inf/NaN | {n_dup:>7} doublons | {len(d):>8} gardés")

    df = pd.concat(morceaux, ignore_index=True)
    if verbose:
        print(f"Total : {len(df)} flux, {len(caracteristiques(df))} caractéristiques")
    return df
