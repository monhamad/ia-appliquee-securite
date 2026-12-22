# Rapport d'incident : compromission du poste de la scolarité après hameçonnage

*Version relue et corrigée par l'analyste à partir du brouillon généré par la chaîne SOC-Campus.*

## 1. Résumé
Le 30/11/2026, une campagne d'hameçonnage (CAMP-02) imitant le service de scolarité a visé 30 personnes depuis le domaine `univ-exemple-bf.com`, qui imite celui de l'établissement (`univ-exemple.bf`). 4 personnes ont cliqué ; **a.ouedraogo** (service de la scolarité) a envoyé des données, très probablement ses identifiants, à 8 h 32.

À partir de 9 h 10, son poste **pc-scolarite-01** a :
- **balayé le réseau interne** (9 h 10 - 9 h 25 : 39 postes et 6 serveurs sondés, plus de 1 000 ports) ;
- mené une **attaque par force brute SSH contre le serveur des notes `srv-notes`** (9 h 40 - 9 h 55, 399 tentatives détectées) ;
- **communiqué à 23 reprises avec l'adresse externe `203.0.113.66`** (10 h 07 - 10 h 39).

On ignore à ce stade si la force brute a réussi et si des données ont été consultées ou extraites.

- **Priorité** : INC-034 P = 25,0 (critique) ; CAMP-02 P = 19,1 (critique)
- **Statut** : 12 actions approuvées et exécutées (en simulation), aucune en attente

## 2. Périmètre
- **Poste compromis** : pc-scolarite-01 (10.10.2.11), poste de la scolarité avec accès à la base des notes, criticité 4
- **Compte compromis** : a.ouedraogo
- **Actif attaqué** : `srv-notes` (base des notes et des diplômes, criticité 5), par force brute SSH
- **Actifs sondés lors du balayage (sans attaque observée)** : `srv-ad`, `srv-fichiers`, `srv-mail`, `srv-moodle`, `srv-web`, et 39 postes de travail dont pc-scolarite-02, pc-compta-01 et pc-direction-01
- **Adresse externe en relation avec le poste** : `203.0.113.66`

## 3. Chronologie
| Début | Fin | Événement |
|---|---|---|
| 08:12 | 08:19 | Réception de 30 courriels de `service.scolarite@univ-exemple-bf.com` (liens vers `scolarite-univ-exemple.web.app` et `univ-exemple-bf.com.verification-compte.xyz`, score URL 0,97) |
| 08:31 | 08:31 | a.ouedraogo ouvre un lien de la campagne (lien probablement transféré : il ne figurait pas dans le courriel qu'elle a reçu) |
| 08:32 | 08:32 | **Envoi de données (requête POST) vers ce lien : identifiants probablement volés** |
| 08:44 | 09:12 | Trois autres personnes ouvrent un lien de la campagne (etudiant.03, etudiant.17, f.compaore), sans envoi de données observé |
| 09:10 | 09:25 | **Balayage interne** depuis pc-scolarite-01 : 1 995 alertes, 39 postes (821 ports) et 6 serveurs (238 ports) |
| 09:40 | 09:55 | **Force brute SSH contre `srv-notes`** (port 22) : 399 alertes de la forêt aléatoire |
| 10:07 | 10:39 | **Communications répétées vers `203.0.113.66`** : 23 alertes de l'autoencodeur |

Les 24 alertes isolées vers d'autres adresses externes (une par adresse, réparties de 8 h 09 à 11 h 26) ont été jugées sans lien avec l'attaque : elles correspondent au bruit habituel de l'autoencodeur.

## 4. Détection
- **2 423 alertes liées à l'attaque** dans INC-034 (sur 2 447), issues des trois détecteurs :
  - modèle d'URL (TP 3) : campagne, clic et envoi de données (score 0,97) ;
  - autoencodeur (TP 2) : balayage et communications externes (erreur jusqu'à 1,86 pour un seuil de 0,25) ;
  - forêt aléatoire (TP 1) : force brute SSH (probabilité jusqu'à 1,00).
- Le domaine expéditeur ressemble à 82 % à celui de l'établissement.
- Aucun détecteur n'aurait suffi seul : la force brute n'est vue que par la forêt, le balayage et les communications externes que par l'autoencodeur.

## 5. Analyse
Le déroulé correspond à une attaque en plusieurs étapes : vol d'identifiants par hameçonnage, puis activité malveillante depuis le poste de la victime (reconnaissance du réseau, tentative d'accès au serveur des notes, communication avec l'extérieur).

**Hypothèses, non vérifiées à ce stade** :
- le poste exécute probablement un logiciel malveillant ou un outil d'accès à distance, puisque le balayage part du poste lui-même 38 minutes après le vol d'identifiants. Le mode d'infection n'a pas été observé ;
- l'adresse `203.0.113.66` est probablement un serveur contrôlé par l'attaquant (commande ou exfiltration). Le contenu des échanges n'est pas connu ;
- le succès éventuel de la force brute n'est pas connu.

## 6. Actions
| Action | Description | Impact | Statut | Décideur |
|---|---|---|---|---|
| ACT-003 | Bloquer le domaine expéditeur univ-exemple-bf.com sur la messagerie | moyen | approuvée | ouedraogo.soc |
| ACT-004 | Bloquer l'hôte scolarite-univ-exemple.web.app au proxy web | moyen | approuvée | ouedraogo.soc |
| ACT-005 | Bloquer l'hôte univ-exemple-bf.com.verification-compte.xyz au proxy web | moyen | approuvée | ouedraogo.soc |
| ACT-006 | Retirer les 30 courriels des boîtes de réception | faible | approuvée | ouedraogo.soc |
| ACT-007 | Prévenir les 30 destinataires | faible | approuvée | ouedraogo.soc |
| ACT-008 | Réinitialiser le mot de passe de a.ouedraogo et fermer ses sessions (CAMP-02 et INC-034) | moyen | approuvée | ouedraogo.soc |
| ACT-009 à ACT-011 | Réinitialiser le mot de passe de etudiant.03, etudiant.17 et f.compaore | moyen | approuvée | ouedraogo.soc |
| ACT-013 | Isoler le poste pc-scolarite-01 du réseau | fort | approuvée | ouedraogo.soc |
| ACT-014 | Bloquer l'adresse externe 203.0.113.66 au pare-feu | moyen | approuvée | ouedraogo.soc |
| ACT-015 | Examiner les journaux d'authentification de srv-notes | faible | approuvée | ouedraogo.soc |

## 7. Impact (à établir)
- **Compte a.ouedraogo** : compromis. Rechercher toute utilisation depuis 8 h 32 (messagerie, `srv-ad`, accès à la base des notes).
- **Serveur des notes** : vérifier si une connexion SSH a réussi entre 9 h 40 et 9 h 55 et contrôler l'intégrité de la base (notes modifiées ou consultées).
- **Données** : vérifier le volume échangé avec `203.0.113.66` (possible extraction de données).

## 8. Recommandations
1. **Préserver les preuves avant toute remise en état** : copie du disque et de la mémoire de pc-scolarite-01, conservation des journaux de `srv-notes`, `srv-ad`, du proxy et du pare-feu.
2. Réinstaller ensuite pc-scolarite-01 avant sa remise en service.
3. Rechercher `203.0.113.66` et les domaines de la campagne dans tous les journaux, pour repérer d'autres machines touchées.
4. Vérifier les postes des trois autres personnes qui ont cliqué.
5. Restreindre l'accès SSH à `srv-notes` aux seuls postes d'administration : un poste de la scolarité n'a pas à s'y connecter (cloisonnement du réseau).
6. Activer l'authentification à deux facteurs pour les comptes ayant accès à la base des notes.
7. Sensibiliser le personnel aux domaines imitant celui de l'établissement.
8. Informer la direction et le responsable de la sécurité des systèmes d'information.

## 9. Limites de l'analyse
- L'absence d'alerte ne prouve pas l'absence d'activité : une partie des communications externes a pu ne pas être détectée (l'autoencodeur détectait environ deux tiers de ce type de flux lors de son évaluation).
- Les données du scénario sont simulées à partir de CICIDS2017 et PhiUSIIL : les adresses, utilisateurs et horaires ont été attribués par la simulation.
