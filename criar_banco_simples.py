import sqlite3
import pandas as pd
import os

def agrupar_faixas_etarias(faixa_original):
    """
    Agrupa as faixas etárias em 3 grupos:
    - 0-14 anos: '0 a 4 anos', '5 a 9 anos', '10 a 14 anos'
    - 15-19 anos: '15 a 19 anos'
    - 20+ anos: todas as demais faixas
    """
    if pd.isna(faixa_original):
        return None
    
    faixa_str = str(faixa_original).lower()
    
    if faixa_original == 'Total':
        return 'Total'
    elif any(x in faixa_str for x in ['0 a 4', '5 a 9', '10 a 14']):
        return '0-14 anos'
    elif '15 a 19' in faixa_str:
        return '15-19 anos'
    else:
        return '20+ anos'

def criar_banco_autismo():
    """
    Cria banco SQLite com dados de autismo estruturados
    """
    print("=== Criando Banco de Dados de Autismo ===\n")
    
    # 1. Verificar se arquivo CSV existe
    arquivo_csv = 'dados_autismo_consolidados.csv'
    if not os.path.exists(arquivo_csv):
        print(f"ERRO: Arquivo {arquivo_csv} não encontrado!")
        return
    
    print(f"1. Carregando dados de {arquivo_csv}...")
    df = pd.read_csv(arquivo_csv)
    print(f"   Total de registros carregados: {len(df):,}")
    
    # 2. Filtrar apenas dados de autismo em municípios
    print("\n2. Filtrando dados relevantes...")
    df_filtrado = df[
        (df['variavel'] == 'População diagnosticada com autismo') &
        (df['tipo_localidade'] == 'Município') &
        (df['municipio'].notna())
    ].copy()
    
    print(f"   Registros após filtro: {len(df_filtrado):,}")
    print(f"   UFs disponíveis: {', '.join(sorted(df_filtrado['uf'].unique()))}")
    print(f"   Municípios únicos: {df_filtrado['municipio'].nunique()}")
    
    # 3. Agrupar faixas etárias
    print("\n3. Agrupando faixas etárias...")
    df_filtrado['faixa_etaria_agrupada'] = df_filtrado['faixa_etaria'].apply(agrupar_faixas_etarias)
    
    # Remover registros com faixa Total (vamos calcular depois)
    df_agrupado = df_filtrado[df_filtrado['faixa_etaria_agrupada'] != 'Total'].copy()
    
    # Agrupar e somar valores por município, faixa agrupada e sexo
    df_final = df_agrupado.groupby([
        'uf', 'municipio', 'faixa_etaria_agrupada', 'sexo', 'ano'
    ], as_index=False).agg({
        'valor': 'sum'
    })
    
    print(f"   Registros finais após agrupamento: {len(df_final):,}")
    print(f"   Faixas etárias agrupadas: {', '.join(sorted(df_final['faixa_etaria_agrupada'].unique()))}")
    
    # 4. Criar banco SQLite
    print("\n4. Criando banco SQLite...")
    nome_banco = 'autismo.db'
    
    # Remover banco existente se houver
    if os.path.exists(nome_banco):
        os.remove(nome_banco)
        print(f"   Banco existente removido: {nome_banco}")
    
    # Conectar ao banco
    conn = sqlite3.connect(nome_banco)
    cursor = conn.cursor()
    
    # Criar tabela
    cursor.execute('''
        CREATE TABLE dados_autismo (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            uf TEXT NOT NULL,
            municipio TEXT NOT NULL,
            faixa_etaria_agrupada TEXT NOT NULL,
            sexo TEXT NOT NULL,
            valor INTEGER,
            ano INTEGER NOT NULL,
            UNIQUE(uf, municipio, faixa_etaria_agrupada, sexo, ano)
        )
    ''')
    
    # Criar índices para otimizar consultas
    cursor.execute('CREATE INDEX idx_uf_municipio ON dados_autismo(uf, municipio)')
    cursor.execute('CREATE INDEX idx_faixa_sexo ON dados_autismo(faixa_etaria_agrupada, sexo)')
    cursor.execute('CREATE INDEX idx_ano ON dados_autismo(ano)')
    
    print("   Tabela e índices criados com sucesso!")
    
    # 5. Inserir dados no banco
    print("\n5. Inserindo dados no banco...")
    
    # Preparar dados para inserção
    dados_para_inserir = []
    for _, row in df_final.iterrows():
        dados_para_inserir.append((
            row['uf'],
            row['municipio'], 
            row['faixa_etaria_agrupada'],
            row['sexo'],
            int(row['valor']) if pd.notna(row['valor']) else 0,
            row['ano']
        ))
    
    # Inserir dados
    cursor.executemany('''
        INSERT OR REPLACE INTO dados_autismo 
        (uf, municipio, faixa_etaria_agrupada, sexo, valor, ano)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', dados_para_inserir)
    
    conn.commit()
    print(f"   {len(dados_para_inserir):,} registros inseridos com sucesso!")
    
    # 6. Verificar dados inseridos
    print("\n6. Verificando dados inseridos...")
    
    cursor.execute('SELECT COUNT(*) FROM dados_autismo')
    total_registros = cursor.fetchone()[0]
    
    cursor.execute('SELECT COUNT(DISTINCT uf) FROM dados_autismo')
    total_ufs = cursor.fetchone()[0]
    
    cursor.execute('SELECT COUNT(DISTINCT municipio) FROM dados_autismo')
    total_municipios = cursor.fetchone()[0]
    
    cursor.execute('SELECT DISTINCT ano FROM dados_autismo ORDER BY ano')
    anos = [str(row[0]) for row in cursor.fetchall()]
    
    print(f"   OK Total de registros: {total_registros:,}")
    print(f"   OK UFs: {total_ufs}")
    print(f"   OK Municipios: {total_municipios:,}")
    print(f"   OK Anos: {', '.join(anos)}")
    
    # 7. Exemplo de consulta
    print("\n7. Exemplo de consulta - Primeiro município:")
    cursor.execute('''
        SELECT uf, municipio, faixa_etaria_agrupada, sexo, valor
        FROM dados_autismo 
        WHERE uf = (SELECT uf FROM dados_autismo LIMIT 1)
        AND municipio = (SELECT municipio FROM dados_autismo LIMIT 1)
        ORDER BY faixa_etaria_agrupada, sexo
    ''')
    
    exemplo = cursor.fetchall()
    if exemplo:
        print(f"   Município: {exemplo[0][1]} ({exemplo[0][0]})")
        for uf, municipio, faixa, sexo, valor in exemplo:
            print(f"   {faixa:12} | {sexo:8} | {valor:6}")
    
    conn.close()
    
    print(f"\n=== SUCESSO ===")
    print(f"Banco criado: {nome_banco}")
    print(f"Tabela: dados_autismo")
    print(f"Pronto para usar com Streamlit!")
    
    return nome_banco

if __name__ == "__main__":
    criar_banco_autismo()