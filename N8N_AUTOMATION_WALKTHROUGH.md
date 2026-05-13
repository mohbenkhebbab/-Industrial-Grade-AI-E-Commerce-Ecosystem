# 🤖 Guide : Automatisation avec n8n (Pipeline ML)

Ce document détaille l'automatisation de bout en bout de l'exécution des modèles Machine Learning et de la persistance des données dans le cadre du projet E-Commerce.

## 🎯 Objectif du Workflow
L'objectif est de supprimer toute intervention manuelle pour l'exécution des prédictions. Le workflow n8n orchestre l'appel aux 5 modèles ML et assure que chaque résultat est stocké dans la bonne table SQL Server.

## 🏗️ Architecture Technique (Dynamic Loop)
Le workflow a été conçu pour être **modulaire** (structure en boucle) plutôt que linéaire, ce qui facilite l'ajout de nouveaux modèles à l'avenir.

### 1. Déclencheur (Webhook)
*   **Fonction :** Reçoit une requête POST pour démarrer le pipeline.
*   **Point d'entrée :** `http://localhost:5678/webhook/ml-trigger`.

### 2. Liste des Modèles (Nœud Code JSON)
*   **Rôle :** Définit les métadonnées de chaque modèle.
*   **Contenu :** Liste des objets contenant le nom du modèle, l'endpoint de l'API et la table SQL cible.
*   *Pourquoi ?* Cela centralise la configuration et évite de modifier chaque nœud individuellement.

### 3. Orchestration de la Boucle (SplitInBatches)
*   **Logique :** Extrait les modèles un par un de la liste définie précédemment.
*   **Flux :** Branche "Loop" -> Exécution API -> Insertion SQL -> Retour à la boucle. Branche "Done" -> Fin du workflow.

### 4. Inférence (HTTP Request)
*   **Cible :** L'API FastAPI tournant dans Docker (`http://ml-api:8000/predict/...`).
*   **Dynamisme :** L'URL est construite dynamiquement à partir de l'endpoint du modèle en cours.

### 5. Persistance (Insertion SSMS)
*   **Action :** Insertion des prédictions dans les tables SQL :
    *   `ML_SALES_FORECAST`
    *   `ML_CUSTOMER_SEGMENTS`
    *   `ML_REGRESSION_RESULTS`
    *   `ML_CLASSIFICATION_RESULTS`
    *   `ML_RECOMMENDATIONS`
*   **Mapping :** Les clés JSON (ex: `Cluster_ID`) sont alignées avec les colonnes SSMS pour éviter les valeurs NULL.

## 🛠️ Solutions aux Problèmes Rencontrés
*   **Réseau Docker :** Utilisation du nom de service `ml-api` au lieu de `localhost` pour permettre la communication entre containers.
*   **Types de Données :** Mise en place d'une vérification de longueur d'objet pour éviter les erreurs de type dans les filtres n8n.
*   **Indexation :** Correction des expressions n8n (`$('Node').first()`) pour garantir que les données de la boucle sont accessibles à chaque itération.
