import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta
import os

# Configurando semente para reprodutibilidade
random.seed(42)
np.random.seed(42)

# Lista de municípios reais do Paraná com coordenadas e regiões administrativas
municipios_dados = [
    {"nome": "Curitiba", "lat": -25.4290, "lon": -49.2671, "regiao": "Região Metropolitana de Curitiba", "peso": 0.35},
    {"nome": "Londrina", "lat": -23.3106, "lon": -51.1628, "regiao": "Norte Pioneiro", "peso": 0.12},
    {"nome": "Maringá", "lat": -23.4209, "lon": -51.9331, "regiao": "Noroeste", "peso": 0.10},
    {"nome": "Cascavel", "lat": -24.9578, "lon": -53.4590, "regiao": "Oeste", "peso": 0.08},
    {"nome": "Ponta Grossa", "lat": -25.0950, "lon": -50.1619, "regiao": "Campos Gerais", "peso": 0.07},
    {"nome": "Foz do Iguaçu", "lat": -25.5089, "lon": -54.5847, "regiao": "Oeste", "peso": 0.05},
    {"nome": "Guarapuava", "lat": -25.3907, "lon": -51.4628, "regiao": "Centro-Sul", "peso": 0.04},
    {"nome": "Pato Branco", "lat": -26.2289, "lon": -52.6714, "regiao": "Sudoeste", "peso": 0.035},
    {"nome": "Francisco Beltrão", "lat": -26.0811, "lon": -53.0536, "regiao": "Sudoeste", "peso": 0.03},
    {"nome": "Toledo", "lat": -24.7149, "lon": -53.7432, "regiao": "Oeste", "peso": 0.03},
    {"nome": "Umuarama", "lat": -23.7661, "lon": -53.3250, "regiao": "Noroeste", "peso": 0.025},
    {"nome": "Paranavaí", "lat": -23.0822, "lon": -52.4639, "regiao": "Noroeste", "peso": 0.02},
    {"nome": "Campo Mourão", "lat": -24.0439, "lon": -52.3789, "regiao": "Centro-Oeste", "peso": 0.02},
    {"nome": "Cornélio Procópio", "lat": -23.1811, "lon": -50.6467, "regiao": "Norte Pioneiro", "peso": 0.015},
    {"nome": "Jacarezinho", "lat": -23.1594, "lon": -49.9722, "regiao": "Norte Pioneiro", "peso": 0.01}
]

# Setor de tecnologia CNAEs
cnaes = [
    {"codigo": "6201-5/01", "descricao": "Desenvolvimento de programas de computador sob encomenda"},
    {"codigo": "6202-3/00", "descricao": "Desenvolvimento e licenciamento de programas de computador customizáveis"},
    {"codigo": "6203-1/00", "descricao": "Desenvolvimento e licenciamento de programas de computador não-customizáveis"},
    {"codigo": "6204-0/00", "descricao": "Consultoria em tecnologia da informação"},
    {"codigo": "6209-1/00", "descricao": "Suporte técnico, manutenção e outros serviços em tecnologia da informação"},
    {"codigo": "7210-0/00", "descricao": "Pesquisa e desenvolvimento experimental em ciências físicas e naturais (Biotecnologia/P&D)"}
]

# Nomes de bairros fictícios por cidade
bairros_cidade = ["Centro", "Jardim Alegre", "Vila Nova", "Industrial", "Alto da Glória", "Parque Tecnológico", "Batel", "Cabral", "Aeroporto", "Universitário"]

# Portes de empresas
portes = ["Microempresa (ME)", "Empresa de Pequeno Porte (EPP)", "Sociedade Limitada (LTDA)", "Demais/S.A."]

# Nomes de pessoas para simular MEIs
nomes_meis = [
    "ARIANE SILVA DO ROSARIO", "JOAO SILVA MENDES", "MARIA EDUARDA SANTOS", 
    "PEDRO GOMES OLIVEIRA", "LUCAS MENDONCA COSTA", "BEATRIZ ALMEIDA PEREIRA",
    "GABRIEL SOUZA LIMA", "JULIANA RODRIGUES CARVALHO", "CARLOS ALBERTO DIAS",
    "ANA CLARA MARTINS"
]

def gerar_cnpj_parcial():
    # Retorna um CNPJ mascarado para simular dados abertos
    bloco1 = random.randint(10, 99)
    bloco2 = random.randint(100, 999)
    bloco3 = random.randint(100, 999)
    return f"{bloco1}.{bloco2}.{bloco3}/0001-XX"

def gerar_cpf_simulado():
    # Retorna um CPF simulado no formato ###.###.###-##
    b1 = random.randint(100, 999)
    b2 = random.randint(100, 999)
    b3 = random.randint(100, 999)
    b4 = random.randint(10, 99)
    return f"{b1}.{b2}.{b3}-{b4}"

def gerar_data_abertura():
    # Gera data de abertura entre 2015 e 2024
    start_date = datetime(2015, 1, 1)
    end_date = datetime(2024, 12, 31)
    time_between_dates = end_date - start_date
    days_between_dates = time_between_dates.days
    random_number_of_days = random.randrange(days_between_dates)
    random_date = start_date + timedelta(days=random_number_of_days)
    return random_date

print("Gerando base de dados de Empresas e Setores de Tecnologia do Paraná...")

total_empresas = 3000
dados = []

for i in range(total_empresas):
    # Seleciona o município baseado no peso (Curitiba, Londrina, etc., com mais empresas)
    mun_escolhido = random.choices(municipios_dados, weights=[m["peso"] for m in municipios_dados], k=1)[0]
    
    # Detalhes do município
    nome_mun = mun_escolhido["nome"]
    # Adiciona ruído intencional em 5% dos nomes dos municípios (letras maiúsculas/minúsculas e espaços)
    if random.random() < 0.05:
        noise_type = random.choice([1, 2, 3])
        if noise_type == 1:
            nome_mun = f"  {nome_mun}  "
        elif noise_type == 2:
            nome_mun = nome_mun.lower()
        else:
            nome_mun = nome_mun.upper()
            
    lat = mun_escolhido["lat"] + random.uniform(-0.02, 0.02) # Leve ruído nas coordenadas
    lon = mun_escolhido["lon"] + random.uniform(-0.02, 0.02)
    regiao = mun_escolhido["regiao"]
    
    # CNPJ
    cnpj = gerar_cnpj_parcial()
    
    # Porte e Razão Social
    porte = random.choices(portes, weights=[0.45, 0.25, 0.25, 0.05], k=1)[0]
    
    is_mei = False
    if porte == "Microempresa (ME)" and random.random() < 0.4:
        is_mei = True
        
    cnae = random.choice(cnaes)
    
    if is_mei:
        # MEI: Razão Social inclui CPF e nome completo do sócio (Risco LGPD)
        cpf = gerar_cpf_simulado()
        nome_prop = random.choice(nomes_meis)
        razao_social = f"{cpf} - {nome_prop}"
        nome_fantasia = f"{nome_prop.split()[0]} Tecnologia MEI"
    else:
        # Empresas normais
        sufixos = ["Sistemas", "Software", "Consultoria TI", "Data Solutions", "Tech", "Biotecnologia", "P&D Inovação"]
        sufixo = random.choice(sufixos)
        identificador = f"{mun_escolhido['nome'].replace(' ', '')} {sufixo}"
        
        tipo_juridico = "LTDA" if porte == "Sociedade Limitada (LTDA)" else ("S.A." if porte == "Demais/S.A." else "ME")
        razao_social = f"{identificador.upper()} {tipo_juridico}"
        nome_fantasia = identificador
        
    # Bairro
    # Alguns nulos em Bairro (2% de chances)
    bairro = np.nan if random.random() < 0.02 else random.choice(bairros_cidade)
    
    # Data de abertura
    dt_abertura = gerar_data_abertura()
    data_abertura_str = dt_abertura.strftime("%Y-%m-%d")
    ano_abertura = dt_abertura.year
    
    # Status Cadastral
    # Se a empresa é mais antiga, há mais chance de estar inativa
    idade_anos = 2025 - ano_abertura
    chance_inativa = 0.05 + (idade_anos * 0.04) # empresas de 10 anos atrás têm 45% de chance de estarem inativas
    status = "Inativa" if random.random() < chance_inativa else "Ativa"
    
    # Alguns status cadastrais nulos para tratamento (1% de chances)
    if random.random() < 0.01:
        status = np.nan
        
    dados.append({
        "cnpj": cnpj,
        "razao_social": razao_social,
        "nome_fantasia": nome_fantasia,
        "municipio": nome_mun,
        "bairro": bairro,
        "regiao_administrativa": regiao,
        "cnae_codigo": cnae["codigo"],
        "cnae_descricao": cnae["descricao"],
        "porte": porte,
        "data_abertura": data_abertura_str,
        "ano_abertura": ano_abertura,
        "status_cadastral": status,
        "latitude": round(lat, 4),
        "longitude": round(lon, 4)
    })

df = pd.DataFrame(dados)

# Salva arquivo CSV no diretório
output_file = "empresas_tecnologia_parana.csv"
df.to_csv(output_file, index=False, encoding="utf-8-sig")

print(f"Base de dados simulada criada com sucesso em '{output_file}'!")
print(f"Total de registros: {len(df)}")
print(f"Quantidade de municípios: {df['municipio'].str.strip().str.title().nunique()}")
print(f"Número de MEIs potencialmente com exposição de CPF (a serem tratados via LGPD): {df['razao_social'].str.contains(r'\d{3}\.\d{3}\.\d{3}-\d{2}').sum()}")
