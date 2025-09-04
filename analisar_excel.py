import pandas as pd
import openpyxl
from openpyxl import load_workbook
import os
from datetime import datetime

def analisar_arquivo_excel(caminho_arquivo):
    """
    Analisa a estrutura completa de um arquivo Excel
    """
    print(f"\n{'='*60}")
    print(f"ANÁLISE DO ARQUIVO: {os.path.basename(caminho_arquivo)}")
    print(f"{'='*60}")
    
    try:
        # Carregar workbook com openpyxl para metadados
        wb = load_workbook(caminho_arquivo, data_only=True)
        
        # Informações gerais do arquivo
        print(f"\nINFORMACOES GERAIS:")
        print(f"   - Numero de planilhas: {len(wb.sheetnames)}")
        print(f"   - Nomes das planilhas: {wb.sheetnames}")
        
        # Analisar cada planilha
        for i, nome_planilha in enumerate(wb.sheetnames):
            print(f"\nPLANILHA {i+1}: '{nome_planilha}'")
            print(f"   {'-'*40}")
            
            try:
                # Carregar dados com pandas
                df = pd.read_excel(caminho_arquivo, sheet_name=nome_planilha)
                
                # Informações básicas
                print(f"   - Dimensoes: {df.shape[0]} linhas x {df.shape[1]} colunas")
                
                # Informações sobre colunas
                print(f"   - Colunas:")
                for j, coluna in enumerate(df.columns):
                    tipo_dados = str(df[coluna].dtype)
                    valores_nao_nulos = df[coluna].notna().sum()
                    valores_nulos = df[coluna].isna().sum()
                    
                    # Detectar tipo mais específico
                    if df[coluna].dtype == 'object':
                        # Verificar se são números como texto
                        try:
                            pd.to_numeric(df[coluna], errors='raise')
                            tipo_especifico = "números como texto"
                        except:
                            # Verificar se são datas como texto
                            try:
                                pd.to_datetime(df[coluna], errors='raise')
                                tipo_especifico = "datas como texto"
                            except:
                                tipo_especifico = "texto/string"
                    elif 'int' in tipo_dados:
                        tipo_especifico = "números inteiros"
                    elif 'float' in tipo_dados:
                        tipo_especifico = "números decimais"
                    elif 'datetime' in tipo_dados:
                        tipo_especifico = "datas"
                    else:
                        tipo_especifico = tipo_dados
                    
                    print(f"     [{j+1}] '{coluna}' -> {tipo_especifico}")
                    print(f"         Valores válidos: {valores_nao_nulos}, Valores nulos: {valores_nulos}")
                
                # Amostra dos dados (primeiras linhas)
                print(f"\n   - AMOSTRA DOS DADOS (5 primeiras linhas):")
                print("     " + "-"*50)
                for idx, row in df.head().iterrows():
                    print(f"     Linha {idx+1}: {dict(row)}")
                
                # Estatísticas para colunas numéricas
                colunas_numericas = df.select_dtypes(include=['int64', 'float64']).columns
                if len(colunas_numericas) > 0:
                    print(f"\n   - ESTATISTICAS NUMERICAS:")
                    for col in colunas_numericas:
                        print(f"     '{col}': min={df[col].min()}, max={df[col].max()}, média={df[col].mean():.2f}")
                
            except Exception as e:
                print(f"   ❌ Erro ao analisar planilha '{nome_planilha}': {str(e)}")
                
                # Tentar análise alternativa com openpyxl
                try:
                    ws = wb[nome_planilha]
                    print(f"   • Dimensões (openpyxl): {ws.max_row} linhas x {ws.max_column} colunas")
                    
                    # Ler cabeçalhos
                    if ws.max_row > 0:
                        cabecalhos = []
                        for col in range(1, min(ws.max_column + 1, 20)):  # Limitar a 20 colunas
                            valor = ws.cell(row=1, column=col).value
                            cabecalhos.append(str(valor) if valor is not None else f"Col{col}")
                        print(f"   • Cabeçalhos: {cabecalhos}")
                except Exception as e2:
                    print(f"   ❌ Erro na análise alternativa: {str(e2)}")
        
        wb.close()
        return True
        
    except Exception as e:
        print(f"❌ ERRO AO ANALISAR ARQUIVO: {str(e)}")
        return False

def comparar_arquivos(arquivo1, arquivo2):
    """
    Compara dois arquivos Excel
    """
    print(f"\n{'='*60}")
    print(f"COMPARAÇÃO ENTRE ARQUIVOS")
    print(f"{'='*60}")
    
    try:
        wb1 = load_workbook(arquivo1, data_only=True)
        wb2 = load_workbook(arquivo2, data_only=True)
        
        print(f"\n🔍 COMPARAÇÃO ESTRUTURAL:")
        print(f"   • {os.path.basename(arquivo1)}: {len(wb1.sheetnames)} planilhas")
        print(f"   • {os.path.basename(arquivo2)}: {len(wb2.sheetnames)} planilhas")
        
        # Comparar nomes das planilhas
        planilhas1 = set(wb1.sheetnames)
        planilhas2 = set(wb2.sheetnames)
        
        planilhas_comuns = planilhas1.intersection(planilhas2)
        planilhas_apenas1 = planilhas1 - planilhas2
        planilhas_apenas2 = planilhas2 - planilhas1
        
        print(f"\n   • Planilhas em comum: {list(planilhas_comuns) if planilhas_comuns else 'Nenhuma'}")
        print(f"   • Apenas em {os.path.basename(arquivo1)}: {list(planilhas_apenas1) if planilhas_apenas1 else 'Nenhuma'}")
        print(f"   • Apenas em {os.path.basename(arquivo2)}: {list(planilhas_apenas2) if planilhas_apenas2 else 'Nenhuma'}")
        
        # Comparar estrutura das planilhas comuns
        for planilha in planilhas_comuns:
            try:
                df1 = pd.read_excel(arquivo1, sheet_name=planilha)
                df2 = pd.read_excel(arquivo2, sheet_name=planilha)
                
                print(f"\n   📋 PLANILHA '{planilha}':")
                print(f"      • {os.path.basename(arquivo1)}: {df1.shape[0]} linhas x {df1.shape[1]} colunas")
                print(f"      • {os.path.basename(arquivo2)}: {df2.shape[0]} linhas x {df2.shape[1]} colunas")
                
                # Comparar colunas
                colunas1 = set(df1.columns)
                colunas2 = set(df2.columns)
                colunas_comuns = colunas1.intersection(colunas2)
                
                if colunas1 == colunas2:
                    print(f"      ✅ Estrutura de colunas idêntica ({len(colunas1)} colunas)")
                else:
                    print(f"      ⚠️ Estrutura de colunas diferente:")
                    print(f"         Comuns: {len(colunas_comuns)} colunas")
                    if colunas1 - colunas2:
                        print(f"         Apenas em arquivo 1: {list(colunas1 - colunas2)}")
                    if colunas2 - colunas1:
                        print(f"         Apenas em arquivo 2: {list(colunas2 - colunas1)}")
                        
            except Exception as e:
                print(f"      ❌ Erro ao comparar planilha '{planilha}': {str(e)}")
        
        wb1.close()
        wb2.close()
        
    except Exception as e:
        print(f"❌ ERRO NA COMPARAÇÃO: {str(e)}")

# Executar análise
if __name__ == "__main__":
    print("INICIANDO ANALISE DOS ARQUIVOS EXCEL")
    print(f"Data/Hora: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
    
    arquivo1 = "tabela10145_MUN_26.xlsx"
    arquivo2 = "tabela10145_MUN_24.xlsx"
    
    # Verificar se os arquivos existem
    if not os.path.exists(arquivo1):
        print(f"❌ Arquivo não encontrado: {arquivo1}")
    if not os.path.exists(arquivo2):
        print(f"❌ Arquivo não encontrado: {arquivo2}")
    
    # Analisar cada arquivo
    if os.path.exists(arquivo1):
        analisar_arquivo_excel(arquivo1)
    
    if os.path.exists(arquivo2):
        analisar_arquivo_excel(arquivo2)
    
    # Comparar arquivos
    if os.path.exists(arquivo1) and os.path.exists(arquivo2):
        comparar_arquivos(arquivo1, arquivo2)
    
    print(f"\n{'='*60}")
    print("✅ ANÁLISE CONCLUÍDA")
    print(f"{'='*60}")