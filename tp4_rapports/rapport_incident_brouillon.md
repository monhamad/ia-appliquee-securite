# Rapport d'incident : compromission du poste de la scolarité après hameçonnage

*Brouillon généré automatiquement par la chaîne SOC-Campus le 29/11/2026 à 16:18. À relire avant diffusion.*

## 1. Résumé
Le 30/11/2026, une campagne d'hameçonnage (CAMP-02) imitant le service de scolarité a visé 30 personnes. 4 ont cliqué sur le lien ; **a.ouedraogo** a envoyé ses identifiants. Dans les heures suivantes, son poste **pc-scolarite-01** a présenté une activité de **mouvement latéral** (39 postes contactés, attaques contre srv-ad, srv-fichiers, srv-mail, srv-notes) et des **communications répétées vers une adresse externe** (203.0.113.66).

- **Priorité** : INC-034 P = 25.0 (critique) ; CAMP-02 P = 19.06 (critique)
- **Statut** : 12 action(s) approuvée(s), 0 en attente

## 2. Périmètre
- **Poste compromis** : pc-scolarite-01 (10.10.2.11), Poste de la scolarité (accès à la base des notes), criticité 4
- **Utilisateur** : a.ouedraogo
- **Actifs critiques visés** : pc-compta-01, pc-direction-01, pc-scolarite-02, srv-ad, srv-fichiers, srv-mail, srv-notes
- **Autres personnes ayant cliqué** : etudiant.03, etudiant.17, f.compaore

## 3. Chronologie
| Début | Fin | Événement |
|---|---|---|
| 08:09 | 11:49 | Flux anormaux vers l'extérieur (autoencodeur) : 47 alerte(s) ; cibles principales : externe (47) |
| 08:12 | 08:19 | Réception de 30 courriels de `CAMP-02` (expéditeur service.scolarite@univ-exemple-bf.com, score URL max 0.97) |
| 08:31 | 08:31 | Clic sur un lien de la campagne : 1 alerte(s) |
| 08:32 | 08:32 | **Envoi de données (identifiants) vers le lien** : 1 alerte(s) |
| 09:10 | 09:24 | Flux anormaux vers des machines internes (autoencodeur) : 1995 alerte(s) ; cibles principales : pc-salle-09 (61), pc-salle-26 (60), pc-salle-07 (56) |
| 09:19 | 09:54 | Attaques reconnues par la forêt aléatoire : 403 alerte(s) ; cibles principales : srv-notes (399), pc-salle-23 (1), pc-scolarite-02 (1) |

## 4. Détection
- **2447 alertes** regroupées dans INC-034, issues de : AE, RF, URL
- Probabilité maximale de la forêt aléatoire : 1.00 ; erreur maximale de l'autoencodeur : 1.86 (seuil 0.25) ; score URL : 0.97
- Domaine expéditeur `univ-exemple-bf.com` : similarité 0.82 avec le domaine de l'établissement

## 5. Analyse
Le déroulé est celui d'une attaque en plusieurs étapes : vol d'identifiants par hameçonnage, puis prise de contrôle du poste, reconnaissance du réseau interne (balayage), tentative d'accès au serveur des notes (force brute SSH) et communication avec un serveur externe contrôlé par l'attaquant.

## 6. Actions
| Action | Description | Impact | Statut | Décideur |
|---|---|---|---|---|
| ACT-003 | Bloquer le domaine expéditeur univ-exemple-bf.com sur la messagerie | moyen | approuvée | ouedraogo.soc |
| ACT-004 | Bloquer l'hôte scolarite-univ-exemple.web.app au proxy web | moyen | approuvée | ouedraogo.soc |
| ACT-005 | Bloquer l'hôte univ-exemple-bf.com.verification-compte.xyz au proxy web | moyen | approuvée | ouedraogo.soc |
| ACT-006 | Retirer les 30 courriels des boîtes de réception | faible | approuvée | ouedraogo.soc |
| ACT-007 | Prévenir les 30 destinataires | faible | approuvée | ouedraogo.soc |
| ACT-008 | Réinitialiser le mot de passe de a.ouedraogo et fermer ses sessions | moyen | approuvée | ouedraogo.soc |
| ACT-009 | Réinitialiser le mot de passe de etudiant.03 et fermer ses sessions | moyen | approuvée | ouedraogo.soc |
| ACT-010 | Réinitialiser le mot de passe de etudiant.17 et fermer ses sessions | moyen | approuvée | ouedraogo.soc |
| ACT-011 | Réinitialiser le mot de passe de f.compaore et fermer ses sessions | moyen | approuvée | ouedraogo.soc |
| ACT-013 | Isoler le poste pc-scolarite-01 du réseau | fort | approuvée | ouedraogo.soc |
| ACT-014 | Bloquer l'adresse externe 203.0.113.66 au pare-feu | moyen | approuvée | ouedraogo.soc |
| ACT-015 | Examiner les journaux d'authentification de srv-notes | faible | approuvée | ouedraogo.soc |

## 7. Recommandations
- Vérifier dans les journaux de `srv-notes` et `srv-ad` si une connexion a réussi avec le compte de a.ouedraogo.
- Réinstaller le poste pc-scolarite-01 avant sa remise en service.
- Activer l'authentification à deux facteurs pour les comptes ayant accès à la base des notes.
- Sensibiliser le personnel aux domaines imitant celui de l'établissement.

## 8. Points à vérifier
- Les alertes de l'autoencodeur comportent des fausses alertes : toutes les alertes de INC-034 ne correspondent pas forcément à l'attaque.
- L'absence d'alerte ne prouve pas l'absence d'activité : certains flux malveillants peuvent ne pas avoir été détectés.
