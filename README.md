# 🎮 Play with Containers

> **Un projet pédagogique d'apprentissage des microservices conteneurisés**

Découvrez Docker, les architectures microservices et l'orchestration de conteneurs à travers un système pratique de gestion de stock et de facturation. Ce projet offre une approche hands-on pour maîtriser les concepts essentiels de la conteneurisation moderne.

---

## 📖 Table des matières

1. [🎯 Présentation du projet](#-présentation-du-projet)
2. [🏗️ Architecture système](#️-architecture-système)
3. [⚙️ Prérequis techniques](#️-prérequis-techniques)
4. [🚀 Installation et démarrage](#-installation-et-démarrage)
5. [💡 Guide d'utilisation](#-guide-dutilisation)
6. [🧪 Tests et validation](#-tests-et-validation)
7. [📂 Structure du projet](#-structure-du-projet)
8. [🔧 Technologies et outils](#-technologies-et-outils)
9. [📚 Concepts Docker couverts](#-concepts-docker-couverts)
10. [🛠️ Développement et contribution](#️-développement-et-contribution)

---

## 🎯 Présentation du projet

**Play with Containers** est un projet éducatif conçu pour vous accompagner dans l'apprentissage des technologies de conteneurisation. Il simule un écosystème réaliste composé de plusieurs microservices interconnectés.

### Objectifs pédagogiques

- **Maîtriser Docker** et les bonnes pratiques de conteneurisation
- **Comprendre les architectures microservices** et leur communication
- **Apprendre Docker Compose** pour l'orchestration multi-conteneurs
- **Découvrir les systèmes de queue** avec RabbitMQ
- **Manipuler PostgreSQL** dans un environnement conteneurisé
- **Développer des APIs REST** avec Flask

### Cas d'usage simulé

Le système implémente une gestion simplifiée de films avec :
- **Inventaire** : CRUD complet sur une collection de films
- **Facturation** : Traitement asynchrone des opérations commerciales
- **Communication inter-services** : Messages via RabbitMQ
- **Persistance** : Données stockées dans PostgreSQL

---

## 🏗️ Architecture système

### Vue d'ensemble


![Vue d'ensemple](./img/img.png)


### Description des composants

| Composant | Rôle | Port | Base de données |
|-----------|------|------|-----------------|
| **API Gateway** | Point d'entrée unique, routage des requêtes | `3000` | - |
| **Inventory App** | Gestion CRUD des films, business logic | `8080` | PostgreSQL (inventory-db) |
| **Billing App** | Traitement des factures, consommation queue | `8081` | PostgreSQL (billing-db) |
| **RabbitMQ** | Messagerie asynchrone inter-services | `5672` | - |

### Flux de données

1. **Requête utilisateur** → API Gateway
2. **Routage** → Service approprié (Inventory/Billing)
3. **Traitement** → Opération base de données
4. **Notification** → Message RabbitMQ (si nécessaire)
5. **Traitement asynchrone** → Billing App consomme la queue

---

## ⚙️ Prérequis techniques

### Obligatoires

- **Docker** (version 20.10+)
  ```bash
  docker --version
  ```
- **Docker Compose** (version 2.0+)
  ```bash
  docker compose version
  ```
- **Git** pour cloner le repository
  ```bash
  git --version
  ```

### Optionnels mais recommandés

- **Docker Desktop** (Windows/macOS/Linux) pour l'interface graphique
- **curl** ou **Postman** pour tester les APIs
- **Un éditeur de code** (VS Code, PyCharm, etc.) avec extensions Docker

### Configuration système minimale

- **RAM** : 4GB minimum, 8GB recommandé
- **Espace disque** : 2GB libres
- **OS** : Linux, macOS, Windows 10+ avec WSL2

---

## 🚀 Installation et démarrage

### 1. Cloner le projet

```bash
git clone https://github.com/01-edu/play-with-containers.git
cd play-with-containers
```

### 2. Configuration de l'environnement

```bash
# Copier le fichier de configuration
cp .env.sample .env

# Éditer les variables si nécessaire (optionnel)
nano .env
```


### 3. Démarrage de l'application

```bash
# Construction et démarrage de tous les services
docker compose up --build

# Ou en arrière-plan
docker compose up --build -d
```

### 4. Vérification du démarrage

```bash
# Vérifier que tous les conteneurs sont actifs
docker compose ps

# Consulter les logs en temps réel
docker compose logs -f
```

### 5. Arrêt de l'application

```bash
# Arrêt propre
docker compose down

# Arrêt avec suppression des volumes (⚠️ perte des données)
docker compose down -v
```
## 🐳 Docker Compose Configuration

Le projet repose sur une architecture microservices orchestrée avec Docker Compose.  
Clique ci-dessous pour afficher le contenu du fichier `docker-compose.yml` :

<details>
<summary>📄 Voir le fichier docker-compose.yml</summary>

```yaml
services:
  inventory-db:
    container_name: inventory-db
    build:
      context: srcs/postgres-db
    restart: always
    volumes:
      - inventory-database:/var/lib/postgresql/data
    environment:
      DB_USER: ${INVENTORY_DB_USER}
      DB_NAME: ${INVENTORY_DB_NAME}
      DB_PASSWORD: ${INVENTORY_DB_PASSWORD}
    ports:
      - "5432:5432"
    networks:
      - app-network
    healthcheck:
      test: [ "CMD", "pg_isready" ]
      interval: 3s
      timeout: 1s
      retries: 5

  inventory-app:
    container_name: inventory-app
    restart: always
    build:
      context: srcs/inventory-app
    environment:
      INVENTORY_DB_USER: ${INVENTORY_DB_USER}
      INVENTORY_DB_PASSWORD: ${INVENTORY_DB_PASSWORD}
      INVENTORY_DB_NAME: ${INVENTORY_DB_NAME}
      INVENTORY_APP_PORT: ${INVENTORY_APP_PORT}
    ports:
      - "${INVENTORY_APP_PORT}:8080"
    networks:
      - app-network
    depends_on:
      inventory-db:
        condition: service_healthy

  billing-db:
    container_name: billing-db
    build:
      context: srcs/postgres-db
    restart: always
    volumes:
      - billing-database:/var/lib/postgresql/data
    environment:
      DB_USER: ${BILLING_DB_USER}
      DB_PASSWORD: ${BILLING_DB_PASSWORD}
      DB_NAME: ${BILLING_DB_NAME}
    ports:
      - "5433:5432"
    networks:
      - app-network
    healthcheck:
      test: [ "CMD", "pg_isready" ]
      interval: 3s
      timeout: 1s
      retries: 5

  rabbit-queue:
    container_name: rabbitmq
    build:
      context: srcs/rabbitmq
    hostname: rabbit-queue
    command: rabbitmq-server
    restart: always
    environment:
      RABBITMQ_USER: ${RABBITMQ_USER}
      RABBITMQ_PASSWORD: ${RABBITMQ_PASSWORD}
    ports:
      - "5672:5672"
      - "15672:15672"
    networks:
      - app-network
    healthcheck:
      test: [ "CMD", "rabbitmq-diagnostics", "-q", "ping" ]
      interval: 5s
      timeout: 5s
      retries: 3

  billing-app:
    container_name: billing-app
    build:
      context: srcs/billing-app
    restart: always
    environment:
      BILLING_DB_USER: ${BILLING_DB_USER}
      BILLING_DB_PASSWORD: ${BILLING_DB_PASSWORD}
      BILLING_DB_NAME: ${BILLING_DB_NAME}
      BILLING_APP_PORT: ${BILLING_APP_PORT}
      RABBITMQ_HOST: rabbit-queue
      RABBITMQ_PORT: ${RABBITMQ_PORT}
      RABBITMQ_USER: ${RABBITMQ_USER}
      RABBITMQ_PASSWORD: ${RABBITMQ_PASSWORD}
      RABBITMQ_QUEUE: ${RABBITMQ_QUEUE}
    ports:
      - "${BILLING_APP_PORT}:8080"
    networks:
      - app-network
    depends_on:
      billing-db:
        condition: service_healthy
      rabbit-queue:
        condition: service_healthy

  api-gateway:
    container_name: api-gateway
    build:
      context: srcs/api-gateway-app
    restart: always
    environment:
      APIGATEWAY_PORT: ${APIGATEWAY_PORT}
      RABBITMQ_HOST: rabbit-queue
      INVENTORY_APP_HOST: inventory-app
      BILLING_APP_HOST: billing-app
      INVENTORY_APP_PORT: ${INVENTORY_APP_PORT}
      RABBITMQ_USER: ${RABBITMQ_USER}
      RABBITMQ_PASSWORD: ${RABBITMQ_PASSWORD}
      RABBITMQ_PORT: ${RABBITMQ_PORT}
      RABBITMQ_QUEUE: ${RABBITMQ_QUEUE}
    ports:
      - "${APIGATEWAY_PORT}:3000"
    networks:
      - app-network
    volumes:
      - api-gateway-app:/var/log/api-gateway
    depends_on:
      rabbit-queue:
        condition: service_healthy
      inventory-app:
        condition: service_started
      billing-app:
        condition: service_started

networks:
  app-network:
    driver: bridge

volumes:
  inventory-database:
  billing-database:
  api-gateway-app:

</details>
---

## 💡 Guide d'utilisation

### Accès aux services

| Service | URL | Description |
|---------|-----|-------------|
| **API Gateway** | `http://localhost:3000` | Point d'entrée principal |
| **Inventory API** | `http://localhost:8080` | API de gestion des films |
| **Billing API** | `http://localhost:8081` | API de facturation |
| **RabbitMQ Management** | `http://localhost:15672` | Interface RabbitMQ (guest/guest) |

### Opérations sur les films

#### Ajouter un film

```bash
curl -X POST http://localhost:8080/api/movies \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Inception",
    "description": "Un thriller mental captivant de Christopher Nolan",
    "director": "Christopher Nolan",
    "year": 2010
  }'
```

#### Lister tous les films

```bash
curl http://localhost:8080/api/movies
```

#### Récupérer un film spécifique

```bash
curl http://localhost:8080/api/movies/1
```

#### Mettre à jour un film

```bash
curl -X PUT http://localhost:8080/api/movies/1 \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Inception - Director Cut",
    "description": "Version étendue du chef-d\'œuvre de Nolan"
  }'
```

#### Supprimer un film

```bash
curl -X DELETE http://localhost:8080/api/movies/1
```

### Surveillance et debugging

#### Consulter les logs d'un service

```bash
# Logs de l'API Gateway
docker compose logs api-gateway

# Logs de l'Inventory App
docker compose logs inventory-app

# Logs en temps réel
docker compose logs -f billing-app
```

#### Accéder à un conteneur

```bash
# Shell interactif dans un conteneur
docker compose exec inventory-app bash

# Commande ponctuelle
docker compose exec inventory-db psql -U inventory_user -d inventory_db
```

---

## 🧪 Tests et validation

### Tests fonctionnels de base

#### 1. Test du cycle CRUD complet

```bash
# Créer un film
MOVIE_ID=$(curl -s -X POST http://localhost:8080/api/movies \
  -H "Content-Type: application/json" \
  -d '{"title":"Test Movie","description":"Film de test"}' \
  | jq -r '.id')

# Vérifier la création
curl http://localhost:8080/api/movies/$MOVIE_ID

# Modifier le film
curl -X PUT http://localhost:8080/api/movies/$MOVIE_ID \
  -H "Content-Type: application/json" \
  -d '{"title":"Test Movie Updated"}'

# Supprimer le film
curl -X DELETE http://localhost:8080/api/movies/$MOVIE_ID
```

#### 2. Test de la communication inter-services

```bash
# Vérifier que RabbitMQ reçoit les messages
docker compose logs billing-app | grep "Message received"

# Vérifier l'état de la queue
curl -u guest:guest http://localhost:15672/api/queues
```

#### 3. Test de persistance des données

```bash
# Redémarrer les services
docker compose restart

# Vérifier que les données persistent
curl http://localhost:8080/api/movies
```

### Tests de charge (optionnel)

```bash
# Installation d'Apache Bench
sudo apt-get install apache2-utils

# Test de charge sur l'API
ab -n 1000 -c 10 http://localhost:8080/api/movies
```

---

## 📂 Structure du projet

```
play-with-containers/
│
├── 🏗️ Infrastructure
│   ├── docker-compose.yml          # Orchestration des services
│   ├── .env.sample                 # Template de configuration
│   └── .env                        # Configuration locale
│
├── 🚪 API Gateway
│   ├── api-gateway/
│   │   ├── Dockerfile
│   │   ├── app.py                  # Routage et proxy
│   │   └── requirements.txt
│
├── 📦 Services métier
│   ├── inventory-app/
│   │   ├── Dockerfile
│   │   ├── app.py                  # API REST Flask
│   │   ├── models.py               # Modèles SQLAlchemy
│   │   ├── requirements.txt
│   │   └── init_db.py              # Scripts d'initialisation
│   │
│   └── billing-app/
│       ├── Dockerfile
│       ├── app.py                  # Consommateur RabbitMQ
│       ├── models.py
│       ├── requirements.txt
│       └── message_handler.py      # Logique de traitement
│
├── 🗄️ Bases de données
│   ├── inventory-db/
│   │   └── init.sql                # Schema initial
│   │
│   └── billing-db/
│       └── init.sql
│
├── 📨 Messaging
│   └── billing-queue/
│       └── rabbitmq.conf           # Configuration RabbitMQ
│
└── 📋 Documentation
    ├── README.md                   # Ce fichier
    ├── CONTRIBUTING.md
    └── docs/
        ├── api-documentation.md
        └── deployment-guide.md
```

---

## 🔧 Technologies et outils

### Backend et APIs

- **Flask** `2.3+` - Framework web Python léger et flexible
- **SQLAlchemy** `2.0+` - ORM Python pour la gestion des bases de données
- **Waitress** `2.1+` - Serveur WSGI de production pour Python
- **Pika** `1.3+` - Client Python pour RabbitMQ

### Bases de données et messaging

- **PostgreSQL** `15+` - Base de données relationnelle robuste
- **RabbitMQ** `3.12+` - Broker de messages avec management UI

### Conteneurisation et orchestration

- **Docker** `24.0+` - Platform de conteneurisation
- **Docker Compose** `2.20+` - Orchestration multi-conteneurs

### Outils de développement

- **Python** `3.11+` - Langage de programmation principal
- **pip** - Gestionnaire de paquets Python
- **curl** - Client HTTP en ligne de commande

---

## 📚 Concepts Docker couverts

### Fondamentaux Docker

- ✅ **Dockerfile multi-stage** - Optimisation des images
- ✅ **Images personnalisées** - Construction d'images adaptées
- ✅ **Gestion des layers** - Optimisation du cache Docker
- ✅ **Variables d'environnement** - Configuration flexible

### Docker Compose et orchestration

- ✅ **Services multiples** - Définition d'une stack complète
- ✅ **Réseaux personnalisés** - Isolation et communication
- ✅ **Volumes persistants** - Stockage des données
- ✅ **Dépendances entre services** - `depends_on` et health checks

### Patterns avancés

- ✅ **Communication inter-conteneurs** - Résolution DNS automatique
- ✅ **Proxy et load balancing** - API Gateway pattern
- ✅ **Message queues** - Architecture event-driven
- ✅ **Base de données conteneurisées** - PostgreSQL en production

### DevOps et bonnes pratiques

- ✅ **Configuration externe** - Fichiers `.env`
- ✅ **Logs centralisés** - `docker compose logs`
- ✅ **Monitoring de base** - Health checks et status
- ✅ **Déploiement reproductible** - Infrastructure as Code

---

## 🛠️ Développement et contribution

### Setup de développement

```bash
# Clone en mode développement
git clone https://github.com/01-edu/play-with-containers.git
cd play-with-containers

# Créer une branche de fonctionnalité
git checkout -b feature/ma-nouvelle-fonctionnalite

# Développement avec rechargement automatique
docker compose -f docker-compose.dev.yml up --build
```

### Debugging avancé

```bash
# Mode debug avec volumes montés
docker compose -f docker-compose.debug.yml up

# Accès direct aux bases de données
docker compose exec inventory-db psql -U inventory_user -d inventory_db
docker compose exec billing-db psql -U billing_user -d billing_db

# Monitoring des performances
docker stats
```

### Extensions possibles

- 🔍 **Elasticsearch + Kibana** pour la recherche et analytics
- 🔒 **Authentification JWT** avec Redis pour les sessions
- 📊 **Monitoring** avec Prometheus + Grafana
- 🔄 **CI/CD** avec GitHub Actions
- ☁️ **Déploiement cloud** avec Kubernetes

### Contribution

1. **Fork** le projet
2. **Créer** une branche feature (`git checkout -b feature/AmazingFeature`)
3. **Commit** vos changements (`git commit -m 'Add some AmazingFeature'`)
4. **Push** vers la branche (`git push origin feature/AmazingFeature`)
5. **Ouvrir** une Pull Request

---

