# Rapport synthétique - Plateforme distribuée de détection de phishing

## 1. Introduction

Ce projet consiste à développer une mini plateforme distribuée permettant de recevoir, analyser et qualifier des e-mails suspects. L'objectif n'est pas de créer un antivirus complet, mais de proposer une application pédagogique, claire, sécurisée et démontrable localement.

## 2. Objectifs

La plateforme permet l'authentification des utilisateurs, la soumission d'un e-mail suspect, l'analyse du message, l'attribution d'un score de risque et la consultation de l'historique des signalements.

## 3. Architecture

L'application est composée de plusieurs services indépendants :

- AuthService : gestion de la connexion, des tokens et des rôles ;
- API Gateway / SubmissionService : point d'entrée principal ;
- AnalysisService : service distant Pyro5 chargé du scoring ;
- AuditService : journalisation des événements sensibles ;
- Client : script de démonstration ;
- SQLite : stockage local des signalements.

Les services communiquent en JSON via HTTP, sauf AnalysisService qui utilise Pyro5 comme mécanisme RPC.

## 4. Analyse du phishing

Le moteur d'analyse utilise des règles heuristiques simples : détection de mots urgents, présence d'URLs, domaines suspects, URL raccourcie, écart entre le domaine de l'expéditeur et le domaine du lien, et présence de pièce jointe.

Le score est ensuite converti en niveau de risque : LOW, MEDIUM ou HIGH.

## 5. Sécurité

Plusieurs mesures de sécurité sont intégrées :

- mots de passe hachés ;
- tokens de session ;
- contrôle des rôles ;
- validation et limitation de taille des entrées ;
- messages d'erreur génériques ;
- logs d'audit sans token complet ;
- timeout sur les appels distants ;
- gestion de l'indisponibilité d'un service.

## 6. Résilience

L'API Gateway utilise des timeouts pour éviter le blocage en cas d'indisponibilité d'AuthService, AuditService ou AnalysisService. Si le service d'analyse est indisponible, une erreur générique est retournée au client.

## 7. Tableau des menaces et protections

| Menace | Protection |
|---|---|
| Vol de mot de passe | Hachage avec Werkzeug |
| Accès non autorisé | Token obligatoire et vérification des rôles |
| Injection ou entrée malformée | Validation stricte côté serveur |
| Fuite de token | Token complet non journalisé |
| Service distant indisponible | Timeout et erreur générique |
| Abus d'entrée volumineuse | Limitation de taille |
| Mauvaise désérialisation | JSON simple et contrôle des champs |

## 8. Conclusion

La solution proposée respecte les contraintes du projet : Python uniquement, architecture distribuée, JSON, RPC avec Pyro5, validation côté serveur, logs structurés et démonstration locale. Elle reste volontairement simple, mais complète et conforme aux attentes pédagogiques.
