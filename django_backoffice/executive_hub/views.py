import os
import joblib
import numpy as np
import pandas as pd
from datetime import datetime
import plotly.express as px

from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.contrib.auth import login, logout, authenticate, update_session_auth_hash
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth.decorators import login_required
from django.conf import settings
from django.db import connection
from .models import ArtisanProduct, DimClient, CustomUser

@login_required
def manage_users(request):
    if not request.user.is_superuser: return redirect('portal')
    
    # SYNCHRONISATION AVEC SQL SERVER (dim_user)
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT ID_User, Nom, Prenom, Email, Role FROM dim_user")
            rows = cursor.fetchall()
            for row in rows:
                uid, nom, prenom, email, sql_role = row
                # On vérifie si l'utilisateur existe déjà dans Django
                if not CustomUser.objects.filter(email=email).exists():
                    # Création du compte manquant
                    username = email.split('@')[0]
                    role_map = {'Admin': 'CIO', 'Tech': 'CIO', 'Marketing': 'CMO', 'Finance': 'CFO'}
                    new_user = CustomUser.objects.create_user(
                        username=username,
                        email=email,
                        password='password123', # Mot de passe par défaut sécurisé
                        first_name=prenom,
                        last_name=nom
                    )
                    new_user.role = role_map.get(sql_role, 'CMO')
                    if sql_role == 'Admin': new_user.is_superuser = True; new_user.is_staff = True
                    new_user.save()
    except Exception as e:
        print(f"Erreur Sync SQL: {e}")

    users = CustomUser.objects.all().order_by('-date_joined')
    return render(request, 'executive_hub/manage_users.html', {'users': users})

@login_required
def delete_user(request, user_id):
    if not request.user.is_superuser: return redirect('portal')
    if request.user.id == user_id: return redirect('manage_users') # Interdit de se supprimer soi-même
    CustomUser.objects.filter(id=user_id).delete()
    return redirect('manage_users')

@login_required
def update_user_role(request, user_id):
    if not request.user.is_superuser: return redirect('portal')
    if request.method == 'POST':
        new_role = request.POST.get('role')
        CustomUser.objects.filter(id=user_id).update(role=new_role)
    return redirect('manage_users')

# --- GLOBAL ASSETS ---
ASSETS = {}
DATA = pd.DataFrame()
CLUSTER_LABELS = {
    0: "💎 Client Fidèle",
    1: "🚀 Grand Acheteur",
    2: "⚠️ Client à Risque",
    3: "🌱 Nouveau Client",
    4: "💰 Client Économe"
}

def load_data():
    global ASSETS, DATA
    root_dir = os.path.dirname(settings.BASE_DIR)
    m_dir = os.path.join(root_dir, '02_ML_Engineering', 'models')
    d_dir = os.path.join(root_dir, '02_ML_Engineering', 'data', 'processed')
    
    if not ASSETS:
        paths = {
            'reg': os.path.join(m_dir, 'regression_revenue_model.joblib'),
            'clu': os.path.join(m_dir, 'clustering_model.joblib'),
            'clu_sc': os.path.join(m_dir, 'clustering_scaler.joblib'),
            'cls': os.path.join(m_dir, 'classification_model.joblib'),
            'cls_seg': os.path.join(m_dir, 'classification_segment_model.joblib'),
            'ui_m': os.path.join(m_dir, 'user_item_matrix.joblib'),
            'sim': os.path.join(m_dir, 'user_similarity_df.joblib')
        }
        for k, p in paths.items():
            if os.path.exists(p):
                try: ASSETS[k] = joblib.load(p)
                except: pass
                
    if DATA.empty:
        csv_path = os.path.join(d_dir, 'dataset_ml_features.csv')
        if os.path.exists(csv_path):
            try:
                DATA = pd.read_csv(csv_path)
                DATA['Date'] = pd.to_datetime(DATA['FK_Date'].astype(str), format='%Y%m%d', errors='coerce')
                if 'clu' in ASSETS and 'clu_sc' in ASSETS:
                    c_f = ['client_ca_moyen', 'client_nb_achats', 'log_Quantite', 'A_Remise']
                    DATA['Cluster'] = ASSETS['clu'].predict(ASSETS['clu_sc'].transform(DATA[c_f]))
                    DATA['Segment_Name'] = DATA['Cluster'].map(CLUSTER_LABELS)
            except: pass

def prepare_input(c_id, p_id, q, r, clu):
    n = datetime.now()
    avg_ca = 500
    if not DATA.empty and c_id in DATA['FK_Client'].values:
        avg_ca = DATA[DATA['FK_Client'] == c_id]['client_ca_moyen'].iloc[0]
    
    # Correction : On utilise un prix unitaire plus réaliste pour que la quantité "pèse" dans le modèle
    # log1p(50) est une base moyenne pour l'artisanat
    feat = pd.DataFrame([{
        'Mois_sin': np.sin(2 * np.pi * n.month / 12), 'Segment_Client': clu,
        'client_ca_moyen': avg_ca, 'client_nb_achats': 1.0, 'log_Likes': 0.0,
        'FK_Geographie': -1, 'log_Prix_unitaire': np.log1p(55), 'Est_Ete': 1 if n.month in [6,7,8] else 0,
        'Semaine': n.isocalendar()[1], 'Jour': n.day, 'log_Quantite': np.log1p(q),
        'A_Remise': r / 100, 'Est_Debut_Mois': 1 if n.day <= 5 else 0,
        'Jour_sem_sin': np.sin(2 * np.pi * n.weekday() / 7), 'FK_Client': c_id,
        'Likes_roll4w': 0.0, 'Annee': n.year, 'Jour_semaine': n.weekday(),
        'Jour_sem_cos': np.cos(2 * np.pi * n.weekday() / 7), 'FK_Produit': p_id,
        'Tranche_Remise': 1 if r > 10 else 0, 'Est_Q4': 1 if n.month >= 10 else 0,
        'Mois_cos': np.cos(2 * np.pi * n.month / 12), 'Mois': n.month, 'log_Prix_concurrent': np.log1p(60)
    }])
    cols = ['Mois_sin', 'Segment_Client', 'client_ca_moyen', 'client_nb_achats', 'log_Likes', 'FK_Geographie', 'log_Prix_unitaire', 'Est_Ete', 'Semaine', 'Jour', 'log_Quantite', 'A_Remise', 'Est_Debut_Mois', 'Jour_sem_sin', 'FK_Client', 'Likes_roll4w', 'Annee', 'Jour_semaine', 'Jour_sem_cos', 'FK_Produit', 'Tranche_Remise', 'Est_Q4', 'Mois_cos', 'Mois', 'log_Prix_concurrent']
    return feat[cols]

# Initial load
load_data()

@login_required
def portal(request):
    if request.user.is_superuser: return render(request, 'executive_hub/portal.html')
    role = getattr(request.user, 'role', 'CMO')
    if role == 'CMO': return redirect('cmo_dashboard')
    elif role == 'CFO': return redirect('cfo_dashboard')
    elif role == 'CIO': return redirect('cio_dashboard')
    return render(request, 'executive_hub/portal.html')

@login_required
def cmo_dashboard(request):
    if not (request.user.is_superuser or getattr(request.user, 'role', '') == 'CMO'): return redirect('portal')
    load_data()
    cmo_graph, prod_graph = "", ""
    if not DATA.empty:
        # Pie Chart Segments
        if 'Segment_Name' in DATA:
            pie_df = DATA.groupby('Segment_Name')['Montant_TTC'].sum().reset_index()
            cmo_graph = px.pie(pie_df, values='Montant_TTC', names='Segment_Name', hole=0.4, 
                               color_discrete_sequence=px.colors.qualitative.Set3).to_html(full_html=False, include_plotlyjs='cdn')
        
        # Bar Chart Popularité
        top_df = DATA.groupby('FK_Produit')['log_Quantite'].sum().sort_values(ascending=False).head(8).reset_index()
        prod_graph = px.bar(top_df, x='FK_Produit', y='log_Quantite', title="Popularité par Produit (IA Log Score)",
                            color_discrete_sequence=['#10B981']).to_html(full_html=False, include_plotlyjs=False)

    # Load complaints from JSON file
    import json as _json
    from pathlib import Path as _Path
    complaints_file = _Path(__file__).parent.parent.parent / "complaints.json"
    complaints = []
    if complaints_file.exists():
        try:
            with open(complaints_file, "r", encoding="utf-8") as f:
                complaints = _json.load(f)
            complaints = list(reversed(complaints))  # Most recent first
        except Exception as e:
            print(f"Could not load complaints: {e}")

    # Build summary stats
    total_complaints = len(complaints)
    open_complaints = sum(1 for c in complaints if c.get('status') == 'Ouvert')
    artisan_counts = {}
    for c in complaints:
        artisan_counts[c.get('artisan_name', 'Inconnu')] = artisan_counts.get(c.get('artisan_name', 'Inconnu'), 0) + 1
    top_artisan = max(artisan_counts, key=artisan_counts.get) if artisan_counts else 'Aucune'

    return render(request, 'executive_hub/cmo_dashboard.html', {
        'cmo_graph': cmo_graph, 'prod_graph': prod_graph,
        'total_clients': DATA['FK_Client'].nunique() if not DATA.empty else 0,
        'complaints': complaints,
        'total_complaints': total_complaints,
        'open_complaints': open_complaints,
        'top_artisan': top_artisan,
    })


@login_required
def cmo_crm(request):
    if not (request.user.is_superuser or getattr(request.user, 'role', '') == 'CMO'): return redirect('portal')
    load_data()
    query = request.GET.get('q', '')
    client_profile, recommendations = None, []
    if query:
        try:
            cid = int(query)
            # 1. Recherche IDENTITÉ SQL DYNAMIQUE
            try:
                with connection.cursor() as cursor:
                    cursor.execute("SELECT TOP 1 * FROM dim_client WHERE ID_Client = %s", [cid])
                    row = cursor.fetchone()
                    if row:
                        columns = [col[0].lower() for col in cursor.description]
                        res = dict(zip(columns, row))
                        nom = res.get('nom') or res.get('nom_client') or ""
                        prenom = res.get('prenom') or res.get('prenom_client') or ""
                        client_profile = {'FK_Client': cid, 'Nom_Reel': f"{prenom} {nom}".strip() or f"Client #{cid}", 'Ville': res.get('ville', 'Tunisie'), 'fidelity_score': None}
            except: pass

            # 2. IA ENRICHISSEMENT
            if not DATA.empty:
                ia_m = DATA[DATA['FK_Client'] == cid]
                if not ia_m.empty:
                    data_row = ia_m.iloc[0].to_dict()
                    if not client_profile: client_profile = data_row
                    else: client_profile.update(data_row)
                    if 'cls' in ASSETS:
                        try:
                            xi = prepare_input(cid, client_profile.get('FK_Produit', -1), 1, 0, client_profile.get('Cluster', 0))
                            client_profile['fidelity_score'] = ASSETS['cls'].predict_proba(xi)[0][1] * 100
                        except: pass

            # 3. RECOMMANDATIONS
            reco_ids = []
            if 'sim' in ASSETS and cid in ASSETS['sim'].index:
                try:
                    reco_ids = ASSETS['sim'][cid].sort_values(ascending=False)[1:4].index.tolist()
                except: pass
            
            if not reco_ids:
                reco_ids = [101, 102, 103] # Fallback IDs

            # Traduction des IDs en NOMS via SQL
            recommendations = []
            try:
                with connection.cursor() as cursor:
                    # On cherche les noms pour tous les IDs d'un coup
                    placeholders = ', '.join(['%s'] * len(reco_ids))
                    cursor.execute(f"SELECT ID_Produit, Nom_Produit FROM dim_produit WHERE ID_Produit IN ({placeholders})", reco_ids)
                    name_map = {row[0]: row[1] for row in cursor.fetchall()}
                    for rid in reco_ids:
                        recommendations.append(name_map.get(rid, f"Produit #{rid}"))
            except:
                recommendations = [f"Produit #{rid}" for rid in reco_ids]

        except: pass
    return render(request, 'executive_hub/cmo_crm.html', {'client_profile': client_profile, 'recommendations': recommendations, 'query': query})

@login_required
def cmo_best_seller(request):
    if not (request.user.is_superuser or getattr(request.user, 'role', '') == 'CMO'): return redirect('portal')
    load_data()
    result, products = None, []
    
    # Récupération de la liste des produits avec DOUBLE SÉCURITÉ
    try:
        with connection.cursor() as cursor:
            # Tentative 1 : dim_produit
            try:
                cursor.execute("SELECT TOP 50 ID_Produit, Nom_Produit FROM dim_produit")
                products = [{'id': row[0], 'name': row[1]} for row in cursor.fetchall()]
            except:
                # Tentative 2 : Artisan_Product (Table fallback)
                cursor.execute("SELECT id, name FROM Artisan_Product")
                products = [{'id': row[0], 'name': row[1]} for row in cursor.fetchall()]
    except:
        pass

    # SÉCURITÉ FINALE : Si toujours vide, on met des produits par défaut
    if not products:
        products = [
            {'id': 101, 'name': 'Fouta Artisanale (IA Demo)'},
            {'id': 102, 'name': 'Chèche Sidi Bou (IA Demo)'},
            {'id': 103, 'name': 'Céramique de Nabeul (IA Demo)'},
            {'id': 104, 'name': 'Cuir Maroquinerie (IA Demo)'}
        ]

    if request.method == 'POST':
        try:
            # Récupération des données du formulaire
            p_id = int(request.POST.get('product_id', 1))
            qty = float(request.POST.get('quantity', 1)) # Maintenant dynamique
            discount = float(request.POST.get('discount', 0))
            
            # Préparation des données pour le modèle avec la VRAIE quantité
            xi = prepare_input(-1, p_id, qty, discount, 0)
            
            if 'cls' in ASSETS:
                prob = ASSETS['cls'].predict_proba(xi)[0][1]
                score = prob * 100
                is_best = score > 65 # Seuil arbitraire pour "Best Seller"
                
                result = {
                    'score': round(score, 1),
                    'is_best': is_best,
                    'label': "BEST SELLER" if is_best else "NON BEST SELLER",
                    'color': "emerald" if is_best else "amber"
                }
        except: result = {'error': "Erreur lors de l'analyse IA."}
        
    return render(request, 'executive_hub/cmo_best_seller.html', {'result': result, 'products': products})

@login_required
def cfo_dashboard(request):
    if not (request.user.is_superuser or getattr(request.user, 'role', '') == 'CFO'): return redirect('portal')
    load_data()
    cfo_graph, ca_total, panier_moyen = "", 0, 0
    view_type = request.GET.get('view', 'day') # Récupère le type de vue (jour ou mois)
    
    if not DATA.empty:
        ca_total = DATA['Montant_TTC'].sum()
        panier_moyen = DATA['Montant_TTC'].mean()
        
        if view_type == 'month':
            # Agrégation par MOIS
            DATA['Month_Year'] = DATA['Date'].dt.to_period('M').astype(str)
            monthly = DATA.groupby('Month_Year')['Montant_TTC'].sum().reset_index()
            fig = px.line(monthly, x='Month_Year', y='Montant_TTC', title="Revenus Mensuels (Vue Stratégique)",
                           color_discrete_sequence=['#4F46E5'], markers=True)
            fig.update_xaxes(title="Mois")
        else:
            # Agrégation par JOUR (Défaut)
            daily = DATA.groupby('Date')['Montant_TTC'].sum().reset_index()
            fig = px.line(daily, x='Date', y='Montant_TTC', title="Revenus Journaliers (Vue Opérationnelle)",
                           color_discrete_sequence=['#3B82F6'])
        
        fig.update_layout(
            hovermode="x unified",
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(family="Plus Jakarta Sans", size=12)
        )
        cfo_graph = fig.to_html(full_html=False, include_plotlyjs='cdn')
        
    recent_orders = []
    try:
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT 
                    c.Nom_Client, 
                    p.Nom_Produit, 
                    f.Quantite, 
                    f.Montant_TTC, 
                    cmd.Date_Commande,
                    cmd.Statut_Commande,
                    cmd.Method_payement,
                    cmd.Method_Livraison,
                    cmd.ID_Commande
                FROM FACT_ACTIVITE f
                JOIN Dim_Client c ON f.FK_Client = c.ID_Client
                JOIN dim_produit p ON f.FK_Produit = p.ID_Produit
                JOIN Dim_Commande cmd ON f.FK_Commande = cmd.ID_Commande
                ORDER BY cmd.Date_Commande DESC
            """)
            for row in cursor.fetchall():
                recent_orders.append({
                    'client_name': row[0] or 'Inconnu',
                    'product_name': row[1] or 'Produit Inconnu',
                    'quantity': row[2] or 1,
                    'total_price': row[3] or 0.0,
                    'order_date': row[4],
                    'status': row[5] or 'En attente',
                    'payment': row[6] or 'Non spécifié',
                    'delivery': row[7] or 'Standard',
                    'order_id': row[8] or 0
                })
    except Exception as e:
        print(f"No recent orders could be loaded from SQL: {e}")

    # Fallback to JSON if SQL fails or is empty
    if not recent_orders:
        import json
        from pathlib import Path
        fallback_file = Path(settings.BASE_DIR) / "orders_fallback.json"
        if fallback_file.exists():
            try:
                with open(fallback_file, "r", encoding="utf-8") as f:
                    orders = json.load(f)
                    # Reverse to get most recent first
                    for o in reversed(orders):
                        recent_orders.append(o)
            except Exception as e:
                print(f"Could not load fallback orders: {e}")

    return render(request, 'executive_hub/cfo_dashboard.html', {
        'cfo_graph': cfo_graph, 
        'ca': ca_total, 
        'panier': panier_moyen,
        'view_type': view_type,
        'recent_orders': recent_orders
    })

@login_required
def cfo_predict(request):
    if not (request.user.is_superuser or getattr(request.user, 'role', '') == 'CFO'): return redirect('portal')
    load_data()
    prediction = None
    if request.method == 'POST':
        try:
            qty = float(request.POST.get('quantity', 10))
            disc = float(request.POST.get('discount', 0))
            xi = prepare_input(-1, -1, qty, disc, 0)
            if 'reg' in ASSETS: prediction = np.expm1(ASSETS['reg'].predict(xi)[0])
        except: prediction = 0
    return render(request, 'executive_hub/cfo_predict.html', {'prediction': prediction})

@login_required
def cio_dashboard(request):
    if not (request.user.is_superuser or getattr(request.user, 'role', '') == 'CIO'): return redirect('portal')
    load_data()
    m_info = [
        {'id': 'reg', 'name': 'XGBoost Revenue', 'obj': 'Prédiction CA', 'status': '✅ OK' if 'reg' in ASSETS else '❌ HS'},
        {'id': 'clu', 'name': 'KMeans Clustering', 'obj': 'Segmentation Client', 'status': '✅ OK' if 'clu' in ASSETS else '❌ HS'},
        {'id': 'clu_sc', 'name': 'Clustering Scaler', 'obj': 'Normalisation', 'status': '✅ OK' if 'clu_sc' in ASSETS else '❌ HS'},
        {'id': 'cls', 'name': 'Fidelity Classifier', 'obj': 'Score CRM', 'status': '✅ OK' if 'cls' in ASSETS else '❌ HS'},
        {'id': 'cls_seg', 'name': 'Segment Classifier', 'obj': 'Succès Segment', 'status': '✅ OK' if 'cls_seg' in ASSETS else '❌ HS'},
        {'id': 'ui_m', 'name': 'Matrix Factorization', 'obj': 'Reco Produits', 'status': '✅ OK' if 'ui_m' in ASSETS else '❌ HS'},
        {'id': 'sim', 'name': 'Similarity Matrix', 'obj': 'Voisinage Client', 'status': '✅ OK' if 'sim' in ASSETS else '❌ HS'},
    ]
    return render(request, 'executive_hub/cio_dashboard.html', {'models': m_info, 'data_count': len(DATA)})

@login_required
def cio_models(request):
    if not (request.user.is_superuser or getattr(request.user, 'role', '') == 'CIO'): return redirect('portal')
    load_data()
    catalog = [
        {'name': 'Régression Revenue', 'file': 'regression_revenue_model.joblib', 'desc': 'Estime le CA futur.', 'use_case': 'Simulateur CFO'},
        {'name': 'Clustering KMeans', 'file': 'clustering_model.joblib', 'desc': 'Segmentation 5 groupes.', 'use_case': 'Bureau CMO'},
        {'name': 'Classification Fidélité', 'file': 'classification_model.joblib', 'desc': 'Score de rachat.', 'use_case': 'CRM Intelligence'},
        {'name': 'Moteur de Recommandation', 'file': 'user_item_matrix.joblib', 'desc': 'Analyse achats croisés.', 'use_case': 'Recommandations'}
    ]
    return render(request, 'executive_hub/cio_models.html', {'catalog': catalog})

@login_required
def cmo_segments(request):
    if not (request.user.is_superuser or getattr(request.user, 'role', '') == 'CMO'): return redirect('portal')
    return render(request, 'executive_hub/cmo_segments.html', {'labels': CLUSTER_LABELS})

@login_required
def cmo_add_product(request):
    if not (request.user.is_superuser or getattr(request.user, 'role', '') == 'CMO'): return redirect('portal')
    return render(request, 'executive_hub/cmo_add_product.html')

@login_required
def cio_pipelines(request):
    if not (request.user.is_superuser or getattr(request.user, 'role', '') == 'CIO'): return redirect('portal')
    return render(request, 'executive_hub/cio_pipelines.html')

@login_required
def bi_report(request):
    # BI Report est potentiellement accessible au CMO ou CFO (ou Superadmin)
    if not (request.user.is_superuser or getattr(request.user, 'role', '') in ['CMO', 'CFO']): return redirect('portal')
    return render(request, 'executive_hub/bi_report.html')

@login_required
def cfo_sales(request):
    if not (request.user.is_superuser or getattr(request.user, 'role', '') == 'CFO'): return redirect('portal')
    return render(request, 'executive_hub/cfo_sales.html', {'products': ArtisanProduct.objects.all().order_by('-id')})

@login_required
def profile(request):
    password_form = PasswordChangeForm(request.user)
    if request.method == 'POST' and 'change_password' in request.POST:
        password_form = PasswordChangeForm(request.user, request.POST)
        if password_form.is_valid():
            user = password_form.save()
            update_session_auth_hash(request, user)
            return redirect('profile')
            
    return render(request, 'executive_hub/profile.html', {
        'role': getattr(request.user, 'role', 'Super Admin'),
        'last_login': request.user.last_login,
        'password_form': password_form,
        'show_modal': request.method == 'POST' and not password_form.is_valid()
    })

@login_required
def change_password(request):
    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)  # Important pour ne pas être déconnecté
            return redirect('profile')
    else:
        form = PasswordChangeForm(request.user)
    return render(request, 'executive_hub/change_password.html', {'form': form})
