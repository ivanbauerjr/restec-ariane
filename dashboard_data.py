import pandas as pd
import numpy as np
import re

def load_and_process_data(filepath="empresas_tecnologia_parana.csv"):
    """
    Carrega a base de dados de empresas de tecnologia do Paraná,
    realiza o pipeline de tratamento de dados (ETL), e aplica regras de LGPD.
    """
    if not pd.io.common.file_exists(filepath):
        raise FileNotFoundError(f"Arquivo de dados não encontrado: {filepath}. Rode gerar_dados.py primeiro.")
        
    df = pd.read_csv(filepath)
    
    # --- 1. Tratamento de Dados (Limpeza e Padronização) ---
    
    # Padronização de nomes de municípios: remover espaços extras nas pontas e converter para Title Case
    df['municipio'] = df['municipio'].astype(str).str.strip().str.title()
    
    # Tratamento de valores ausentes (NaN)
    # Bairro nulo é preenchido com "Não Informado"
    df['bairro'] = df['bairro'].fillna("Não Informado").astype(str).str.strip().str.title()
    
    # Status Cadastral nulo: assume-se "Ativa" como padrão
    df['status_cadastral'] = df['status_cadastral'].fillna("Ativa").astype(str).str.strip().str.title()
    
    # --- 2. Conformidade com LGPD (Mascaramento de CPFs de MEIs) ---
    # MEIs frequentemente possuem o CPF do proprietário na Razão Social.
    # Exemplo: "123.456.789-00 - ARIANE SILVA DO ROSARIO" -> "***.***.***-** - ARIANE SILVA DO ROSARIO"
    cpf_pattern = r'\d{3}\.\d{3}\.\d{3}-\d{2}'
    
    def mask_cpf(razao_social):
        if pd.isna(razao_social):
            return razao_social
        return re.sub(cpf_pattern, '***.***.***-**', str(razao_social))
        
    df['razao_social'] = df['razao_social'].apply(mask_cpf)
    
    # Padroniza também nome fantasia e porte
    df['nome_fantasia'] = df['nome_fantasia'].fillna("Não Informado").astype(str).str.strip()
    df['porte'] = df['porte'].fillna("Outros").astype(str).str.strip()
    
    return df

def get_municipality_kpis(df, municipality, year):
    """
    Calcula os 4 KPIs para o município e ano selecionados.
    """
    m_clean = municipality.strip().title()
    
    # Filtra dados do município e região
    df_m_all = df[df['municipio'] == m_clean]
    if df_m_all.empty:
        return None
        
    region = df_m_all.iloc[0]['regiao_administrativa']
    df_r_all = df[df['regiao_administrativa'] == region]
    
    # 1. Total de Empresas de TI Ativas (abertas até o ano selecionado e atualmente ativas)
    # Nota: Como não temos data de fechamento, consideramos ativas as empresas com ano_abertura <= year e status_cadastral == 'Ativa'
    ativas_m = df_m_all[(df_m_all['ano_abertura'] <= year) & (df_m_all['status_cadastral'] == 'Ativa')]
    total_ativas = len(ativas_m)
    
    # 2. Representatividade Regional (DTR): % de ativas do município em relação à Região Administrativa no ano
    ativas_r = df_r_all[(df_r_all['ano_abertura'] <= year) & (df_r_all['status_cadastral'] == 'Ativa')]
    total_ativas_r = len(ativas_r)
    dtr = round((total_ativas / total_ativas_r) * 100, 2) if total_ativas_r > 0 else 0.0
    
    # 3. Taxa de Abertura do Ano (TAET): % de novas empresas abertas no ano Y sobre as ativas no ano Y
    abertas_no_ano = len(df_m_all[df_m_all['ano_abertura'] == year])
    taet = round((abertas_no_ano / total_ativas) * 100, 2) if total_ativas > 0 else 0.0
    
    # 4. Taxa de Inatividade Acumulada (IIR): % de empresas inativas com data de abertura <= year
    empresas_ate_ano = df_m_all[df_m_all['ano_abertura'] <= year]
    total_empresas_ate_ano = len(empresas_ate_ano)
    inativas_ate_ano = len(empresas_ate_ano[df_m_all['status_cadastral'] == 'Inativa'])
    iir = round((inativas_ate_ano / total_empresas_ate_ano) * 100, 2) if total_empresas_ate_ano > 0 else 0.0
    
    # KPIs do ano anterior para comparação
    prev_year = year - 1
    ativas_m_prev = df_m_all[(df_m_all['ano_abertura'] <= prev_year) & (df_m_all['status_cadastral'] == 'Ativa')]
    total_ativas_prev = len(ativas_m_prev)
    
    empresas_ate_prev_ano = df_m_all[df_m_all['ano_abertura'] <= prev_year]
    total_empresas_ate_prev_ano = len(empresas_ate_prev_ano)
    inativas_ate_prev_ano = len(empresas_ate_prev_ano[df_m_all['status_cadastral'] == 'Inativa'])
    iir_prev = round((inativas_ate_prev_ano / total_empresas_ate_prev_ano) * 100, 2) if total_empresas_ate_prev_ano > 0 else 0.0
    
    # Variações
    var_ativas_pct = round(((total_ativas - total_ativas_prev) / total_ativas_prev) * 100, 2) if total_ativas_prev > 0 else 0.0
    var_iir_pontos = round(iir - iir_prev, 2)
    
    # Distribuição por Porte no ano selecionado
    dist_porte = ativas_m['porte'].value_counts().to_dict()
    # Garante todas as chaves
    portes_validos = ["Microempresa (ME)", "Empresa de Pequeno Porte (EPP)", "Sociedade Limitada (LTDA)", "Demais/S.A."]
    dist_porte = {p: int(dist_porte.get(p, 0)) for p in portes_validos}
    
    # Distribuição por Subsetor (CNAE Simplificado) no ano selecionado
    # Mapeia CNAE código para abreviação amigável
    cnae_map = {
        "6201-5/01": "Desenv. Software",
        "6202-3/00": "Software Customizável",
        "6203-1/00": "Software Padronizado",
        "6204-0/00": "Consultoria TI",
        "6209-1/00": "Suporte Técnico",
        "7210-0/00": "Pesquisa & Biotec"
    }
    dist_cnae = ativas_m['cnae_codigo'].value_counts().to_dict()
    dist_cnae_amigavel = {cnae_map.get(k, k): int(v) for k, v in dist_cnae.items()}
    # Preenche CNAEs ausentes
    for v in cnae_map.values():
        if v not in dist_cnae_amigavel:
            dist_cnae_amigavel[v] = 0
            
    # Coordenadas geográficas
    latitude = float(df_m_all.iloc[0]['latitude'])
    longitude = float(df_m_all.iloc[0]['longitude'])
    
    # Histórico Temporal (2015 a 2024)
    anos = sorted(list(range(2015, 2025)))
    historico = {
        "anos": anos,
        "aberturas": [len(df_m_all[df_m_all['ano_abertura'] == a]) for a in anos],
        "acumulado_ativas": [len(df_m_all[(df_m_all['ano_abertura'] <= a) & (df_m_all['status_cadastral'] == 'Ativa')]) for a in anos],
        "iir_historico": []
    }
    
    for a in anos:
        emp_ate_a = df_m_all[df_m_all['ano_abertura'] <= a]
        inativas_ate_a = len(emp_ate_a[df_m_all['status_cadastral'] == 'Inativa'])
        total_a = len(emp_ate_a)
        historico["iir_historico"].append(round((inativas_ate_a / total_a) * 100, 2) if total_a > 0 else 0.0)
        
    return {
        "municipio": m_clean,
        "regiao_administrativa": region,
        "ano": year,
        "latitude": latitude,
        "longitude": longitude,
        "kpis": {
            "total_ativas": total_ativas,
            "dtr": dtr,
            "taet": taet,
            "iir": iir
        },
        "comparativo": {
            "var_ativas_pct": var_ativas_pct,
            "var_iir_pontos": var_iir_pontos,
            "abertas_no_ano": abertas_no_ano
        },
        "dist_porte": dist_porte,
        "dist_cnae": dist_cnae_amigavel,
        "historico": historico
    }

if __name__ == "__main__":
    # Teste rápido
    df = load_and_process_data()
    print("Processamento concluído com sucesso!")
    print(f"Total de registros limpos: {len(df)}")
    print("\nExemplo de Razões Sociais mascaradas (LGPD):")
    print(df[['razao_social', 'porte']].head(10))
    
    print("\nCalculando KPIs de Curitiba em 2024:")
    kpis = get_municipality_kpis(df, "Curitiba", 2024)
    print(kpis)
