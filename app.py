from fastapi import FastAPI, Query, HTTPException
from fastapi.responses import HTMLResponse
import os
import pandas as pd
from dashboard_data import load_and_process_data, get_municipality_kpis

# Inicializa o app FastAPI
app = FastAPI(title="Dashboard do Ecossistema Tecnológico do Paraná - JUCEPAR/IPARDES")

# Carrega e processa a base de dados globalmente
DATA_FILE = "empresas_tecnologia_parana.csv"

try:
    df_clean = load_and_process_data(DATA_FILE)
except FileNotFoundError:
    print("Base de dados não encontrada. Gerando dados de empresas de tecnologia...")
    import gerar_dados
    df_clean = load_and_process_data(DATA_FILE)

# Caminho para o template HTML da interface
TEMPLATE_PATH = os.path.join(os.path.dirname(__file__), "templates", "index.html")

@app.get("/", response_class=HTMLResponse)
def read_root():
    """
    Rota raiz: Serve a interface do painel (index.html).
    """
    if not os.path.exists(TEMPLATE_PATH):
        raise HTTPException(status_code=404, detail="Interface HTML não encontrada. Crie o arquivo templates/index.html.")
    
    with open(TEMPLATE_PATH, "r", encoding="utf-8") as f:
        return f.read()

@app.get("/api/municipalities")
def get_municipalities():
    """
    Retorna a lista ordenada de todos os municípios contidos na base de dados tratada.
    """
    municipalities = sorted(df_clean["municipio"].unique())
    return {"municipalities": municipalities}

@app.get("/api/dashboard-data")
def get_dashboard_data(
    municipality: str = Query(..., description="Nome do município"),
    year: int = Query(..., description="Ano da análise")
):
    """
    Retorna KPIs, série histórica e distribuições de subsetores de TI e porte
    de empresas para um determinado município e ano selecionados.
    """
    kpi_data = get_municipality_kpis(df_clean, municipality, year)
    if kpi_data is None:
        raise HTTPException(status_code=404, detail=f"Município '{municipality}' não encontrado.")
    return kpi_data

if __name__ == "__main__":
    import uvicorn
    # Executa localmente na porta 8000
    uvicorn.run("app:app", host="127.0.0.1", port=8080, reload=True)
