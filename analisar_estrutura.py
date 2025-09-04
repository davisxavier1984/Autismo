import pandas as pd
import openpyxl

def analisar_estrutura_excel(caminho_arquivo):
    """Analisa a estrutura detalhada do arquivo Excel"""
    print(f"\n=== Análise de {caminho_arquivo} ===")
    
    # Abrir o workbook para informações básicas
    wb = openpyxl.load_workbook(caminho_arquivo)
    print(f"Planilhas disponíveis: {wb.sheetnames}")
    
    for sheet_name in wb.sheetnames:
        sheet = wb[sheet_name]
        print(f"\nPlanilha '{sheet_name}':")
        print(f"  Dimensões: {sheet.max_row} linhas x {sheet.max_column} colunas")
        
        # Mostrar algumas células da primeira linha e coluna para entender estrutura
        print("  Primeiras células da linha 1:")
        for col in range(1, min(6, sheet.max_column + 1)):
            cell_value = sheet.cell(row=1, column=col).value
            print(f"    Col {col}: {cell_value}")
        
        print("  Primeiras células da coluna 1:")
        for row in range(1, min(11, sheet.max_row + 1)):
            cell_value = sheet.cell(row=row, column=1).value
            print(f"    Row {row}: {cell_value}")
    
    # Usar pandas para ver dados estruturados
    print("\n=== Análise com Pandas ===")
    
    # Ler planilha principal (assumindo que é a primeira)
    try:
        df = pd.read_excel(caminho_arquivo, sheet_name=0)
        print(f"\nDataFrame shape: {df.shape}")
        print(f"Colunas: {list(df.columns[:10])}...")  # Mostrar apenas primeiras 10 colunas
        
        print("\nPrimeiras 5 linhas:")
        print(df.head())
        
        # Verificar valores únicos na primeira coluna (provavelmente UF/Município)
        primeira_coluna = df.iloc[:, 0].dropna().unique()[:10]
        print(f"\nPrimeiros valores únicos da primeira coluna: {primeira_coluna}")
        
    except Exception as e:
        print(f"Erro ao ler com pandas: {e}")
        
        # Tentar com diferentes parâmetros
        try:
            df = pd.read_excel(caminho_arquivo, sheet_name=0, header=None)
            print(f"\nDataFrame sem header - Shape: {df.shape}")
            print("\nPrimeiras 5 linhas (sem header):")
            print(df.head())
        except Exception as e2:
            print(f"Erro mesmo sem header: {e2}")

# Analisar ambos os arquivos
arquivos = [
    "tabela10145_MUN_26.xlsx",
    "tabela10145_MUN_24.xlsx"
]

for arquivo in arquivos:
    try:
        analisar_estrutura_excel(arquivo)
    except Exception as e:
        print(f"Erro ao processar {arquivo}: {e}")