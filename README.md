# DriveLocal

![Texte alternatif](docs/images/drivelocal_image.jpg)

## À quoi sert ce projet ?

DriveLocal est une application Web conçue pour simplifier la recherche et l'optimisation de réservations de véhicules. Grâce à l'utilisation de modèles d'embeddings sémantiques et de la recherche vectorielle, l'application permet à un utilisateur de formuler sa recherche en langage naturel (ex: "un véhicule familial spacieux pour aller à la montagne avec un petit budget").

Le système effectue un arbitrage intelligent entre les critères exprimés, le budget cible et la flotte disponible afin de recommander les meilleures options de location et les options complémentaires associées.

## Architecture du Projet

L'application repose sur une architecture microservices conteneurisée, déployée sur une VM Cloud Hetzner et exposée en HTTPS via Cloudflare Tunnel :

* **Frontend:** Interface utilisateur développée avec Streamlit, permettant la saisie des requêtes en langage naturel et la visualisation des recommandations.
* **Backend:** Service FastAPI + Uvicorn gérant la logique métier, la génération d'embeddings vectoriels et l'arbitrage.
* **Réseau Docker :** Réseau partagé permettant la communication interne entre l'api, l'ui et l'instance PostgreSQL partagée.
* **Base de données partagée (`PostgreSQL` + `pgvector`) :** Base hébergée sur la VM avec l'extension `pgvector` activée en amont et les tables/séquences.
* **Pipeline Sémantique :** Modèle `sentence-transformers/all-MiniLM-L6-v2` exécuté côté API pour convertir les requêtes et fiches véhicules en vecteurs de dimension 384.
* **Exposition Réseau (`cloudflared`) :** Route configurée via un fichier `config.yml` et enregistrement DNS Cloudflare pointant `https://drivelocal.johnnyplaton.com` vers `http://localhost:8502`.

## Structure du Dépôt

```text
DriveLocal/
├── .github/
│   └── workflows/
│       └── ci-cd.yml       # Pipeline CI (pytest, gitleaks, bandit, trivy) & CD (GHCR + SSH VM)
├── app/
│   ├── main.py             # Point d'entrée de l'API FastAPI
│   ├── database.py         # Gestion des connexions PostgreSQL / psycopg
│   ├── models.py           # Schémas Pydantic et modèles de données
│   └── seed.py             # Initialisation idempotente des données de démonstration
├── ui/
│   └── app.py              # Interface utilisateur Streamlit
├── docker/
│   ├── Dockerfile.api      # Image Docker pour l'API Backend
│   ├── Dockerfile.ui       # Image Docker pour le Frontend Streamlit
│   └── init-db.sql         # Schéma de base de données PostgreSQL + pgvector
├── docker-compose.yml      # Orchestration locale des services (API, UI, Database)
├── pyproject.toml          # Gestion des dépendances Python (uv)
└── README.md
```

## Spécifications Techniques

- **Langage :** Python 3.11+
- **Gestionnaire de paquets :** `uv`
- **Framework API :** FastAPI + Uvicorn
- **Framework UI :** Streamlit
- **Modèle ML :** `SentenceTransformers` (`all-MiniLM-L6-v2`)
- **Base de données :** PostgreSQL 15+ avec extension `pgvector`
- **Pilote BDD :** `psycopg` (v3)
- **Conteneurisation & Déploiement :** Docker, GitHub Actions, GHCR, Ansible (`roles/apps/drivelocal`), Cloudflare Tunnel

## Guide de Déploiement / Reproduire le Projet

### Prérequis

* Git
* Docker et Docker Compose (en local)
* `uv` (pour les tests et le développement local)
* Pour la production sur VM CLoud : rôle Ansible `roles/apps/drivelocal`, base PostgreSQL partagée avec `pgvector`, fichier `.env` et service `cloudflared` configuré

### 1. Lancement en Environnement Local (Docker Compose)

Cloner le dépôt et démarrer l'ensemble des services via Docker Compose :

```bash
git clone https://github.com/votre-compte/drivelocal-agent.git
cd drivelocal-agent
docker compose up --build -d
```

Accès aux services en local :
- Interface Streamlit : `http://localhost:8501`
- Documentation API (Swagger) : `http://localhost:8000/docs`

### 2. Déploiement Continu (CI/CD GitHub Actions -> GHCR -> Hetzner VM)

1. **Validation CI (`ci-checks`) :** À chaque `push` ou `pull_request` sur `main`, GitHub Actions démarre un service `pgvector/pgvector:pg16`, lance `gitleaks`, `uv sync`, `pytest` avec couverture, `bandit` et `trivy`.
2. **Build & Push (`cd-deploy`) :** Sur un `push` vers `main` ayant passé la CI, les images `ghcr.io/<repo>-api:latest` et `ghcr.io/<repo>-ui:latest` sont buildées et poussées vers GHCR.
3. **Déploiement VM :** Connexion SSH pour tirer les nouvelles images, redémarrer l'api et l'ui avec repli automatique en cas d'échec, puis exécuter `app/seed.py`.
4. **Accès Production :** L'interface est accessible via `https://drivelocal.johnnyplaton.com`.

## Licence

Ce projet est sous licence MIT. Veuillez consulter le fichier `LICENSE` pour plus de détails.