import pandas as pd
import openpyxl

def analisar_cabecalho_detalhado(caminho_arquivo):
    """Analisa o cabeçalho e estrutura hierárquica dos dados"""
    print(f"\n=== Análise detalhada de cabeçalho - {caminho_arquivo} ===")
    
    # Usar openpyxl para ver exatamente o que está em cada célula
    wb = openpyxl.load_workbook(caminho_arquivo)
    sheet = wb['Tabela']
    
    print("=== Primeiras 6 linhas completas ===")
    for row in range(1, 7):
        print(f"\nLinha {row}:")
        for col in range(1, min(21, sheet.max_column + 1)):  # Primeiras 20 colunas
            cell_value = sheet.cell(row=row, column=col).value
            if cell_value is not None:
                print(f"  Col {col}: {cell_value}")
    
    print("\n=== Análise de estrutura hierárquica ===")
    # Vamos tentar ler com diferentes skip_rows para encontrar os cabeçalhos corretos
    
    for skip_rows in [0, 1, 2, 3, 4, 5, 6]:
        try:
            df = pd.read_excel(caminho_arquivo, sheet_name='Tabela', skiprows=skip_rows, nrows=5)
            print(f"\nCom skiprows={skip_rows}:")
            print(f"Shape: {df.shape}")
            print(f"Colunas: {list(df.columns[:10])}")
            print(f"Primeira linha de dados: {df.iloc[0].dropna().to_dict() if not df.empty else 'Vazio'}")
            
            # Verificar se temos dados de municípios
            primeira_coluna = df.iloc[:, 0].dropna()
            if not primeira_coluna.empty:
                print(f"Primeiros valores da primeira coluna: {primeira_coluna.tolist()}")
                
        except Exception as e:
            print(f"Erro com skiprows={skip_rows}: {e}")

# Analisar arquivo de 2026 primeiro (mais linhas)
analisar_cabecalho_detalhado("tabela10145_MUN_26.xlsx")