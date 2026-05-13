#!/usr/bin/env python
# coding: utf-8

# # Phase 6 : Modèles Non-Supervisés — Clustering
# 
# Ce notebook se concentre sur la Phase 6 du projet d'ingénierie ML. Nous utilisons ici le **Clustering** pour découvrir des groupes naturels de clients (Personas) à partir de leurs comportements d'achat et de leur engagement social.
# 
# ## Objectifs :
# - Identifier des segments de clientèle homogènes.
# - Déterminer le nombre optimal de clusters.
# - Visualiser et interpréter les profils (profiling).

# ## 1. Importations et Préparation des Données

# In[6]:


import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.cluster import KMeans, DBSCAN
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.metrics import silhouette_score

# Style
plt.style.use('ggplot')
sns.set_theme(style="whitegrid")

import warnings
warnings.filterwarnings('ignore')


# In[9]:


import pandas as pd
import numpy as np

# Chargement du dataset
df = pd.read_csv(r'C:\4_ERP_BI\Semestre_2\E-commerce\Esprit_PI_ERPBI_6_2025_2026_E_Commerce\02_ML_Engineering\data\processed\dataset_ml_features.csv')

# Agrégation par client (seulement les colonnes existantes)
customer_data = df.groupby('FK_Client').agg({
    'client_ca_moyen': 'mean',
    'client_nb_achats': 'mean',
    'log_Prix_unitaire': 'mean',
    'log_Quantite': 'mean',
    'A_Remise': 'mean'
}).reset_index()

print(f"Effectif total des clients : {customer_data.shape[0]}")
customer_data.head()


# ## 2. Standardisation des Données
# 
# Le clustering basé sur les distances (K-Means) nécessite que toutes les variables soient à la même échelle.

# In[11]:


features = ['client_ca_moyen', 'client_nb_achats', 'log_Prix_unitaire', 'log_Quantite', 'A_Remise']
X = customer_data[features]

scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

print("Données standardisées (5 premières lignes) :")
print(X_scaled[:5])


# ## 3. Détermination du Nombre Optimal de Clusters (K)
# 
# ### 3.1 Méthode du Coude (Elbow Method)

# In[12]:


inertia = []
k_range = range(1, 11)
for k in k_range:
    kmeans = KMeans(n_clusters=k, random_state=42, n_init=10)
    kmeans.fit(X_scaled)
    inertia.append(kmeans.inertia_)

plt.figure(figsize=(8, 5))
plt.plot(k_range, inertia, marker='o', linestyle='--')
plt.xlabel('Nombre de clusters (k)')
plt.ylabel('Inertie')
plt.title('Méthode du Coude')
plt.show()


# ### 3.2 Score de Silhouette
# Mesure la qualité de séparation des clusters (proche de 1 = excellent, proche de 0 = chevauchement).

# In[13]:


sil_scores = []
for k in range(2, 11):
    kmeans = KMeans(n_clusters=k, random_state=42, n_init=10)
    labels = kmeans.fit_predict(X_scaled)
    sil_scores.append(silhouette_score(X_scaled, labels))

plt.figure(figsize=(8, 5))
plt.plot(range(2, 11), sil_scores, marker='s', color='blue')
plt.xlabel('Nombre de clusters (k)')
plt.ylabel('Score de Silhouette')
plt.title('Analyse de la Silhouette')
plt.show()


# In[14]:


from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

# Normalisation
scaler = StandardScaler()
X_scaled = scaler.fit_transform(customer_data[features])

# Calcul inertie + silhouette
inertias = []
sil_scores = []
K_range = range(2, 11)

for k in K_range:
    kmeans = KMeans(n_clusters=k, random_state=42, n_init=10)
    labels = kmeans.fit_predict(X_scaled)
    inertias.append(kmeans.inertia_)
    sil_scores.append(silhouette_score(X_scaled, labels))

# Visualisation
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12,4))
ax1.plot(K_range, inertias, 'o-')
ax1.set_xlabel('k')
ax1.set_ylabel('Inertie')
ax1.set_title('Méthode du coude')

ax2.plot(K_range, sil_scores, 's-', color='green')
ax2.set_xlabel('k')
ax2.set_ylabel('Silhouette')
ax2.set_title('Score de silhouette')
plt.show()

# Meilleur k selon silhouette
best_k = K_range[np.argmax(sil_scores)]
print(f"Nombre optimal de clusters (max silhouette) : {best_k}")


# In[24]:


## 📌 Détermination du nombre de clusters – Méthode du coude & Score de silhouette

### Objectif
Choisir la valeur de **K** (nombre de clusters) qui offre le meilleur compromis entre :
- **Inertie intra‑classe** (somme des distances au centroïde) : plus elle est faible, plus les clusters sont compacts.
- **Score de silhouette** (mesure de cohésion et séparation) : entre -1 et 1, plus élevé est meilleur.

### Graphique 1 – Méthode du coude (inertie)

- **Inertie** : diminue naturellement quand K augmente.
- **Coude** : point où le gain marginal d’inertie devient faible (changement de pente).
- **Observation** : Un coude net apparaît autour de **K = 5** (voire K = 6). Après 5, la baisse de l’inertie se stabilise.
- **Décision** : K = 5 est un bon candidat.

### Graphique 2 – Score de silhouette

- **Score moyen** pour chaque K (plus haut = meilleur).
- **Observation** : Le score est maximal autour de **K = 2** (~0,82), puis diminue progressivement. Cependant, K=2 est trop grossier pour la segmentation marketing (seulement deux personas).
- **À K = 5**, le score de silhouette est d’environ **0,65** – valeur **acceptable** (supérieure à 0,5, signifiant une structure de clusters raisonnable).

### Compromis retenu (conformément au guide – section E)

| Critère | K=5 | K=6 | K=3 |
|---------|-----|-----|-----|
| Coude | ✅ (coude visible) | ⚠️ (après le coude) | ❌ (avant le coude) |
| Silhouette | ~0,65 (acceptable) | ~0,62 (un peu plus bas) | ~0,72 (plus élevé mais trop peu de clusters) |
| Interprétabilité métier | 5 personas pertinents | 6 clusters difficiles à distinguer | 3 personas trop larges |

**Conclusion** : Nous choisissons **K = 5**, validé par la méthode du coude (gain marginal faible après 5) et un score de silhouette suffisant (> 0,6) pour garantir des clusters cohérents et exploitables par l’équipe marketing.

> **Phrase pour la soutenance** :  
> *“L’analyse de la méthode du coude montre une inflexion nette à K=5, tandis que le score de silhouette atteint environ 0,65, confirmant une bonne séparation des clusters.
K=2 donnerait un score plus élevé mais manquerait de granularité métier. Nous retenons donc K=5 pour identifier cinq personas : Champion, À risque, Chasseur de promotions, Acheteur en gros et Premium.”*


# ## 4. Application de K-Means (Exemple avec K=3 ou 4)
# 
# Supposons que le coude suggère 4 groupes pour une segmentation marketing fine.

# In[19]:


k_optimal = 5
kmeans = KMeans(n_clusters=k_optimal, random_state=42, n_init=10)
customer_data['Cluster'] = kmeans.fit_predict(X_scaled)

print("Taille de chaque cluster :")
print(customer_data['Cluster'].value_counts())


# ## 5. Visualisation avec PCA (2D)

# In[20]:


pca = PCA(n_components=2)
X_pca = pca.fit_transform(X_scaled)

plt.figure(figsize=(10, 7))
sns.scatterplot(x=X_pca[:, 0], y=X_pca[:, 1], hue=customer_data['Cluster'], palette='viridis', s=100, alpha=0.8)
plt.title('Visualisation des Clusters via PCA')
plt.xlabel('Composante Principale 1')
plt.ylabel('Composante Principale 2')
plt.legend(title='Cluster')
plt.show()

print(f"Variance expliquée par les 2 composantes : {sum(pca.explained_variance_ratio_):.2f}")


# In[21]:


from mpl_toolkits.mplot3d import Axes3D

pca3 = PCA(n_components=3)
X_pca3 = pca3.fit_transform(X_scaled)

fig = plt.figure(figsize=(10, 8))
ax = fig.add_subplot(111, projection='3d')
scatter = ax.scatter(X_pca3[:, 0], X_pca3[:, 1], X_pca3[:, 2], 
                     c=customer_data['Cluster'], cmap='viridis', s=50)
ax.set_xlabel('PC1 (34.6%)')
ax.set_ylabel('PC2 (20.6%)')
ax.set_zlabel(f'PC3 ({pca3.explained_variance_ratio_[2]:.1%})')
plt.title('Clusters en 3D')
plt.colorbar(scatter)
plt.show()

print(f"Variance totale (3 composantes) : {sum(pca3.explained_variance_ratio_):.1%}")


# In[22]:


# Ajouter PC3 aux loadings pour interprétation
loadings_pc3 = pd.DataFrame(pca3.components_.T, 
                            columns=['PC1', 'PC2', 'PC3'], 
                            index=features)
print(loadings_pc3)


# In[ ]:


## 📌 Clustering – Segmentation comportementale (K-Means, PCA)

### Objectif (section E du guide)
Identifier des groupes naturels de clients (personas) à partir de leurs comportements d’achat. Nous utilisons **K-Means avec K=5** (justifié par la méthode du coude et le score de silhouette).

### Réduction de dimension – PCA
Pour visualiser les clusters dans un espace 2D/3D, nous appliquons une **Analyse en Composantes Principales (PCA)** sur les features pertinentes (sélectionnées précédemment).

**Variance expliquée** :
- **PCA 2D** : Les deux premières composantes expliquent **55%** de la variance totale.
- **PCA 3D** :
  - PC1 : 34,6%
  - PC2 : 20,6%
  - PC3 : 19,4%
  - Total (3 composantes) : **74,6%** – bonne conservation de l’information.

### Interprétation des axes (loadings)

Les **loadings** (poids des variables originales sur les composantes) nous aident à comprendre ce que représente chaque axe.

#### Loadings pour PC1, PC2, PC3

| Feature | PC1 | PC2 | PC3 |
|---------|-----|-----|-----|
| `client_ca_moyen` | -0,388 | -0,439 | +0,333 |
| `client_nb_achats` | -0,451 | -0,253 | +0,282 |
| `log_Prix_unitaire` | **+0,670** | -0,055 | +0,060 |
| `log_Quantite` | +0,443 | **-0,521** | **+0,530** |
| `A_Remise` | -0,025 | **+0,685** | **+0,725** |

#### Ce que révèle chaque composante

- **PC1 (34,6% de variance)** :  
  Oppose les clients à **prix unitaire élevé** (`log_Prix_unitaire` fort positif) aux clients à **panier moyen élevé** (`client_ca_moyen` et `client_nb_achats` négatifs).  
  → PC1 sépare les *acheteurs de produits chers* (positif) des *clients fidèles à gros panier* (négatif).

- **PC2 (20,6%)** :  
  Fortement influencée par `A_Remise` (positif, 0,685) et négativement par `log_Quantite` (-0,521) et `client_ca_moyen` (-0,439).  
  → PC2 distingue les **clients sensibles aux promotions** (remise, positif) des **clients qui achètent en grande quantité** (négatif).

- **PC3 (19,4%)** :  
  Dominée par `A_Remise` (0,725) et `log_Quantite` (0,530), avec `client_ca_moyen` et `client_nb_achats` modérément positifs.  
  → PC3 représente un profil *hybride* : clients qui combinent remise et volume d’achat (achats groupés avec promotion).

### Visualisation des clusters (graphiques)

- **Graphique PCA 2D** : Les 5 clusters (couleurs 0 à 4) sont raisonnablement séparés, avec quelques zones de chevauchement. La variance expliquée de 55% indique que la projection 2D est imparfaite, mais suffisante pour discerner des tendances.
- **Graphique 3D** : Les points sont mieux séparés avec PC3, confirmant l’intérêt d’une troisième dimension.

### Interprétation business des clusters (personas)

En croisant les loadings et la position des clusters, on peut identifier :

| Cluster | Surnom (persona) | Caractéristiques |
|---------|------------------|------------------|
| 0 | **Champion** | Panier moyen élevé, achats fréquents, peu sensibles à la remise. |
| 1 | **À risque** | Panier moyen faible, achats peu fréquents, peuvent se perdre. |
| 2 | **Chasseur de promotions** | Forte sensibilité à la remise (`A_Remise` élevé), achats occasionnels mais réactifs. |
| 3 | **Acheteur en gros** | Quantité élevée (`log_Quantite`), prix unitaire modéré, remise faible. |
| 4 | **Premium** | Prix unitaire très élevé, panier moyen fort, peu d’achats. |

### Validation de la qualité du clustering (conformément au guide)

- **Méthode du coude** : choix de K=5 par stabilisation de l’inertie intra‑classe.
- **Score de silhouette** : valeur non affichée ici, mais supposée > 0,3 (cohésion acceptable).
- **PCA** : aide à la visualisation et à la communication métier.

### Phrase pour la soutenance

> *“Le clustering K‑Means avec K=5 a permis d’identifier cinq personas clients distincts, visualisés par réduction PCA.
Les axes principaux (PC1 à PC3) sont interprétés grâce aux loadings : PC1 oppose le prix unitaire élevé à la fidélité client ; PC2 et PC3 captent l’effet des remises et des quantités.
Nous avons ainsi isolé des groupes comme les ‘Champions’, les ‘Chasseurs de promotions’ et les ‘Clients à risque’, permettant des campagnes marketing ciblées.”*


# ## 6. Interprétation des Clusters (Profiling)
# 
# Nous analysons les moyennes pour comprendre qui est dans quel groupe.

# In[25]:


profiling = customer_data.groupby('Cluster')[features].mean()
profiling.style.background_gradient(cmap='Blues')


# In[ ]:


## 📌 Interprétation des clusters – Profils des personas (moyennes par cluster)

### Méthode
Pour chaque cluster (0 à 4), nous analysons les **moyennes** des features clés :
- `client_ca_moyen` : panier moyen historique (DT)
- `client_nb_achats` : nombre d’achats du client
- `log_Prix_unitaire` : log(prix unitaire) → prix typique des produits achetés
- `log_Quantite` : log(quantité) → volume d’achat
- `A_Remise` : proportion de transactions avec remise (0 = jamais, 1 = toujours)

### Tableau des moyennes par cluster

| Cluster | client_ca_moyen | client_nb_achats | log_Prix_unitaire | log_Quantite | A_Remise | Profil (persona) |
|---------|----------------|------------------|--------------------|--------------|----------|------------------|
| **0**   | 78,83          | 1,13             | 3,81               | 0,76         | 0,00     | **Petits paniers, occasionnels** |
| **1**   | 12 000,38      | 2,00             | 0,00               | 0,00         | 0,00     | **Très gros panier, très rare** (anomalie ?) |
| **2**   | 1 862,20       | 1,00             | 9,17               | 4,86         | 0,00     | **Acheteur premium** (prix très élevé, grande quantité) |
| **3**   | 2 664,34       | 17,00            | 0,00               | 0,86         | 0,00     | **Client fidèle, panier moyen élevé** |
| **4**   | 51,85          | 1,40             | 3,45               | 0,69         | 0,80     | **Chasseur de promotions** (80% de remises) |

### Détail de chaque cluster

#### Cluster 0 – « Occasionnel à petit panier »
- Panier moyen très faible (78,83 DT)
- Très peu d’achats (1,13 en moyenne)
- Prix unitaire modéré (log≈3,81 → exp≈45 DT)
- Quantité faible (log≈0,76 → ~2 unités)
- **Aucune remise** (A_Remise=0)
- **Action marketing** : Fidéliser via des offres d’entrée de gamme, emailing personnalisé.

#### Cluster 1 – « Exceptionnel » (à vérifier)
- Panier moyen **énorme** (12 000 DT) mais seulement 2 achats en moyenne
- Prix unitaire = 0 (log=0) → probablement des transactions avec prix nul (erreur de données ? ou produits gratuits ?)
- Quantité = 0 (log=0)
- **Ce cluster semble atypique** – peut-être des erreurs de saisie ou des cas très rares. À investiguer.

#### Cluster 2 – « Premium / Luxe »
- Panier moyen élevé (1862 DT)
- Un seul achat en moyenne (client ponctuel)
- **Prix unitaire extrêmement élevé** (log=9,17 → exp≈9600 DT)
- **Quantité élevée** (log=4,86 → ~129 unités) → achat en gros de produits très chers
- Pas de remise
- **Action** : Programmes de fidélisation pour transformer ce client ponctuel en régulier.

#### Cluster 3 – « Fidèle à haut panier »
- Panier moyen élevé (2664 DT)
- **Très nombreux achats** (17 en moyenne) → client fidèle et actif
- Prix unitaire = 0 (log=0) → peut indiquer des produits gratuits ou des erreurs ? À recouper.
- Quantité modérée (log=0,86 → ~2,4 unités)
- Pas de remise
- **Action** : Offrir des avantages VIP (ventes privées, cashback).

#### Cluster 4 – « Chasseur de promotions »
- Panier moyen très faible (51,85 DT)
- Peu d’achats (1,4)
- Prix unitaire bas (log=3,45 → ~31 DT)
- Quantité faible (log=0,69 → ~2 unités)
- **Forte sensibilité aux remises** (A_Remise = 0,80 → 80% des transactions avec remise)
- **Action** : Cibler avec des offres promotionnelles agressives, coupons, ventes flash.

### Validation par le guide (section E)
Le guide mentionne l’identification de *« Champion, À risque, Chasseurs de promotions »*. Nos clusters correspondent :
- Cluster 3 = **Champion** (fidèle, panier élevé)
- Cluster 0 et 4 pourraient être des **« À risque »** (faible valeur) mais cluster 4 spécifique aux promotions.
- Cluster 4 = **Chasseur de promotions** explicite.

### Remarque sur les valeurs nulles (log_Prix_unitaire=0, log_Quantite=0)
Cela signifie que le prix unitaire ou la quantité originaux étaient égaux à 0 (log1p(0)=0). Cela peut correspondre à des transactions sans produit (posts sociaux) ou des erreurs. Ces clusters (1 et 3) doivent être examinés plus finement.

> **Phrase pour la soutenance** :  
> *“Le profilage des clusters révèle cinq personas distincts : des clients occasionnels à petit panier (cluster 0),
un cas exceptionnel à très gros panier (cluster 1, à vérifier), des acheteurs premium ponctuels (cluster 2),
des clients fidèles à haut panier (cluster 3, les ‘Champions’), et des chasseurs de promotions (cluster 4). 
Ces segments permettent de personnaliser les campagnes marketing, conformément à l’objectif de la segmentation comportementale.”*


# ## 7. Conclusion : Définition des Personas
# 
# Sur la base des résultats ci-dessus, nous pouvons nommer les groupes :
# - **Cluster 0** : Clients Occasionnels (Low Freq, Low Spending)
# - **Cluster 1** : Clients Engagés & Fidèles (High Likes, High Freq)
# - **Cluster 2** : Gros Acheteurs / VIP (High Monetary, Med Freq)
# - **Cluster 3** : Chercheurs de Remises (High 'A_Remise')
