# 🎭 Scénario de Démonstration (Soutenance MLOps)

Ce document contient le script étape par étape pour réussir votre démonstration devant le jury.

---

## 🕒 Préparation (Avant l'arrivée du jury)
Ouvrez les onglets suivants dans votre navigateur :
1.  **Dashboard E-CORP :** `http://localhost:8501`
2.  **MLflow :** `http://localhost:5000`
3.  **Grafana :** `http://localhost:3000`
4.  **n8n :** `http://localhost:5678`
5.  **FastAPI Docs :** `http://localhost:8000/docs`

---

## 🎬 Étape 1 : La Vision Business (2 minutes)
**Action :** Montrez l'interface Streamlit.
*   **Discours :** *"Nous commençons par l'interface finale utilisée par les décideurs. Ce Dashboard permet de visualiser les performances commerciales et surtout d'utiliser l'IA pour prédire le futur via cet onglet de simulation."*
*   **Manipulation :** Faites une simulation de prix ou de quantité et montrez que le résultat s'affiche. Expliquez que ce calcul est fait par une API externe.

---

## 🎬 Étape 2 : L'Automatisation & Orchestration (2 minutes)
**Action :** Montrez n8n.
*   **Discours :** *"Pour que cette IA soit utile, elle doit être alimentée en continu. Nous avons mis en place ce workflow n8n qui récupère les données, appelle nos modèles ML et injecte les résultats directement dans SQL Server sans intervention humaine."*
*   **Manipulation :** Lancez une exécution manuelle du workflow (Execute Workflow) et montrez les nœuds qui passent au vert.

---

## 🎬 Étape 3 : La Rigueur MLOps (3 minutes)
**Action :** Montrez MLflow.
*   **Discours :** *"Côté ingénierie, nous utilisons MLflow pour le cycle de vie du modèle. Contrairement à une approche classique, chaque entraînement est tracé, versionné et comparé ici."*
*   **Manipulation :** Montrez les graphiques de métriques (R², RMSE) dans MLflow. Prouvez que le modèle est enregistré sous forme d'artefact.

---

## 🎬 Étape 4 : Monitoring & Sécurité (2 minutes)
**Action :** Montrez Grafana.
*   **Discours :** *"Enfin, pour garantir la stabilité en production, nous surveillons la santé technique de nos modèles via Prometheus et Grafana. Nous pouvons suivre en temps réel la latence et le nombre de requêtes."*
*   **Manipulation :** Pointez les graphiques de latence. Expliquez que si l'API ralentit, nous serions alertés ici.

---

## 🎬 Étape 5 : Conclusion (1 minute)
*   **Discours :** *"En conclusion, ce projet valide tous les critères de l'industrialisation : l'automatisation, le versioning, l'exposition via API et le monitoring en temps réel. Nous sommes passés d'un simple notebook à une infrastructure distribuée robuste."*

---

## 💡 Rappel technique pour les questions :
*   **Orchestration :** Docker Compose
*   **Serveur API :** FastAPI / Gunicorn
*   **Monitoring :** Prometheus
*   **Visualisation :** Grafana
*   **Tracking :** MLflow
