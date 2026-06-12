# Plateforme distribuée de détection et qualification d'e-mails de phishing

Projet de fin de semestre - Applications réparties et cybersécurité.

## Objectif

Cette application Python permet :

- l'authentification des utilisateurs ;
- la soumission d'un e-mail suspect ;
- l'analyse du contenu par un service RPC Pyro5 ;
- l'attribution d'un score de risque : LOW, MEDIUM, HIGH ;
- la consultation de l'historique ;
- la génération de logs d'audit.

## Architecture

```text
Client console
   |
   | JSON HTTP
   v
API Gateway / SubmissionService :5000
   |-- HTTP JSON --> AuthService :5001
   |-- RPC Pyro5 --> AnalysisService :9090
   |-- HTTP JSON --> AuditService :5002
   |-- SQLite ----> database/phishing.db
```

## Installation

```bash
pip install -r requirements.txt
```

## Lancement

Ouvrir 4 terminaux.

### Terminal 1 : AuthService

```bash
cd auth_service
python auth_service.py
```

### Terminal 2 : AnalysisService

```bash
cd analysis_service
python analysis_service.py
```

### Terminal 3 : AuditService

```bash
cd audit_service
python audit_service.py
```

### Terminal 4 : Gateway

```bash
cd gateway
python gateway.py
```

### Terminal 5 : Client de démonstration

```bash
cd client
python client.py
```

## Comptes de test

| Login | Mot de passe | Rôle |
|---|---|---|
| admin | admin123 | admin |
| analyst | analyst123 | analyst |
| user | user123 | user |

## Fonctionnalités obligatoires couvertes

- Authentification login/mot de passe.
- Token de session simple.
- Refus des accès non authentifiés.
- Rôles admin, analyst, user.
- Soumission d'e-mail suspect.
- Validation stricte côté serveur.
- Scoring heuristique explicable.
- Historique SQLite.
- Recherche par expéditeur, risque et mot-clé.
- Logs d'audit structurés.
- Timeout sur appels HTTP et RPC.
- Gestion propre de l'indisponibilité d'un service.
- Erreurs génériques côté client.

## Exemples API

### Connexion

```bash
curl -X POST http://localhost:5001/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin123"}'
```

### Soumission

```bash
curl -X POST http://localhost:5000/submit \
  -H "Authorization: Bearer TOKEN_ICI" \
  -H "Content-Type: application/json" \
  -d '{"sender":"security@fake-bank.xyz","subject":"URGENT verify account","content":"Click http://fake-bank.xyz/login to verify your password","has_attachment":true}'
```

### Lister les signalements

```bash
curl http://localhost:5000/reports \
  -H "Authorization: Bearer TOKEN_ICI"
```

## Sécurité

- Les mots de passe ne sont pas stockés en clair.
- Les tokens complets ne sont pas journalisés.
- Les entrées sont limitées en taille.
- Les rôles sont contrôlés côté serveur.
- Les erreurs côté client restent génériques.
- Les logs d'audit sont structurés au format JSON.
- L'analyse RPC possède un timeout.

## Démonstration attendue

1. Lancer les services.
2. Se connecter avec `admin`.
3. Soumettre un e-mail suspect.
4. Montrer le score HIGH/MEDIUM/LOW.
5. Lister les signalements.
6. Se connecter avec `user` et montrer que `/reports` renvoie Forbidden.
7. Montrer le fichier `audit_service/audit.log`.
