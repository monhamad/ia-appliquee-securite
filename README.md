# IA appliquée à la sécurité : de quatre modèles à un SOC de campus

Projet de quatre TP : trois détecteurs d'attaques (flux réseau et URL), puis une chaîne de détection et de réponse qui les fait travailler ensemble.

- **Auteur** : OUEDRAOGO Monhamad, élève ingénieur en informatique, cybersécurité
- **Date** : novembre 2026
- **Portfolio** : [monhamad.github.io](https://monhamad.github.io)

## Résultats

| TP | Sujet | Données | Résultat principal |
|---|---|---|---|
| 1 | Détection d'intrusion par forêt aléatoire | CICIDS2017 | Rappel de 0,995 en découpage aléatoire, mais 0,370 sur des familles d'attaque jamais vues |
| 2 | Détection d'anomalies par autoencodeur | CICIDS2017 (lundi = trafic normal) | PortScan détecté à 99,8 % (contre 0,2 % au TP 1), mais 5,7 % de fausses alertes |
| 3 | Hameçonnage par analyse d'URL | PhiUSIIL | Modèle sur l'hôte normalisé : précision 0,983, rappel 0,668, 0,92 % de faux positifs |
| 4 | Chaîne SOC-Campus | Scénario simulé à partir des TP 1 à 3 | 3 222 alertes → 45 incidents ; incident critique 35 minutes avant le mouvement latéral |

Le détail des méthodes, des choix de seuils et des limites se trouve dans le rapport : [rapport_ia_securite.pdf](rapport_ia_securite.pdf).

## Contenu du dépôt

```
ia-appliquee-securite/
├── README.md
├── requirements.txt
├── rapport_ia_securite.pdf         rapport de projet (TP 1 à 4)
├── carnets/
│   └── tp1.html  tp2.html  tp3.html  tp4.html     carnets exportés (code, résultats, graphiques)
├── commun/
│   ├── cicids.py                   chargement et nettoyage de CICIDS2017
│   ├── anomalie_reseau.py          score d'anomalie de l'autoencodeur (TP 2)
│   └── phishing_url.py             score_url(url) (TP 3)
├── modeles/
│   ├── tp1_rf_binaire.joblib       tp1_config.json
│   ├── tp2_autoencodeur.keras      tp2_config.json
│   └── tp3_score_url.joblib        tp3_config.json
└── tp4_rapports/
    ├── rapport_incident_brouillon.md   rapport généré par la chaîne
    ├── rapport_incident_corrige.md     rapport relu et corrigé par l'analyste
    └── journal_soc.jsonl               journal d'audit de la chaîne
```

## Lire le travail

Les carnets sont des fichiers HTML autonomes : télécharger le fichier voulu et l'ouvrir dans un navigateur. Ils contiennent le code, les résultats et les graphiques, sans rien installer.

## Utiliser les modèles

### Environnement Python

Un seul environnement pour les trois modules : **Python 3.12** (TensorFlow ne prend pas encore en charge les versions plus récentes).

```bash
python -m venv tp2_env
tp2_env\Scripts\activate            # Windows
pip install -r requirements.txt
```

Versions utilisées : Python 3.12.9, numpy 2.5, pandas 3.1, scikit-learn 1.9.1, TensorFlow 2.21, Keras 3.15. Les calculs se font sur processeur ; 16 Go de RAM recommandés pour CICIDS2017.

### Score d'hameçonnage d'une URL (TP 3)

Depuis la racine du dépôt :

```python
import sys
sys.path.append("commun")
from phishing_url import score_url, est_suspecte

score_url("http://paypal-secure-login.xyz/verify")    # 0.998
est_suspecte("https://www.ujkz.bf")                    # False (score 0.423, seuil 0.69)
```

### Score d'anomalie de flux réseau (TP 2)

Nécessite les données CICIDS2017 (voir plus bas) :

```python
import sys
sys.path.append("commun")
from cicids import charger_cicids
from anomalie_reseau import score_anomalie, est_anormal

df = charger_cicids("donnees/MachineLearningCVE")
erreurs = score_anomalie(df.head(1000))
```

Chaque modèle est accompagné d'un fichier JSON dans `modeles/` (colonnes attendues, normalisation, seuil) : les modules appliquent exactement la préparation de l'entraînement.

## Données

Les données brutes ne sont pas incluses (environ 1 Go pour CICIDS2017) et ne sont jamais modifiées.

| Jeu | Où le trouver | Où le placer |
|---|---|---|
| CICIDS2017 (version MachineLearningCVE, 8 CSV) | Site de l'Institut canadien de cybersécurité (UNB) | `donnees/MachineLearningCVE/` |
| PhiUSIIL Phishing URL Dataset | UCI Machine Learning Repository, jeu n° 967 | `donnees/PhiUSIIL/` |

Dans PhiUSIIL, `label = 0` désigne l'hameçonnage ; le TP 3 crée une cible `phishing` (1 = hameçonnage).

## Points importants

- **Évaluation** : les décisions (colonnes, variantes, seuils) sont prises sur une validation ; le test ne sert qu'une fois. Les tests sont construits pour ressembler au terrain : jours jamais vus (TP 1 et 2), hôtes jamais vus (TP 3), scénario jamais vu (TP 4).
- **TP 4** : le squelette et les données de l'enseignant n'ayant pas encore été reçus, le scénario est **simulé** à partir de vrais flux CICIDS2017 et de vraies URL ; les machines, utilisateurs et horaires sont attribués par la simulation. Pour brancher des données réelles, seule la fonction `ingerer` est à adapter. La vérité terrain ne sert qu'à l'évaluation.
- **Garde-fous du TP 4** : aucune action n'est exécutée sans décision de l'analyste ; l'exécution des actions est simulée ; chaque étape est inscrite dans `tp4_rapports/journal_soc.jsonl`.
- **Modèles** : les fichiers `.joblib` sont des objets Python sérialisés (pickle). Ne les charger que depuis une source de confiance, comme ce dépôt.

## Limites

Les résultats reposent sur des jeux de laboratoire (CICIDS2017 date de 2017, PhiUSIIL est biaisé par sa construction) et sur un scénario simulé. Chaque variante n'a été entraînée qu'avec une seule graine. Le détail figure dans le rapport.

## Références

Les jeux de données appartiennent à leurs auteurs et sont à citer selon leurs pages officielles : CICIDS2017 (Canadian Institute for Cybersecurity, Université du Nouveau-Brunswick) et PhiUSIIL Phishing URL Dataset (UCI Machine Learning Repository, jeu n° 967).
