import pandas as pd

# Carregar o arquivo Excel original
df = pd.read_excel('tabela10145_MUN_26.xlsx', sheet_name='Tabela', skiprows=6)

# Obter lista de municípios
municipios = df.iloc[:, 0].dropna().tolist()

# Municípios que estamos procurando
municipios_procurar = ['Catende', 'Nazaré da Mata', 'Manari', 'Machados']

print("=== Verificação de Municípios no Arquivo Original ===\n")

for municipio in municipios_procurar:
    matches = [mun for mun in municipios if municipio.lower() in mun.lower()]
    print(f"{municipio}:")
    if matches:
        for match in matches:
            print(f"  -> {match}")
    else:
        print("  -> NÃO ENCONTRADO")
    print()

# Verificar também no CSV processado
print("=== Verificação no CSV Processado ===\n")
try:
    df_csv = pd.read_csv('dados_autismo_consolidados.csv')
    municipios_csv = df_csv['municipio'].dropna().unique().tolist()
    
    for municipio in municipios_procurar:
        matches_csv = [mun for mun in municipios_csv if mun and municipio.lower() in mun.lower()]
        print(f"{municipio} no CSV:")
        if matches_csv:
            for match in matches_csv:
                print(f"  -> {match}")
        else:
            print("  -> NÃO ENCONTRADO")
        print()
            
except Exception as e:
    print(f"Erro ao ler CSV: {e}")

# Mostrar alguns exemplos de municípios do PE
print("=== Exemplos de Municípios PE no arquivo original ===")
pe_municipios = [mun for mun in municipios if '(PE)' in mun]
for i, mun in enumerate(pe_municipios[:20]):
    print(f"{i+1:2d}. {mun}")