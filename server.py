import pandas as pd
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
import os

import recommendation_system as rs

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory="static"), name="static")

df_clean = None

@app.on_event("startup")
async def startup_event():
    global df_clean
    print("Loading Dataset into Memory...")
    # Get raw data (it will download if missing, but it should be present)
    df_raw = rs.get_data()
    df_clean = rs.data_description(df_raw)
    
    print("Generating Heatmap for Web View...")
    # Generate Heatmap (saves to Heatmap_Sales.png)
    rs.heatmap_and_pivot(df_clean)
    
    # Move heatmap to static folder so it can be served nicely
    if os.path.exists("Heatmap_Sales.png"):
        if os.path.exists("static/Heatmap_Sales.png"):
            os.remove("static/Heatmap_Sales.png")
        os.rename("Heatmap_Sales.png", "static/Heatmap_Sales.png")
    
    print("Server ready! Go to http://localhost:8000")

@app.get("/")
def serve_home():
    return FileResponse("static/index.html")

@app.get("/api/stats")
def get_stats():
    if df_clean is not None:
        return {
            "transactions": len(df_clean),
            "unique_items": df_clean['Description'].nunique(),
            "countries": df_clean['Country'].nunique()
        }
    return {"transactions": 0, "unique_items": 0, "countries": 0}

@app.get("/api/global")
def get_global():
    global_pop, _, _ = rs.find_popular_items(df_clean)
    return {"data": [{"name": str(k), "value": int(v)} for k, v in global_pop.items()]}

@app.get("/api/countries")
def get_countries():
    # Top 20 countries
    top_c = df_clean.groupby('Country')['Quantity'].sum().sort_values(ascending=False).head(20).index.tolist()
    return {"countries": top_c}

@app.get("/api/recommend")
def get_recommendations(country: str = None, month: int = None):
    filtered_df = df_clean.copy()
    
    if country and country != 'All':
        filtered_df = filtered_df[filtered_df['Country'] == country]
    if month and int(month) > 0:
        filtered_df = filtered_df[filtered_df['Month'] == int(month)]
        
    if filtered_df.empty:
        return {"data": [], "message": f"No data for Country: {country}, Month: {month}"}
        
    recommendations = filtered_df.groupby('Description')['Quantity'].sum().sort_values(ascending=False).head(5)
    
    return {
        "data": [{"name": str(k), "value": int(v)} for k, v in recommendations.items()],
        "message": "Success"
    }
