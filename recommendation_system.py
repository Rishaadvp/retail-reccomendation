import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import os
import urllib.request
from fpdf import FPDF
import datetime
import warnings

warnings.filterwarnings("ignore")

DATA_URL = "https://archive.ics.uci.edu/ml/machine-learning-databases/00352/Online%20Retail.xlsx"
CSV_FILE = "OnlineRetail.csv"

def get_data():
    if not os.path.exists(CSV_FILE):
        print("Dataset not found locally. Downloading from UCI Machine Learning Repository (approx 23 MB)...")
        urllib.request.urlretrieve(DATA_URL, "OnlineRetail.xlsx")
        print("Download complete. Converting to CSV for faster access.")
        df = pd.read_excel("OnlineRetail.xlsx")
        df.to_csv(CSV_FILE, index=False)
        print("Conversion complete.")
    else:
        print(f"Loading {CSV_FILE}...")
        df = pd.read_csv(CSV_FILE)
    return df

def data_description(df):
    print("\n--- Data Description ---")
    print(df.info())
    
    # Preprocessing
    df.dropna(subset=['Description', 'CustomerID'], inplace=True)
    df['InvoiceNo'] = df['InvoiceNo'].astype('str')
    # Filter cancellations
    df = df[~df['InvoiceNo'].str.contains('C')]
    df['Quantity'] = pd.to_numeric(df['Quantity'], errors='coerce')
    df = df[df['Quantity'] > 0]
    df['InvoiceDate'] = pd.to_datetime(df['InvoiceDate'])
    df['Month'] = df['InvoiceDate'].dt.month
    df['Year'] = df['InvoiceDate'].dt.year
    df['TotalAmount'] = df['Quantity'] * df['UnitPrice']
    return df

def heatmap_and_pivot(df):
    print("\n--- Creating Pivot Table and Heatmap ---")
    # Top 10 countries by total sales
    top_countries = df.groupby('Country')['TotalAmount'].sum().sort_values(ascending=False).head(10).index
    df_top_countries = df[df['Country'].isin(top_countries)]
    
    pivot = pd.pivot_table(df_top_countries, values='TotalAmount', index='Country', columns='Month', aggfunc='sum', fill_value=0)
    print("Pivot Table (Sales by Country and Month):")
    print(pivot.head())
    
    plt.figure(figsize=(10, 6))
    sns.heatmap(pivot, cmap="YlGnBu", annot=False)
    plt.title("Heatmap: Sales by Country and Month")
    plt.tight_layout()
    plt.savefig("Heatmap_Sales.png")
    print("Heatmap saved as 'Heatmap_Sales.png'")

def find_popular_items(df):
    print("\n--- Finding Popular Items ---")
    
    # Globally
    global_popular = df.groupby('Description')['Quantity'].sum().sort_values(ascending=False).head(5)
    print("\nGlobal Top 5 Popular Items:")
    print(global_popular)
    
    # Country-wise (Example: Germany)
    country = 'Germany'
    country_popular = df[df['Country'] == country].groupby('Description')['Quantity'].sum().sort_values(ascending=False).head(5)
    print(f"\nCountry-wise Top 5 Popular Items ({country}):")
    print(country_popular)
    
    # Month-wise (Example: November - Month 11)
    month = 11
    month_popular = df[df['Month'] == month].groupby('Description')['Quantity'].sum().sort_values(ascending=False).head(5)
    print(f"\nMonth-wise Top 5 Popular Items (Month {month}):")
    print(month_popular)
    
    return global_popular, country_popular, month_popular

def recommend(df, country=None, month=None, top_n=5):
    """Function to analyze & print recommendations based on popularity."""
    print(f"\n--- Recommendations (Country: {country}, Month: {month}) ---")
    filtered_df = df.copy()
    
    if country:
        filtered_df = filtered_df[filtered_df['Country'] == country]
    if month:
        filtered_df = filtered_df[filtered_df['Month'] == month]
        
    if filtered_df.empty:
        print("No exact data found for the given criteria, falling back to global recommendations.")
        filtered_df = df.copy()
        
    recommendations = filtered_df.groupby('Description')['Quantity'].sum().sort_values(ascending=False).head(top_n)
    
    for idx, item in enumerate(recommendations.index, 1):
        print(f"{idx}. {item}")

def generate_pdf_submission():
    print("\n--- Generating PDF Code format for submission ---")
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Courier", size=8)
    try:
        with open(__file__, "r", encoding="utf-8") as f:
            for line in f:
                # Handle extended characters properly for built-in font
                pdf.cell(200, 4, txt=line.encode('latin-1', 'replace').decode('latin-1').replace('\n', ''), ln=True)
        pdf.output("Recommendation_System_Code.pdf")
        print("Success! Code saved to Recommendation_System_Code.pdf")
    except Exception as e:
        print(f"PDF generation failed: {str(e)}")

if __name__ == "__main__":
    df_raw = get_data()
    df_clean = data_description(df_raw)
    
    heatmap_and_pivot(df_clean)
    find_popular_items(df_clean)
    
    # Using the Recommendation Function
    recommend(df_clean, country="United Kingdom", month=12)
    recommend(df_clean, country="France", month=None)
    
    generate_pdf_submission()
