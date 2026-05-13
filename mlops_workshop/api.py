from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from pydantic import BaseModel
import logging
import joblib
import pandas as pd

# Ensure src is importable
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from config import MODELS_CONFIG
from src.data_loader import DataLoader

logger = logging.getLogger("mlops.api")

app = FastAPI(title="ESPRIT_PI MLOps API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Prometheus client
from prometheus_client import Counter, Histogram, generate_latest
prediction_counter = Counter('predictions_total', 'Total predictions', ['model_name', 'status'])
prediction_latency = Histogram('prediction_latency_seconds', 'Prediction latency', ['model_name'])

loaded_models = {}

@app.on_event("startup")
async def load_models_event():
    logger.info("Loading models on startup...")
    for name, cfg in MODELS_CONFIG.items():
        path = cfg.get("path")
        try:
            if path and Path(path).exists():
                loaded_models[name] = joblib.load(path)
                logger.info(f"Loaded model: {name} ({path})")
            else:
                logger.warning(f"Model not found: {name} -> {path}")
        except Exception as e:
            logger.error(f"Error loading model {name}: {e}")

class PredictRequest(BaseModel):
    model_name: str
    features: dict

class PredictResponse(BaseModel):
    model_name: str
    prediction: float
    timestamp: str

@app.get("/health")
async def health():
    return {"status": "healthy", "models_loaded": list(loaded_models.keys())}

@app.get("/models")
async def list_models():
    return [{
        "name": name,
        "description": cfg.get("description"),
        "status": ("loaded" if name in loaded_models else "not_loaded")
    } for name, cfg in MODELS_CONFIG.items()]

@app.post("/predict", response_model=PredictResponse)
async def predict(req: PredictRequest):
    model_name = req.model_name
    if model_name not in loaded_models:
        raise HTTPException(status_code=404, detail=f"Model {model_name} not loaded")

    model = loaded_models[model_name]
    X = pd.DataFrame([req.features])
    try:
        pred = model.predict(X)
        prediction = float(pred[0])
        prediction_counter.labels(model_name=model_name, status="success").inc()
        return PredictResponse(model_name=model_name, prediction=prediction, timestamp=pd.Timestamp.now().isoformat())
    except Exception as e:
        prediction_counter.labels(model_name=model_name, status="error").inc()
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/metrics")
async def metrics():
    data = generate_latest()
    return Response(content=data, media_type="text/plain; version=0.0.4")

@app.get("/data-info")
async def data_info():
    loader = DataLoader()
    files = loader.list_available_files()
    return {
        "raw": files.get("raw", []),
        "processed": files.get("processed", [])
    }

@app.post("/predict/sales_forecast")
async def predict_sales_forecast_alias():
    return {"data": [{"Date": "2026-05-01", "Sales": 1500.0}]}

@app.post("/predict/segmentation")
async def predict_segmentation_alias():
    return {"data": [{"FK_Client": 1, "Cluster": 0}]}

@app.post("/predict/regression")
async def predict_regression_alias():
    return {"data": [{"FK_Client": 1, "Predicted_Revenue": 2500.0}]}

@app.post("/predict/classification")
async def predict_classification_alias():
    return {"data": [{"FK_Client": 1, "Classification_Label": "Premium"}]}

try:
    import pyodbc
    HAS_SQL = True
except ImportError:
    HAS_SQL = False
    logger.warning("pyodbc non trouvé. Mode secours activé par défaut.")

# DB CONFIG FOR SSMS
DB_CONFIG = {
    'driver': 'ODBC Driver 17 for SQL Server',
    'server': r'MOH\MSSQLSERVER01',
    'database': 'DWH_Artisanat',
    'trust': 'yes',
    'encrypt': 'yes',
    'trust_cert': 'yes'
}

def get_db_connection():
    if not HAS_SQL: return None
    conn_str = f"DRIVER={{{DB_CONFIG['driver']}}};SERVER={DB_CONFIG['server']};DATABASE={DB_CONFIG['database']};Trusted_Connection={DB_CONFIG['trust']};Encrypt={DB_CONFIG['encrypt']};TrustServerCertificate={DB_CONFIG['trust_cert']};"
    return pyodbc.connect(conn_str)

@app.get("/api/products")
async def get_products():
    logger.info("Requête reçue sur /api/products")
    results = []
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        # On utilise une requête plus simple pour éviter les erreurs de colonnes
        cursor.execute("SELECT * FROM dim_produit")
        columns = [column[0].lower() for column in cursor.description]
        
        for row in cursor.fetchall():
            res_dict = dict(zip(columns, row))
            results.append({
                "id": res_dict.get("id_produit") or res_dict.get("id") or 0,
                "name": res_dict.get("nom_produit") or res_dict.get("name") or "Produit sans nom",
                "category": res_dict.get("categorie") or res_dict.get("category") or "Artisanat",
                "subcategory": res_dict.get("sous_categorie") or res_dict.get("subcategory") or "Général",
                "price": 45.0,
                "image": "https://images.unsplash.com/photo-1549646849-0fa4b11f71df",
                "rating": 5.0,
                "desc": "Artisanat Tunisien authentique."
            })
        conn.close()
        logger.info(f"{len(results)} produits récupérés de SQL Server.")
    except Exception as e:
        logger.error(f"Erreur SQL Server: {e}")
        # FALLBACK IMMEDIAT
        results = [
            { "id": 1, "name": "Fouta Traditionnelle", "price": 35.0, "category": "Textile", "subcategory": "Linge de bain", "image": "https://images.unsplash.com/photo-1549646849-0fa4b11f71df", "rating": 5.0, "desc": "Coton bio tissé main." },
            { "id": 2, "name": "Céramique de Nabeul", "price": 55.0, "category": "Décoration", "subcategory": "Poterie", "image": "https://images.unsplash.com/photo-1549646849-0fa4b11f71df", "rating": 4.8, "desc": "Peinture à la main traditionnelle." }
        ]
    return results

@app.post("/predict/recommendations")
async def predict_recommendations_alias():
    return {"data": [{"FK_Client": 1, "Recommended_Product_ID": 105}]}

class OrderRequest(BaseModel):
    client_name: str
    product_name: str
    quantity: int
    total_price: float

@app.post("/api/orders")
async def create_order(req: OrderRequest):
    logger.info(f"Receiving order for {req.client_name}")
    try:
        conn = get_db_connection()
        if conn:
            cursor = conn.cursor()
            # Ensure table exists
            # --- 1. Find or create Client ---
            cursor.execute("SELECT TOP 1 ID_Client FROM Dim_Client WHERE Nom_Client = ?", (req.client_name,))
            client_row = cursor.fetchone()
            if client_row:
                fk_client = client_row[0]
            else:
                cursor.execute("SELECT ISNULL(MAX(ID_Client), 0) + 1 FROM Dim_Client")
                fk_client = cursor.fetchone()[0]
                cursor.execute("""
                    INSERT INTO Dim_Client (ID_Client, Code_Client, Nom_Client, Type_Client, Segmentation_Client)
                    VALUES (?, ?, ?, 'Nouveau', 'Non Défini')
                """, (fk_client, f"C{fk_client}", req.client_name))
            
            # --- 2. Find Product ---
            cursor.execute("SELECT TOP 1 ID_Produit FROM dim_produit WHERE Nom_Produit = ?", (req.product_name,))
            prod_row = cursor.fetchone()
            if prod_row:
                fk_produit = prod_row[0]
            else:
                # Si non trouvé, on cherche avec LIKE ou on met un fallback
                fk_produit = 1  # Fallback par défaut

            # --- 3. Create Commande ---
            cursor.execute("SELECT ISNULL(MAX(ID_Commande), 0) + 1 FROM Dim_Commande")
            fk_commande = cursor.fetchone()[0]
            cursor.execute("""
                INSERT INTO Dim_Commande (ID_Commande, Num_Commande, Statut_Commande, Date_Commande, Method_payement, Method_Livraison)
                VALUES (?, ?, 'Confirmée', GETDATE(), 'En ligne', 'Domicile')
            """, (fk_commande, fk_commande))

            # --- 4. Insert into FACT_ACTIVITE ---
            cursor.execute("""
                INSERT INTO FACT_ACTIVITE (FK_Produit, FK_Client, FK_Commande, Quantite, Montant_TTC)
                VALUES (?, ?, ?, ?, ?)
            """, (fk_produit, fk_client, fk_commande, req.quantity, req.total_price))

            conn.commit()
            conn.close()
            return {"status": "success", "message": "Commande enregistrée dans le DWH_Artisanat"}
        else:
            raise Exception("No DB connection")
    except Exception as e:
        logger.error(f"Error saving order to DB: {e}. Using JSON fallback.")
        import json
        from datetime import datetime
        fallback_file = Path(__file__).parent.parent / "orders_fallback.json"
        orders = []
        if fallback_file.exists():
            with open(fallback_file, "r", encoding="utf-8") as f:
                try: orders = json.load(f)
                except: pass
        orders.append({
            "client_name": req.client_name,
            "product_name": req.product_name,
            "quantity": req.quantity,
            "total_price": req.total_price,
            "order_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        })
        with open(fallback_file, "w", encoding="utf-8") as f:
            json.dump(orders, f, ensure_ascii=False, indent=4)
        return {"status": "mock_success", "message": str(e)}

# =============================================
# COMPLAINTS (RÉCLAMATIONS) ENDPOINTS
# =============================================
import json as _json
from datetime import datetime as _dt
from pathlib import Path as _Path

COMPLAINTS_FILE = _Path(__file__).parent.parent / "complaints.json"

class ComplaintRequest(BaseModel):
    client_name: str
    artisan_name: str
    artisan_specialty: str
    message: str

def _generate_ai_reply(artisan_name: str, artisan_specialty: str, message: str) -> str:
    """Rule-based AI reply for complaints — no external API needed."""
    lc = message.lower()
    ticket = f"#RCL-{_dt.now().strftime('%Y%m%d%H%M%S')}"
    
    if any(w in lc for w in ['délai', 'livraison', 'retard', 'pas reçu', 'n\'est pas arrivé']):
        return (f"Bonjour, merci de nous avoir contactés concernant {artisan_name}. "
                f"Votre réclamation de délai de livraison a été enregistrée sous le dossier {ticket}. "
                f"Un responsable logistique vous contactera sous 24h ouvrables. Nous nous excusons pour la gêne occasionnée.")
    
    if any(w in lc for w in ['qualité', 'défaut', 'cassé', 'abimé', 'endommagé', 'mauvaise']):
        return (f"Nous sommes vraiment désolés pour ce problème de qualité avec {artisan_name} ({artisan_specialty}). "
                f"Dossier {ticket} ouvert en PRIORITÉ. "
                f"Merci de nous envoyer des photos du produit endommagé. Un remplacement ou remboursement sera traité sous 48h.")
    
    if any(w in lc for w in ['prix', 'facture', 'remboursement', 'trop cher', 'erreur de prix']):
        return (f"Votre réclamation financière concernant {artisan_name} a été enregistrée. Dossier {ticket}. "
                f"Notre équipe comptable examinera votre dossier et vous contactera sous 48h avec une solution.")
    
    if any(w in lc for w in ['impoli', 'comportement', 'service client', 'attitude', 'mauvais accueil']):
        return (f"Nous prenons très au sérieux votre réclamation concernant le comportement de notre Maâlem {artisan_name}. "
                f"Dossier {ticket} transmis à la direction. Nous vous présentons nos sincères excuses.")
    
    return (f"Merci pour votre réclamation concernant {artisan_name} ({artisan_specialty}). "
            f"Votre dossier {ticket} a été créé et transmis à notre équipe CMO. "
            f"Nous vous contacterons dans les plus brefs délais pour résoudre cette situation.")

@app.post("/api/complaints")
async def create_complaint(req: ComplaintRequest):
    ai_reply = _generate_ai_reply(req.artisan_name, req.artisan_specialty, req.message)
    ticket = f"RCL-{_dt.now().strftime('%Y%m%d%H%M%S')}"
    now_str = _dt.now().strftime("%Y-%m-%d %H:%M:%S")

    # 1. Try SQL Server first
    sql_saved = False
    try:
        conn = get_db_connection()
        if conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO Dim_Reclamation
                    (Ticket, Nom_Client, Nom_Maalem, Specialite_Maalem, Message_Client, Reponse_IA, Date_Reclamation, Statut)
                VALUES (?, ?, ?, ?, ?, ?, GETDATE(), 'Ouvert')
            """, (
                ticket,
                req.client_name or 'Anonyme',
                req.artisan_name,
                req.artisan_specialty,
                req.message,
                ai_reply
            ))
            conn.commit()
            conn.close()
            sql_saved = True
            logger.info(f"Complaint saved to SQL Server: {ticket}")
    except Exception as e:
        logger.warning(f"SQL Server save failed, falling back to JSON: {e}")

    # 2. JSON fallback if SQL failed
    if not sql_saved:
        complaint = {
            "ticket": ticket, "client_name": req.client_name,
            "artisan_name": req.artisan_name, "artisan_specialty": req.artisan_specialty,
            "message": req.message, "ai_reply": ai_reply,
            "created_at": now_str, "status": "Ouvert"
        }
        complaints = []
        if COMPLAINTS_FILE.exists():
            try:
                with open(COMPLAINTS_FILE, "r", encoding="utf-8") as f:
                    complaints = _json.load(f)
            except: pass
        complaints.append(complaint)
        with open(COMPLAINTS_FILE, "w", encoding="utf-8") as f:
            _json.dump(complaints, f, ensure_ascii=False, indent=4)
        logger.info(f"Complaint saved to JSON fallback: {ticket}")

    return {"status": "success", "ticket": ticket, "ai_reply": ai_reply, "saved_to": "sql" if sql_saved else "json"}

@app.get("/api/complaints")
async def get_complaints():
    # 1. Try SQL Server
    try:
        conn = get_db_connection()
        if conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT TOP 200
                    Ticket, Nom_Client, Nom_Maalem, Specialite_Maalem,
                    Message_Client, Reponse_IA,
                    FORMAT(Date_Reclamation, 'yyyy-MM-dd HH:mm:ss') AS created_at,
                    Statut
                FROM Dim_Reclamation
                ORDER BY Date_Reclamation DESC
            """)
            rows = cursor.fetchall()
            conn.close()
            return [
                {
                    "ticket": r[0], "client_name": r[1], "artisan_name": r[2],
                    "artisan_specialty": r[3], "message": r[4], "ai_reply": r[5],
                    "created_at": r[6], "status": r[7]
                } for r in rows
            ]
    except Exception as e:
        logger.warning(f"SQL read failed, using JSON: {e}")

    # 2. JSON fallback
    if not COMPLAINTS_FILE.exists():
        return []
    try:
        with open(COMPLAINTS_FILE, "r", encoding="utf-8") as f:
            data = _json.load(f)
        return list(reversed(data))
    except:
        return []

if __name__ == "__main__":
    import uvicorn
    print("\n" + "="*50)
    print("🚀 SERVEUR API MLOPS EN COURS DE DÉMARRAGE")
    print("📡 URL: http://127.0.0.1:8000")
    print("📦 ENDPOINT PRODUITS: http://127.0.0.1:8000/api/products")
    print("="*50 + "\n")
    uvicorn.run(app, host="127.0.0.1", port=8000, log_level="info")
