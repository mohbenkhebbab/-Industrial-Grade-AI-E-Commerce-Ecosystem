# 🚀 Guide : Industrialisation MLOps (Critères S12)

Ce document explique comment le projet `mlops_workshop` valide les critères de validation industrielle pour l'intégration du Machine Learning.

## 📊 Validation des 7 Critères S12

### 1. Experiment Tracking (MLflow)
*   **Implémentation :** Intégration de la bibliothèque `mlflow` dans le pipeline d'entraînement (`main.py`).
*   **Fonctionnement :** Chaque exécution enregistre automatiquement les hyperparamètres du modèle et les métriques de performance.
*   **Accès :** Visualisable via l'interface MLflow Server (`http://localhost:5000`).

### 2. Automated Training Pipeline
*   **Implémentation :** Service `trainer` orchestré par Docker.
*   **Fonctionnement :** Un pipeline de bout en bout est exécutable via une seule commande (`docker-compose --profile train up`). Il gère :
    1.  Chargement des données via `data_loader.py`.
    2.  Nettoyage et Feature Engineering via `preprocessing.py`.
    3.  Entraînement et Évaluation via `model_training.py`.

### 3. Model Management (Versioning)
*   **Implémentation :** Utilisation de `mlflow.sklearn.log_model`.
*   **Fonctionnement :** Les modèles sont enregistrés avec leur version et leur signature de données (input schemas). Cela garantit que l'on peut revenir à une version précédente du modèle en cas de régression.

### 4. Model Serving (API FastAPI)
*   **Implémentation :** Service `mlops_api` via `api.py`.
*   **Fonctionnement :** Une API moderne qui charge les modèles au démarrage. Elle expose des endpoints `/predict` pour l'inférence en temps réel et un endpoint `/health` pour surveiller l'état du service.
*   **Documentation :** Swagger UI disponible sur `http://localhost:8000/docs`.

### 5. Conteneurisation (Docker Compose)
*   **Implémentation :** Orchestration multi-containers via `mlops_workshop/docker-compose.yml`.
*   **Architecture :**
    *   **mlflow_server :** Serveur de tracking.
    *   **mlops_api :** Service de prédiction.
    *   **mlops_trainer :** Pipeline d'entraînement.
    *   **mlops_prometheus :** Collecte des métriques.
    *   **mlops_grafana :** Dashboard de monitoring.

### 6. Qualité du Code
*   **Structure :** Séparation claire des responsabilités :
    *   `src/` : Logique métier et algorithmique.
    *   `config.py` : Gestion centralisée des chemins et variables d'environnement.
    *   `api.py` : Logique de service Web.
*   **Monitoring :** Intégration de `prometheus_client` pour suivre le nombre de prédictions et la latence (Critère optionnel validé).

### 7. Intégration Web App (UI -> API)
*   **Implémentation :** Modification de l'application Streamlit `app.py`.
*   **Flux End-to-End :** L'utilisateur interagit avec l'interface → Streamlit envoie un appel HTTP à l'API FastAPI → L'API interroge le modèle chargé → Le résultat est renvoyé et affiché dans le dashboard.

## 🛠️ Commandes Clés
*   **Lancer l'infrastructure :** `docker-compose up -d`
*   **Lancer l'entraînement :** `docker-compose --profile train up trainer`
*   **Vérifier la santé :** `curl http://localhost:8000/health`
