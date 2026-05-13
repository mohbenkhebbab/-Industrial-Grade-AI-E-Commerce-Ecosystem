# 🌐 Explication de l'Écosystème MLOps (Guide de Soutenance)

Ce document explique le rôle et le fonctionnement de chaque composant de votre infrastructure MLOps. Utilisez-le comme base pour vos explications lors de la présentation orale.

---

## 1. 📂 Architecture Globale : Micro-Services & Docker
Votre projet n'est pas une application monolithique, mais un ensemble de **micro-services** orchestrés par **Docker Compose**.
*   **Avantage Industriel :** Chaque composant est isolé. Si le serveur de monitoring (Grafana) tombe en panne, l'API de prédiction continue de fonctionner. C'est la base de la haute disponibilité.

---

## 2. 🧠 FastAPI : Le Cœur de l'Inférence
L'API est l'interface entre vos modèles IA et le monde extérieur (Web App, n8n).
*   **Fonctionnement :** Elle charge les fichiers `.joblib` en mémoire au démarrage pour garantir des prédictions ultra-rapides.
*   **Standardisation :** Elle utilise le format JSON, ce qui la rend compatible avec n'importe quelle application (JavaScript, Python, Java, etc.).

---

## 3. 📝 MLflow : Le Registre et le Cycle de Vie
MLflow est l'outil central de gouvernance des modèles.
*   **Tracking :** Il enregistre chaque tentative d'entraînement avec ses métriques (R², RMSE, Accuracy). Cela permet de comparer deux modèles et de choisir le meilleur.
*   **Model Registry :** Il stocke non seulement le binaire du modèle, mais aussi sa "signature" (quels types de colonnes il attend en entrée).
*   **Validation S12 :** C'est cet outil qui prouve que votre démarche est scientifique et non artisanale.

---

## 4. 🕵️‍♂️ Prometheus : Le Système de Surveillance
Prometheus est un collecteur de métriques de type "Time Series".
*   **Pull Mechanism :** Au lieu d'attendre que l'API lui envoie des données, Prometheus "scrappe" (va chercher) les données de l'API toutes les 15 secondes.
*   **Métriques Techniques :** Il surveille la consommation CPU, la mémoire, le nombre total de requêtes et surtout les erreurs (ex: Erreur 403 ou 500).

---

## 5. 📊 Grafana : La Visualisation Décisionnelle
Grafana est la couche de présentation.
*   **Rôle :** Il se connecte à la base de données de Prometheus pour transformer les chiffres en courbes et en tableaux de bord.
*   **Utilisation :** Pour un manager technique, c'est l'écran de contrôle qui permet de voir si le système est stable sans avoir à lire des lignes de log complexes.

---

## 🛰️ Le Voyage d'une Prédiction (Flux de Données)
Expliquez ce schéma au professeur pour montrer votre maîtrise du flux :

1.  **Entrée :** L'utilisateur saisit des données dans **Streamlit**.
2.  **Requête :** Streamlit envoie une requête HTTP POST au container **FastAPI**.
3.  **Traitement :** FastAPI utilise le modèle verssionné par **MLflow** pour calculer le résultat.
4.  **Retour :** Le résultat revient à Streamlit pour affichage.
5.  **Audit :** Simultanément, l'API incrémente un compteur interne. **Prometheus** voit ce compteur et met à jour le graphique dans **Grafana**. 

---

## 💡 Questions Pièges Possibles :
*   **Q : Pourquoi Docker ?**
    *   *R : Pour garantir que mon application tourne exactement de la même manière sur mon PC, sur un serveur Linux ou dans le Cloud (Évite le "ça marche sur mon PC").*
*   **Q : Pourquoi MLflow et pas juste Git pour les modèles ?**
    *   *R : Git est fait pour le code (texte). Les modèles sont des fichiers binaires lourds. MLflow est optimisé pour stocker ces modèles avec leurs métriques de performance associées.*
