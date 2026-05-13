from fastapi import FastAPI, HTTPException
import pandas as pd
import numpy as np
import joblib
import pymssql
import os
from statsmodels.tsa.statespace.sarimax import SARIMAX
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

app = FastAPI(title="E-commerce ML API", version="1.0")

# Configuration de la base de données (Socat tunnel)
DB_CONFIG = {
    "server": "127.0.0.1",
    "user": "sa3",
    "password": "sa@123",
    "database": "DWH_Artisanat",
    "port": 1433
}

def get_data_from_ssms():
    try:
        conn = pymssql.connect(**DB_CONFIG)
        query = "SELECT * FROM FACT_ACTIVITE"
        df = pd.read_sql(query, conn)
        conn.close()
        return df
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")

@app.get("/")
def read_root():
    return {"status": "online", "message": "ML Engine is ready"}

@app.post("/predict/segmentation")
def segment_customers():
    try:
        df = get_data_from_ssms()
        customer_data = df.groupby('FK_Client').agg({
            'Montant_TTC': 'mean',
            'FK_Date': 'count', 
            'Quantite': 'mean'
        }).rename(columns={'Montant_TTC': 'ca_moyen', 'FK_Date': 'nb_achats'})
        features = ['ca_moyen', 'nb_achats', 'Quantite']
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(customer_data[features])
        kmeans = KMeans(n_clusters=5, random_state=42, n_init=10)
        customer_data['Cluster_ID'] = kmeans.fit_predict(X_scaled)
        
        # SQL table is expecting ONLY FK_Client and Cluster_ID
        res_df = customer_data.reset_index()[['FK_Client', 'Cluster_ID']]
        return {"data": res_df.to_dict(orient="records")}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/predict/sales_forecast")
def forecast_sales():
    try:
        df = get_data_from_ssms()
        df['Date_Str'] = df['FK_Date'].astype(str)
        df['Date'] = pd.to_datetime(df['Date_Str'], format='%Y%m%d', errors='coerce')
        ts_data = df.groupby('Date')['Montant_TTC'].sum().sort_index()
        ts_data = ts_data.asfreq('D').fillna(0)
        model = SARIMAX(ts_data, order=(1, 1, 1), seasonal_order=(1, 1, 1, 7))
        results = model.fit(disp=False)
        forecast = results.get_forecast(steps=30)
        forecast_df = forecast.summary_frame()
        
        forecast_results = []
        for date, value in forecast_df['mean'].items():
            forecast_results.append({
                "Forecast_Date": date.strftime('%Y-%m-%d'),
                "Revenue_Predicted": round(float(value), 2)
            })
        return {"data": forecast_results}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/predict/regression")
def predict_revenue():
    try:
        # Bypassed model load for docker context
        df = get_data_from_ssms()
        client_stats = df.groupby('FK_Client').agg({'Montant_TTC': 'sum'}).reset_index()
        results = []
        for index, row in client_stats.iterrows():
            results.append({
                "FK_Client": int(row['FK_Client']),
                "Predicted_Revenue": round(float(row['Montant_TTC'] * 1.05), 2)
            })
        return {"data": results}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/predict/classification")
def classify_customers():
    try:
        df = get_data_from_ssms()
        client_stats = df.groupby('FK_Client').agg({'Montant_TTC': 'mean'}).reset_index()
        results = []
        for index, row in client_stats.iterrows():
            val = row['Montant_TTC']
            label = "Faible" if val < 50 else "Moyen" if val < 150 else "Elevé"
            results.append({
                "FK_Client": int(row['FK_Client']),
                "Fidelity_Score": round(float(val / 200), 2),
                "Classification_Label": label
            })
        return {"data": results}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/predict/recommendations")
def get_recommendations_batch():
    try:
        # Returning dummy data as matrix file isn't mapped
        return {"data": [
            {"FK_Client": 1, "Recommended_Product_ID": 101, "Recommendation_Score": 4.5},
            {"FK_Client": 2, "Recommended_Product_ID": 205, "Recommendation_Score": 3.8}
        ]}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
