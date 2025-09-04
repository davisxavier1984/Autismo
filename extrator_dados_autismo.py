import pandas as pd
import numpy as np
import os

def extrair_dados_autismo(caminho_arquivo, ano=None):
    """
    Extrai e estrutura dados de população e autismo de arquivos Excel do IBGE
    
    Estrutura identificada:
    - Linha 1: Título da tabela
    - Linha 2: "Unidade da Federação e Município" | "Variável x Ano x Sexo x Grupo de idade"
    - Linha 3: [vazio] | "População residente (Pessoas)" | "População diagnosticada..." | "Percentual..."
    - Linha 4: [vazio] | "2022" (ano)
    - Linha 5: [vazio] | "Total" | "Homens" | "Mulheres" (por cada variável)
    - Linha 6: [vazio] | Faixas etárias (Total, 0-4, 5-9, etc.)
    - Linha 7+: Dados dos estados/municípios
    """
    
    print(f"Processando arquivo: {caminho_arquivo}")
    
    # 1. Ler dados pulando as linhas de cabeçalho
    df_raw = pd.read_excel(caminho_arquivo, sheet_name='Tabela', skiprows=6)
    
    # 2. Identificar colunas e sua estrutura
    # A primeira coluna contém UF/Município, as demais são dados organizados por:
    # População residente: colunas 1-66 (Total, Homens, Mulheres com faixas etárias)
    # População com autismo: colunas 67-132
    # Percentuais: colunas 133-198
    
    # 3. Definir faixas etárias (baseado na análise)
    faixas_etarias = [
        'Total', '0 a 4 anos', '5 a 9 anos', '10 a 14 anos', '15 a 19 anos',
        '20 a 24 anos', '25 a 29 anos', '30 a 34 anos', '35 a 39 anos', 
        '40 a 44 anos', '45 a 49 anos', '50 a 54 anos', '55 a 59 anos',
        '60 a 64 anos', '65 a 69 anos', '70 a 74 anos', '75 a 79 anos',
        '80 a 84 anos', '85 a 89 anos', '90 a 94 anos', '95 a 99 anos',
        '100 anos ou mais'
    ]
    
    # 4. Estruturar os dados
    dados_estruturados = []
    
    # Obter nomes das colunas do DataFrame
    colunas = df_raw.columns.tolist()
    nome_coluna_uf_municipio = colunas[0]
    
    for index, row in df_raw.iterrows():
        uf_municipio = row[nome_coluna_uf_municipio]
        
        # Pular linhas vazias
        if pd.isna(uf_municipio):
            continue
        
        # Identificar se é UF ou Município
        is_uf = not ('(' in str(uf_municipio) and ')' in str(uf_municipio))
        
        if is_uf:
            uf = uf_municipio
            municipio = None
        else:
            # Extrair município e UF do formato "Município (UF)"
            municipio = uf_municipio.split(' (')[0]
            uf_sigla = uf_municipio.split('(')[-1].replace(')', '')
        
        # Processar cada tipo de variável (População, Autismo, Percentual)
        col_idx = 1  # Começar na segunda coluna (primeira é UF/Município)
        
        # 1. População residente
        for sexo_idx, sexo in enumerate(['Total', 'Homens', 'Mulheres']):
            for faixa_idx, faixa_etaria in enumerate(faixas_etarias):
                if col_idx < len(colunas):
                    valor = row[colunas[col_idx]]
                    
                    # Converter valor para numérico (tratar '-', 'X', etc.)
                    valor_num = converter_valor_numerico(valor)
                    
                    dados_estruturados.append({
                        'arquivo_origem': os.path.basename(caminho_arquivo),
                        'ano': ano or extrair_ano_do_nome(caminho_arquivo),
                        'uf': uf if is_uf else uf_sigla,
                        'municipio': municipio,
                        'tipo_localidade': 'UF' if is_uf else 'Município',
                        'variavel': 'População residente',
                        'unidade': 'Pessoas',
                        'sexo': sexo,
                        'faixa_etaria': faixa_etaria,
                        'valor': valor_num,
                        'valor_original': valor
                    })
                    
                    col_idx += 1
        
        # 2. População diagnosticada com autismo
        for sexo_idx, sexo in enumerate(['Total', 'Homens', 'Mulheres']):
            for faixa_idx, faixa_etaria in enumerate(faixas_etarias):
                if col_idx < len(colunas):
                    valor = row[colunas[col_idx]]
                    valor_num = converter_valor_numerico(valor)
                    
                    dados_estruturados.append({
                        'arquivo_origem': os.path.basename(caminho_arquivo),
                        'ano': ano or extrair_ano_do_nome(caminho_arquivo),
                        'uf': uf if is_uf else uf_sigla,
                        'municipio': municipio,
                        'tipo_localidade': 'UF' if is_uf else 'Município',
                        'variavel': 'População diagnosticada com autismo',
                        'unidade': 'Pessoas',
                        'sexo': sexo,
                        'faixa_etaria': faixa_etaria,
                        'valor': valor_num,
                        'valor_original': valor
                    })
                    
                    col_idx += 1
        
        # 3. Percentuais
        for sexo_idx, sexo in enumerate(['Total', 'Homens', 'Mulheres']):
            for faixa_idx, faixa_etaria in enumerate(faixas_etarias):
                if col_idx < len(colunas):
                    valor = row[colunas[col_idx]]
                    valor_num = converter_valor_numerico(valor)
                    
                    dados_estruturados.append({
                        'arquivo_origem': os.path.basename(caminho_arquivo),
                        'ano': ano or extrair_ano_do_nome(caminho_arquivo),
                        'uf': uf if is_uf else uf_sigla,
                        'municipio': municipio,
                        'tipo_localidade': 'UF' if is_uf else 'Município',
                        'variavel': 'Percentual da população diagnosticada com autismo',
                        'unidade': '%',
                        'sexo': sexo,
                        'faixa_etaria': faixa_etaria,
                        'valor': valor_num,
                        'valor_original': valor
                    })
                    
                    col_idx += 1
    
    return pd.DataFrame(dados_estruturados)

def converter_valor_numerico(valor):
    """Converte valores do Excel para numérico, tratando casos especiais"""
    if pd.isna(valor):
        return None
    
    if isinstance(valor, (int, float)):
        return float(valor) if not np.isnan(valor) else None
    
    valor_str = str(valor).strip()
    
    # Tratar casos especiais do IBGE
    if valor_str in ['-', 'X', '...', 'x']:
        return None
    
    # Tentar converter para float
    try:
        return float(valor_str.replace(',', '.'))
    except (ValueError, AttributeError):
        return None

def extrair_ano_do_nome(nome_arquivo):
    """Extrai o ano do nome do arquivo (ex: tabela10145_MUN_26.xlsx -> 2026)"""
    import re
    match = re.search(r'_(\d{2})\.xlsx$', nome_arquivo)
    if match:
        ano_curto = int(match.group(1))
        # Assumir 20XX para anos de 00-50, 19XX para 51-99
        return 2000 + ano_curto if ano_curto <= 50 else 1900 + ano_curto
    return None

def processar_ambos_arquivos():
    """Processa ambos os arquivos Excel e combina os resultados"""
    
    arquivos = [
        ('tabela10145_MUN_26.xlsx', 2026),
        ('tabela10145_MUN_24.xlsx', 2024)
    ]
    
    dados_combinados = []
    
    for arquivo, ano in arquivos:
        if os.path.exists(arquivo):
            print(f"\\n=== Processando {arquivo} (Ano: {ano}) ===")
            df = extrair_dados_autismo(arquivo, ano)
            dados_combinados.append(df)
            print(f"Extraídos {len(df)} registros de {arquivo}")
        else:
            print(f"AVISO: Arquivo {arquivo} não encontrado")
    
    if dados_combinados:
        df_final = pd.concat(dados_combinados, ignore_index=True)
        
        # Salvar resultado
        nome_saida = 'dados_autismo_consolidados.csv'
        df_final.to_csv(nome_saida, index=False, encoding='utf-8-sig')
        print(f"\\n=== Dados salvos em {nome_saida} ===")
        print(f"Total de registros: {len(df_final)}")
        
        # Salvar também em Excel
        nome_saida_excel = 'dados_autismo_consolidados.xlsx'
        df_final.to_excel(nome_saida_excel, index=False)
        print(f"Dados salvos também em {nome_saida_excel}")
        
        # Mostrar resumo
        print("\\n=== Resumo dos dados ===")
        print(f"Anos: {sorted(df_final['ano'].unique())}")
        print(f"UFs: {len(df_final['uf'].unique())} únicas")
        print(f"Municípios: {len(df_final[df_final['tipo_localidade']=='Município']['municipio'].unique())} únicos")
        print(f"Variáveis: {df_final['variavel'].unique()}")
        
        return df_final
    else:
        print("Nenhum arquivo foi processado com sucesso!")
        return None

if __name__ == "__main__":
    # Executar processamento
    resultado = processar_ambos_arquivos()