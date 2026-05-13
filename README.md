# 🛒 Sougui.tn : Advanced AI-Driven E-Commerce & MLOps Ecosystem

[![Stack](https://img.shields.io/badge/Architecture-Distributed%20Microservices-blue.svg)](#)
[![Python](https://img.shields.io/badge/Backend-Django%20%7C%20FastAPI-blue.svg)](#)
[![Frontend](https://img.shields.io/badge/Frontend-Angular%2017-red.svg)](#)
[![MLOps](https://img.shields.io/badge/MLOps-MLflow%20%7C%20Grafana-orange.svg)](#)
[![AI](https://img.shields.io/badge/AI-Gemini%20%7C%20Pollinations-purple.svg)](#)

## 🌟 Vision du Projet
**Sougui.tn** est une plateforme d'intelligence d'affaires révolutionnaire dédiée à l'artisanat tunisien. Ce projet intègre l'ensemble du cycle de vie de la donnée : de l'extraction automatisée (ETL) à la prise de décision stratégique via des dashboards IA avancés. 

Il combine une architecture **Full-Stack** robuste avec un pipeline **MLOps industrialisé**, permettant une mise à jour continue des modèles prédictifs et un enrichissement automatique des produits par Intelligence Artificielle Générative.

---

## 🏗️ Architecture Technique

```mermaid
graph TD
    subgraph "Frontend Layer (User Experience)"
        ANG[Angular 17 Client App]
        DJ_UI[Django Executive Dashboards]
    end

    subgraph "Logic Layer (Business & AI)"
        DJ_BACK[Django ERP Backend]
        F_API[FastAPI AI Engine]
        ST_DASH[Streamlit Analytics Dashboard]
    end

    subgraph "Automation & Intelligence"
        N8N[n8n Workflow Engine]
        GEMINI[Google Gemini GenAI]
        MLF[MLflow Experiment Tracking]
    end

    subgraph "Data & Infra"
        SQL[SQL Server Data Warehouse]
        PROM[Prometheus / Grafana Monitoring]
        AIRFLOW[Apache Airflow Orchestration]
    end

    ANG --> DJ_BACK
    DJ_UI --> DJ_BACK
    DJ_BACK --> SQL
    N8N --> GEMINI
    N8N --> F_API
    F_API --> MLF
    DJ_BACK --> F_API
    AIRFLOW --> SQL
```

---

## 🚀 Modules Principaux

### 1. 💼 Executive Hub (Django Backoffice)
Interface décisionnelle sécurisée avec accès basé sur les rôles (RBAC) :
- **CFO Dashboard :** Analyse de la rentabilité, suivi des flux de trésorerie et KPIs financiers.
- **CMO Dashboard :** Gestion CRM, analyse du sentiment client et orchestration des campagnes IA.
- **CIO Dashboard :** Monitoring de la performance système et orchestration logistique.

### 2. 🎨 AI Content Factory
- **Génération de Contenu :** Utilisation de **Google Gemini** pour créer des fiches produits optimisées SEO.
- **Visual Staging :** Background removal et mise en scène automatique des photos de produits via l'IA.

### 3. 🧠 MLOps Pipeline
- **Prédictions :** Modèles de régression pour les ventes et classification pour le churn.
- **Cycle de Vie :** Tracking des métriques avec **MLflow** et monitoring en production avec **Grafana**.

---

## 🛠️ Guide d'Installation & Lancement

### 📋 Prérequis
- **Python 3.10+**
- **Node.js 18+** & npm
- **Docker Desktop** (pour Airflow et Monitoring)
- **SQL Server** (Local ou Distant)

### ⚙️ Installation étape par étape

1.  **Clonage du projet :**
    ```bash
    git clone https://github.com/mohbenkhebbab/-Industrial-Grade-AI-E-Commerce-Ecosystem.git
    cd Esprit_PI_ERPBI_6_2025_2026_E_Commerce
    ```

2.  **Installation des dépendances Python :**
    ```bash
    pip install -r requirements.txt
    ```

3.  **Installation du Frontend :**
    ```bash
    cd angular-frontend
    npm install
    ```

### 🏃‍♂️ Lancement des Services
Vous pouvez lancer tous les services automatiquement via le script batch :
```bash
start_all.bat
```

Ou manuellement dans des terminaux séparés :

-   **Frontend Angular :** `cd angular-frontend && npm start` (Port 4200)
-   **Backoffice Django :** `cd django_backoffice && python manage.py runserver 8001` (Port 8001)
-   **Streamlit Dashboard :** `streamlit run app.py` (Port 8501)
-   **API MLOps :** `cd mlops_workshop && python api.py` (Port 8000)

---

## 📂 Structure du Repository

```text
.
├── 01_Data_Extraction_ETL/   # Jobs Talend et scripts SQL DDL
├── 02_ML_Engineering/        # Modèles Python, Notebooks EDA
├── 03_BI_Analytics/          # Templates Power BI et Rapports
├── angular-frontend/         # Application Client (Angular 17)
├── django_backoffice/        # ERP & Executive Hub (Django)
├── mlops_workshop/           # Micro-services FastAPI & Modèles
├── E_Commerce__airflow/      # Orchestration via Apache Airflow
└── README.md                 # Documentation Stratégique
```

---

## 👨‍💻 Auteur
**Mohamed BenKhebbab**  
*Ingénieur en Système d'Information (ERP/BI)*  
**Esprit 2025-2026**

---

## 📄 Licence
Ce projet est sous licence MIT. Voir le fichier [LICENSE](LICENSE) pour plus de détails.
