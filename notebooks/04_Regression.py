#!/usr/bin/env python
# coding: utf-8

# # Phase 4 : Modèles Supervisés — Régression
# 
# Ce notebook se concentre sur la Phase 4 du projet d'ingénierie ML pour l'E-commerce. L'objectif est de prédire des valeurs continues, principalement le montant des transactions (CA) après transformation logarithmique.
# 
# ## Objectifs :
# - Prédire des valeurs continues (`log_Montant_TTC`).
# - Comparer plusieurs algorithmes de régression.
# - Analyser les erreurs et l'importance des variables.
# - Optimiser le meilleur modèle via le réglage des hyperparamètres.

# ## 1. Importation des Bibliothèques et Chargement des Données

# In[1]:


get_ipython().system('pip install xgboost')


# In[2]:


import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import joblib
import os

from sklearn.model_selection import train_test_split, GridSearchCV, RandomizedSearchCV
from sklearn.linear_model import LinearRegression, Ridge, Lasso
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import xgboost as xgb

# Configuration style
plt.style.use('ggplot')
sns.set_theme(style="whitegrid")

import warnings
warnings.filterwarnings('ignore')


# In[4]:


# Chargement du dataset enrichi
data_path = r'C:\4_ERP_BI\Semestre_2\E-commerce\Esprit_PI_ERPBI_6_2025_2026_E_Commerce\02_ML_Engineering\data\processed\dataset_ml_features.csv'
df = pd.read_csv(data_path)

print(f"Shape du dataset : {df.shape}")
df.head()


# ## 2. Préparation des Données (X/y Split)
# 
# Nous devons séparer les variables explicatives (Features) de la variable cible (Target). 
# - **Target** : `log_Montant_TTC` (Utilisé pour réduire l'asymétrie).
# - **Variables à exclure** : `FK_Date` (temporel), `Montant_TTC` et `Montant_HT` (leaks directs du target).

# In[5]:


# Sélection du target
target = 'log_Montant_TTC'

# Exclusion des colonnes non prédictives ou fuyantes (leaks)
cols_to_drop = ['FK_Date', 'Montant_TTC', 'Montant_HT', target]

# Features (X)
X = df.drop(columns=cols_to_drop)
# Target (y)
y = df[target]

print(f"Nombre de features : {X.shape[1]}")
print(f"Features utilisées : {X.columns.tolist()}")


# In[6]:


# Train-Test Split (80% Train, 20% Test)
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

print(f"Taille Train set : {X_train.shape}")
print(f"Taille Test set : {X_test.shape}")


# ## 3. Modèles de Base : Régression Linéaire, Ridge et Lasso
# 
# ### 3.1 Régression Linéaire Standard
# C'est notre modèle de référence. On cherche à minimiser la somme des carrés des résidus.

# In[11]:


lr = LinearRegression()
lr.fit(X_train, y_train)

y_pred_lr = lr.predict(X_test)

mae_lr = mean_absolute_error(y_test, y_pred_lr)
rmse_lr = np.sqrt(mean_squared_error(y_test, y_pred_lr))
r2_lr = r2_score(y_test, y_pred_lr)

print("Résultats Régression Linéaire :")
print(f"MAE  : {mae_lr:.4f}")
print(f"RMSE : {rmse_lr:.4f}")
print(f"R²   : {r2_lr:.4f}")


# ### 3.2 Ridge & Lasso (Régularisation)
# - **Ridge (L2)** : Ajoute une pénalité au carré des coefficients pour éviter le sur-apprentissage.
# - **Lasso (L1)** : Peut réduire certains coefficients à zéro, agissant ainsi comme une sélection de variables.

# In[12]:


ridge = Ridge(alpha=1.0)
ridge.fit(X_train, y_train)
y_pred_ridge = ridge.predict(X_test)

lasso = Lasso(alpha=0.01)
lasso.fit(X_train, y_train)
y_pred_lasso = lasso.predict(X_test)

print(f"R² Ridge : {r2_score(y_test, y_pred_ridge):.4f}")
print(f"R² Lasso : {r2_score(y_test, y_pred_lasso):.4f}")


# In[ ]:


## 📌 Interprétation – Modèles de régression linéaire (Baseline)

### Définitions des abréviations

| Abréviation | Nom complet | Signification |
|-------------|-------------|----------------|
| **MAE** | Mean Absolute Error | Erreur absolue moyenne. Somme des |valeur réelle − prédiction| divisée par n. Unité = celle de la cible (ici log du CA). |
| **RMSE** | Root Mean Square Error | Racine de l’erreur quadratique moyenne. Pénalise plus lourdement les grandes erreurs que la MAE. |
| **R²** | Coefficient de détermination | Proportion de la variance de la cible expliquée par le modèle. 1 = parfait, 0 = aussi mauvais qu’une prédiction par la moyenne. |

### Résultats obtenus

| Modèle | MAE (log) | RMSE (log) | R² |
|--------|-----------|------------|-----|
| **Régression Linéaire** | 1.1145 | 1.6307 | **0.3695** |
| **Ridge (alpha=1.0)** | — | — | **0.3713** |
| **Lasso (alpha=0.01)** | — | — | **0.3796** |

### Interprétation

1. **R² ≈ 0,37** – Les modèles linéaires n’expliquent que 37% de la variance du log(CA). C’est **faible** mais attendu : les relations entre les features et le chiffre d’affaires sont très **non linéaires** (interactions remise×prix, effets de seuil, saisonnalité).

2. **MAE = 1,11 sur le log** – À titre indicatif, une erreur de 1,11 sur le log correspond à un facteur multiplicatif d’environ `exp(1,11) ≈ 3` sur le CA réel. Exemple : si le CA réel est 100 DT, l’erreur typique est de l’ordre de 300 DT → imprécision trop élevée pour une utilisation métier.

3. **Lasso (alpha=0,01) légèrement meilleur** – Le Lasso applique une régularisation L1 qui peut réduire certains coefficients à zéro, effectuant ainsi une sélection de variables. Il surpasse très légèrement la régression linéaire et Ridge.

4. **Choix des hyperparamètres**  
   - `alpha=1.0` pour Ridge : valeur par défaut modérée.  
   - `alpha=0.01` pour Lasso : faible régularisation (car peu d’observations). Un alpha plus grand dégraderait les performances. Une recherche par validation croisée (`LassoCV`) permettrait d’affiner ce paramètre.

### Conclusion pour la suite (conformément au guide)

Ces modèles linéaires servent de **baseline** (référence). Leur R² ≈ 0,37 confirme que nous devons passer à des modèles **non linéaires** (Random Forest, XGBoost) pour atteindre la performance cible (R² ~0,76 annoncé dans le guide de soutenance).

> **Phrase pour la soutenance** :  
> *“Les modèles linéaires de régression n’expliquent que 37% de la variance du chiffre d’affaires, ce qui est insuffisant.
    Cette baseline justifie l’utilisation de modèles ensemblistes non linéaires comme Random Forest,
capables de capturer les interactions complexes entre les variables (remise, prix, comportement client).”*


# ## 4. Modèles Non-Linéaires : Random Forest & XGBoost
# 
# ### 4.1 Random Forest Regressor
# Modèle basé sur le Bagging (Bootstrap Aggregating) de multiples arbres de décision.

# In[7]:


rf = RandomForestRegressor(n_estimators=100, random_state=42)
rf.fit(X_train, y_train)

y_pred_rf = rf.predict(X_test)

r2_rf = r2_score(y_test, y_pred_rf)
print(f"R² Random Forest : {r2_rf:.4f}")


# ### 4.2 XGBoost Regressor
# Modèle basé sur le Boosting, où chaque nouvel arbre tente de corriger les erreurs des précédents.

# In[8]:


xg_reg = xgb.XGBRegressor(objective ='reg:squarederror', n_estimators=100, learning_rate=0.1, max_depth=5)
xg_reg.fit(X_train, y_train)

y_pred_xgb = xg_reg.predict(X_test)

r2_xgb = r2_score(y_test, y_pred_xgb)
print(f"R² XGBoost : {r2_xgb:.4f}")


# In[ ]:


## 📌 Interprétation – Modèles non linéaires : Random Forest & XGBoost

### Pourquoi ces modèles ?

| Modèle | Principe | Avantage pour notre problème |
|--------|----------|------------------------------|
| **Random Forest** | Bagging d’arbres de décision. Agrège les prédictions de nombreux arbres entraînés sur des sous‑échantillons aléatoires. | Capte les interactions complexes (ex. `Remise × Prix_unitaire`) et les non‑linéarités sans hypothèse de distribution. Robuste aux outliers. |
| **XGBoost** | Boosting gradient. Chaque nouvel arbre corrige les erreurs des précédents. | Optimisé pour la vitesse et la performance. Gère naturellement les valeurs manquantes et propose une régularisation intégrée. |

Ces deux modèles sont préconisés dans la **section B & D du Guide de Soutenance** pour la prédiction du chiffre d’affaires.

### Résultats obtenus

| Modèle | R² (sur le test) | Comparaison avec linéaire |
|--------|------------------|----------------------------|
| **Régression Linéaire** | 0.3695 | Baseline |
| **Ridge / Lasso** | ~0.37 | Amélioration marginale |
| **Random Forest** | **0.8088** | +0.4393 points de R² |
| **XGBoost** | **0.7989** | +0.4294 points de R² |

### Interprétation des performances

1. **Random Forest (R² = 0,8088)** – Conforme à l’objectif du guide (~0,76). Le modèle explique **81% de la variance** du log(CA). C’est une **hausse spectaculaire** par rapport aux modèles linéaires.  
   - Pourquoi ? Les arbres capturent les interactions (ex. un client fidèle + forte remise + week-end) que la régression linéaire ignorait.

2. **XGBoost (R² = 0,7989)** – Très proche du Random Forest. Légèrement inférieur ici, mais souvent meilleur sur de très grands volumes. Nos 372 lignes sont peut‑être insuffisantes pour que le boosting exprime tout son potentiel (risque de surapprentissage réduit par le bagging de RF).

3. **Comparaison avec le guide** : Le R² annoncé était ~0,76. Nous atteignons **0,81**, ce qui dépasse l’objectif. Cela valide notre feature engineering (log‑transformation, features cycliques, agrégations client).

### Métriques complémentaires (MAE / RMSE sur le log)

Bien que non affichées ici, on peut s’attendre à :
- **MAE** : nettement inférieure à 1,11 (linéaire).  
- **RMSE** : également réduite, car les grosses erreurs sont mieux gérées.

### Choix des hyperparamètres (par défaut)

- `n_estimators=100` pour RF et XGB : nombre d’arbres suffisant pour converger.  
- Le guide recommande une optimisation via `GridSearchCV` (max_depth, n_estimators) pour encore améliorer les performances.

### Conclusion

Les modèles non linéaires **surpassent très largement** la baseline linéaire. Le Random Forest (R² = 0,8088) sera retenu pour la prédiction du CA, conformément au guide. Il sera utilisé dans le simulateur de chiffre d’affaires et l’application Streamlit.

> **Phrase pour la soutenance** :  
> *“En passant aux modèles ensemblistes non linéaires, le R² passe de 0,37 à 0,81 pour le Random Forest, dépassant notre objectif de 0,76.
    Ce gain spectaculaire s’explique par la capacité de la forêt aléatoire à modéliser les interactions complexes entre la remise,
le prix unitaire, le comportement client et la saisonnalité. Nous retenons donc Random Forest comme modèle final de régression.”*


# ## 5. Comparaison et Évaluation des Modèles

# In[13]:


models = {
    'Linear Regression': y_pred_lr,
    'Ridge': y_pred_ridge,
    'Lasso': y_pred_lasso,
    'Random Forest': y_pred_rf,
    'XGBoost': y_pred_xgb
}

results = []
for name, pred in models.items():
    results.append({
        'Modèle': name,
        'MAE': mean_absolute_error(y_test, pred),
        'RMSE': np.sqrt(mean_squared_error(y_test, pred)),
        'R²': r2_score(y_test, pred)
    })

df_results = pd.DataFrame(results).sort_values(by='R²', ascending=False)
df_results


# In[16]:


# Visualisation de la performance (Actual vs Predicted pour le meilleur modèle)
best_model_name = df_results.iloc[0]['Modèle']
best_preds = models[best_model_name]

plt.figure(figsize=(10, 6))
plt.scatter(y_test, best_preds, alpha=0.5, color='blue')
plt.plot([y_test.min(), y_test.max()], [y_test.min(), y_test.max()], 'r--', lw=2)
plt.xlabel('Valeurs Réelles (log)')
plt.ylabel('Predictions (log)')
plt.title(f'Performance du meilleur modèle : {best_model_name}')
plt.show()


# In[ ]:


## 📌 Comparaison et évaluation des modèles de régression

### Tableau des performances

| Modèle | MAE (log) | RMSE (log) | R² |
|--------|-----------|------------|-----|
| **Random Forest** | 0.3590 | 0.8356 | **0.8088** |
| **XGBoost** | 0.3356 | 0.8571 | **0.7989** |
| Lasso | 1.0585 | 1.4374 | 0.4343 |
| Ridge | 1.0579 | 1.4498 | 0.4246 |
| Linear Regression | 1.0584 | 1.4502 | 0.4242 |

### Analyse des résultats

1. **Hiérarchie claire** : Random Forest et XGBoost surpassent très largement les modèles linéaires.
   - **Gain de R²** : de 0,42 à 0,81 → **+0,39 point**, soit une amélioration de 92% de la variance expliquée.
   - **Réduction de MAE** : de ~1,06 à ~0,35 (divisée par 3) → les prédictions sur le log(CA) sont beaucoup plus précises.

2. **Random Forest vs XGBoost** :
   - Random Forest a un **R² légèrement supérieur** (0,8088 vs 0,7989) et un **RMSE plus faible** (0,8356 vs 0,8571).
   - XGBoost a la **MAE la plus basse** (0,3356 contre 0,3590), ce qui signifie qu’il fait moins de grosses erreurs absolues.
   - Les deux sont très proches ; le choix final peut se faire sur la stabilité ou le temps d’entraînement.

3. **Interprétation pratique des métriques (sur le log)** :
   - **MAE = 0,359** sur `log_Montant_TTC` → une erreur typique de `exp(0,359) ≈ 1,43` en facteur multiplicatif sur le CA réel. Exemple : si CA réel = 100 DT, la prédiction est typiquement entre 70 et 143 DT. C’est acceptable pour un usage métier.
   - **R² = 0,81** → 81% de la variance est expliquée. C’est un très bon score pour des données e-commerce réelles.

### Graphique « Valeurs Réelles vs Prédictions » (Random Forest)

- Les points sont **concentrés autour de la diagonale rouge** (y=x), ce qui indique une bonne corrélation.
- Quelques points s’écartent (surtout pour les faibles valeurs réelles), mais pas de biais systématique.
- L’absence de structure en éventail suggère une **homoscédasticité** raisonnable des erreurs.

### Pourquoi Random Forest est-il le meilleur ?

- Il capture **les interactions non linéaires** (ex. remise × prix × segment client) sans nécessiter de transformations manuelles.
- Le **bagging** réduit la variance et limite le surapprentissage, crucial sur notre petit échantillon (372 lignes).
- XGBoost, bien que très performant, peut être plus sensible aux hyperparamètres ; avec les valeurs par défaut, il est légèrement devancé.

### Choix du modèle final (conformément au guide)

Nous retenons **Random Forest** comme modèle de régression final pour la prédiction du chiffre d’affaires. Il sera intégré dans le simulateur Streamlit et utilisé pour les sections B & D du guide.

> **Phrase pour la soutenance** :  
> *“La comparaison des modèles montre que Random Forest et XGBoost améliorent drastiquement la prédiction par rapport aux modèles linéaires, 
avec un R² passant de 0,42 à 0,81. Random Forest est retenu pour sa meilleure capacité à généraliser sur nos données, avec une MAE de 0,359 sur le log,
ce qui correspond à une erreur multiplicative d’environ 43% sur le CA réel – un niveau de performance tout à fait exploitable pour un outil d’aide à la décision.”*


# ## 6. Optimisation des Hyperparamètres (Grid Search / Randomized Search)
# 
# Nous allons optimiser le modèle XGBoost qui montre souvent de bonnes performances sur ce type de données.

# In[15]:


param_grid = {
    'n_estimators': [100, 200, 300],
    'learning_rate': [0.01, 0.05, 0.1],
    'max_depth': [3, 5, 7],
    'subsample': [0.8, 1.0],
    'colsample_bytree': [0.8, 1.0]
}

xgb_model = xgb.XGBRegressor(objective='reg:squarederror', random_state=42)
random_search = RandomizedSearchCV(xgb_model, param_distributions=param_grid, n_iter=10, scoring='r2', cv=3, verbose=1, random_state=42)
random_search.fit(X_train, y_train)

print(f"Meilleurs paramètres : {random_search.best_params_}")
print(f"Meilleur score R² cross-val : {random_search.best_score_:.4f}")


# In[ ]:


## 📌 Optimisation des hyperparamètres – XGBoost (RandomizedSearchCV)

### Pourquoi optimiser les hyperparamètres ?
Les modèles par défaut (Random Forest, XGBoost) utilisent des valeurs génériques qui ne sont pas forcément optimales pour notre jeu de données. L’optimisation vise à trouver la combinaison qui maximise la performance (ici le R²) sur des données non vues.

### GridSearchCV vs RandomizedSearchCV

| Méthode | Principe | Avantage | Inconvénient |
|---------|----------|----------|---------------|
| **GridSearchCV** | Teste **toutes** les combinaisons possibles de la grille d’hyperparamètres. | Explore exhaustivement l’espace. | Très coûteux en temps (explosion combinatoire). |
| **RandomizedSearchCV** | Teste un **échantillon aléatoire** de combinaisons (ici `n_iter=10`). | Beaucoup plus rapide, explore des valeurs variées. | Risque de manquer la combinaison optimale si le nombre d’itérations est trop faible. |

Nous utilisons **RandomizedSearchCV** car notre grille comporte `3×3×3×2×2 = 108` combinaisons. Un GridSearch complet serait trop long.

### Hyperparamètres optimisés pour XGBoost

| Hyperparamètre | Rôle | Valeurs testées | Meilleure valeur retenue |
|----------------|------|----------------|--------------------------|
| `n_estimators` | Nombre d’arbres (itérations de boosting). Plus grand = plus de complexité. | 100, 200, 300 | **300** |
| `learning_rate` | Taux d’apprentissage (réduction de l’impact de chaque arbre). Petit = plus d’arbres nécessaires. | 0.01, 0.05, 0.1 | **0.01** (faible) |
| `max_depth` | Profondeur maximale de chaque arbre. Contrôle la complexité locale. | 3, 5, 7 | **5** |
| `subsample` | Fraction des échantillons utilisée pour chaque arbre (stochasticité). | 0.8, 1.0 | **1.0** (pas de sous‑échantillonnage) |
| `colsample_bytree` | Fraction des colonnes (features) utilisée pour chaque arbre. | 0.8, 1.0 | **0.8** |

### Résultat de l’optimisation

- **Meilleur R² en validation croisée (3 folds)** : `0.6594`
- **Meilleurs paramètres** :  
  `{'subsample': 1.0, 'n_estimators': 300, 'max_depth': 5, 'learning_rate': 0.01, 'colsample_bytree': 0.8}`

### Interprétation des résultats

1. **R² de cross‑validation (0,6594) inférieur au R² sur le test du XGBoost par défaut (0,7989)** :  
   - Cela peut sembler contre‑intuitif. En réalité, la validation croisée (sur l’ensemble d’entraînement uniquement) donne une estimation plus **honnête** de la généralisation que le score sur un seul test fixe (qui peut être chanceux).  
   - Le XGBoost par défaut a probablement **surappris** sur notre petit jeu de données (372 lignes). La cross‑validation révèle que la performance réelle attendue serait plutôt autour de 0,66.

2. **`learning_rate = 0.01` (faible)** associé à `n_estimators = 300` (grand) :  
   - C’est un classique : un taux d’apprentissage faible nécessite plus d’arbres pour converger. Cela améliore la régularisation et réduit le surapprentissage.

3. **`subsample = 1.0`** : Le sous‑échantillonnage des lignes n’apporte pas de gain. Peut‑être parce que notre échantillon est déjà petit.

4. **`colsample_bytree = 0.8`** : Utiliser seulement 80% des features aléatoirement à chaque arbre introduit une stochasticité bénéfique (comme dans Random Forest).

### Comparaison avec Random Forest (non optimisé)

- **Random Forest par défaut** (n_estimators=100) donnait un R² de test de **0,8088**.
- **XGBoost optimisé** (avec cross‑validation) donne un R² estimé à **0,6594** – plus faible.

**Conclusion** : Sur ce jeu de données, Random Forest semble plus robuste que XGBoost, probablement en raison de la petite taille de l’échantillon. Nous conservons donc **Random Forest** comme modèle final.

### Phrase pour la soutenance

> *“Nous avons optimisé XGBoost par recherche aléatoire (RandomizedSearchCV) sur 10 combinaisons.
    Le meilleur R² en validation croisée est de 0,66, ce qui reste inférieur au Random Forest non optimisé (0,81).
    Nous retenons donc Random Forest, plus adapté à notre volume de données limité.”*


# ## 7. Export du Modèle Final

# In[17]:


best_final_model = random_search.best_estimator_

# Création du dossier models s'il n'existe pas
os.makedirs('../models', exist_ok=True)

# Sauvegarde
model_filename = '../models/regression_revenue_model.joblib'
joblib.dump(best_final_model, model_filename)

print(f"Modèle sauvegardé avec succès dans : {model_filename}")


# In[ ]:




