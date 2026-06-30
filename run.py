import os
import sys
import subprocess

def check_and_install_dependencies():
    required_packages = ["fastapi", "uvicorn", "pandas", "numpy"]
    missing_packages = []
    
    for pkg in required_packages:
        try:
            __import__(pkg)
        except ImportError:
            missing_packages.append(pkg)
            
    if missing_packages:
        print(f"Instalando dependências ausentes: {', '.join(missing_packages)}...")
        try:
            subprocess.run([sys.executable, "-m", "pip", "install", *missing_packages], check=True)
            print("Dependências instaladas com sucesso!")
        except Exception as e:
            print(f"Erro ao instalar dependências: {e}")
            print(f"Por favor, instale manualmente: pip install {' '.join(required_packages)}")
            sys.exit(1)

def run():
    print("=" * 70)
    print(" ECOSSISTEMA TECNOLÓGICO DO PARANÁ (JUCEPAR/IPARDES) - DASHBOARD ")
    print("=" * 70)

    # 1. Instala dependências se necessário
    check_and_install_dependencies()

    # 2. Verifica se a base de dados existe. Se não, executa a geração de dados.
    if not os.path.exists("empresas_tecnologia_parana.csv"):
        print("Base de dados 'empresas_tecnologia_parana.csv' não encontrada.")
        print("Executando pipeline de simulação de dados públicos (gerar_dados.py)...")
        try:
            subprocess.run([sys.executable, "gerar_dados.py"], check=True)
        except Exception as e:
            print(f"Erro ao gerar a base de dados: {e}")
            sys.exit(1)
    else:
        print("Base de dados 'empresas_tecnologia_parana.csv' carregada com sucesso.")

    # 3. Inicia o servidor web uvicorn com FastAPI
    print("\nIniciando o servidor do Dashboard...")
    print("O painel estará disponível no endereço abaixo:")
    print("-->  http://127.0.0.1:8080  <--")
    print("Pressione Ctrl+C no terminal para encerrar o servidor.")
    print("-" * 70)

    try:
        import uvicorn
        uvicorn.run("app:app", host="127.0.0.1", port=8080, reload=False)
    except KeyboardInterrupt:
        print("\nServidor finalizado pelo usuário. Até logo!")
    except Exception as e:
        print(f"\nOcorreu um erro ao rodar o servidor: {e}")

if __name__ == "__main__":
    run()
