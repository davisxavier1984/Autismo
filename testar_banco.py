import sqlite3
import pandas as pd

# Conectar ao banco
conn = sqlite3.connect('autismo.db')

# Verificar estrutura
print("=== Estrutura da tabela ===")
cursor = conn.cursor()
cursor.execute("PRAGMA table_info(dados_autismo)")
colunas = cursor.fetchall()
for coluna in colunas:
    print(f"  {coluna[1]} ({coluna[2]})")

# Estatísticas básicas
print("\n=== Estatísticas Básicas ===")
cursor.execute("SELECT COUNT(*) FROM dados_autismo")
print(f"Total registros: {cursor.fetchone()[0]:,}")

cursor.execute("SELECT COUNT(DISTINCT uf) FROM dados_autismo")
print(f"UFs: {cursor.fetchone()[0]}")

cursor.execute("SELECT COUNT(DISTINCT municipio) FROM dados_autismo")
print(f"Municípios: {cursor.fetchone()[0]:,}")

# Exemplo de consulta para um município
print("\n=== Exemplo: Primeiro município ===")
cursor.execute("""
    SELECT uf, municipio, faixa_etaria_agrupada, sexo, valor
    FROM dados_autismo 
    ORDER BY uf, municipio, faixa_etaria_agrupada, sexo
    LIMIT 9
""")

resultados = cursor.fetchall()
if resultados:
    municipio_exemplo = f"{resultados[0][1]} ({resultados[0][0]})"
    print(f"Município: {municipio_exemplo}")
    print("\nTabela Pivot simulada:")
    print("Faixa Etária        Total  Homens  Mulheres")
    print("-" * 45)
    
    # Agrupar por faixa etária
    faixas = {}
    for uf, municipio, faixa, sexo, valor in resultados:
        if faixa not in faixas:
            faixas[faixa] = {}
        faixas[faixa][sexo] = valor
    
    for faixa in sorted(faixas.keys()):
        total = faixas[faixa].get('Total', 0)
        homens = faixas[faixa].get('Homens', 0)  
        mulheres = faixas[faixa].get('Mulheres', 0)
        print(f"{faixa:15} {total:8} {homens:7} {mulheres:9}")

conn.close()
print("\n=== Teste concluído ===")