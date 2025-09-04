import pandas as pd
import numpy as np
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Border, Side, Alignment
from openpyxl.utils.dataframe import dataframe_to_rows
import os

def agrupar_faixas_etarias(df):
    """
    Agrupa as faixas etárias originais em 3 grupos:
    - 0-14 anos: '0 a 4 anos', '5 a 9 anos', '10 a 14 anos'
    - 15-19 anos: '15 a 19 anos' 
    - 20+ anos: todas as demais faixas
    """
    
    # Criar uma cópia dos dados para não modificar o original
    df_agrupado = df.copy()
    
    # Mapear as faixas etárias para os grupos
    mapeamento_faixas = {}
    
    for faixa in df['faixa_etaria'].unique():
        if pd.isna(faixa):
            continue
            
        faixa_str = str(faixa).lower()
        
        if faixa == 'Total':
            mapeamento_faixas[faixa] = 'Total'
        elif any(x in faixa_str for x in ['0 a 4', '5 a 9', '10 a 14']):
            mapeamento_faixas[faixa] = '0-14 anos'
        elif '15 a 19' in faixa_str:
            mapeamento_faixas[faixa] = '15-19 anos'
        else:
            # Todas as outras faixas vão para 20+
            mapeamento_faixas[faixa] = '20+ anos'
    
    # Aplicar o mapeamento
    df_agrupado['faixa_etaria_agrupada'] = df_agrupado['faixa_etaria'].map(mapeamento_faixas)
    
    # Agrupar e somar os valores por faixa etária agrupada
    colunas_agrupamento = [
        'ano', 'uf', 'municipio', 'tipo_localidade', 
        'variavel', 'unidade', 'sexo', 'faixa_etaria_agrupada'
    ]
    
    df_resultado = df_agrupado.groupby(colunas_agrupamento, as_index=False).agg({
        'valor': 'sum'
    })
    
    return df_resultado

def obter_municipios_disponiveis():
    """
    Lista dos municípios solicitados que estão disponíveis nos dados
    """
    municipios_pe = [
        'Catende', 'Ribeirão', 'Gameleira', 'Água Preta', 'Bom Conselho', 
        'Nazaré da Mata', 'Águas Belas', 'Manari', 'Machados', 'Aracoiaba', 'Ipojuca'
    ]
    
    municipios_rn = ['Touros']
    
    return {
        'PE': municipios_pe,
        'RN': municipios_rn
    }

def filtrar_dados_municipios(df):
    """
    Filtra os dados apenas para os municípios solicitados e população residente
    """
    municipios_alvo = obter_municipios_disponiveis()
    
    # Criar condição de filtro
    condicao_municipios = (
        ((df['uf'] == 'PE') & (df['municipio'].isin(municipios_alvo['PE']))) |
        ((df['uf'] == 'RN') & (df['municipio'].isin(municipios_alvo['RN'])))
    )
    
    # Filtrar apenas população diagnosticada com autismo e municípios alvo
    df_filtrado = df[
        condicao_municipios & 
        (df['variavel'] == 'População diagnosticada com autismo') &
        (df['tipo_localidade'] == 'Município')
    ].copy()
    
    return df_filtrado

def criar_tabela_por_municipio(df_agrupado, uf, municipio):
    """
    Cria tabela pivot para um município específico
    """
    # Filtrar dados do município
    df_municipio = df_agrupado[
        (df_agrupado['uf'] == uf) & 
        (df_agrupado['municipio'] == municipio) &
        (df_agrupado['faixa_etaria_agrupada'] != 'Total')
    ].copy()
    
    if df_municipio.empty:
        return None
    
    # Criar tabela pivot
    tabela_pivot = df_municipio.pivot_table(
        index='faixa_etaria_agrupada',
        columns='sexo',
        values='valor',
        aggfunc='sum',
        fill_value=0
    )
    
    # Reordenar colunas e índices
    colunas_ordem = ['Total', 'Homens', 'Mulheres']
    colunas_disponiveis = [col for col in colunas_ordem if col in tabela_pivot.columns]
    tabela_pivot = tabela_pivot[colunas_disponiveis]
    
    # Reordenar linhas por faixa etária
    faixas_ordem = ['0-14 anos', '15-19 anos', '20+ anos']
    faixas_disponiveis = [faixa for faixa in faixas_ordem if faixa in tabela_pivot.index]
    tabela_pivot = tabela_pivot.reindex(faixas_disponiveis)
    
    return tabela_pivot

def criar_tabela_consolidada(df_agrupado):
    """
    Cria tabela consolidada com todos os municípios
    """
    municipios_alvo = obter_municipios_disponiveis()
    
    # Filtrar apenas dados não-totais
    df_consolidado = df_agrupado[
        df_agrupado['faixa_etaria_agrupada'] != 'Total'
    ].copy()
    
    # Criar identificador único para cada município
    df_consolidado['municipio_uf'] = df_consolidado['municipio'] + ' (' + df_consolidado['uf'] + ')'
    
    # Criar tabela pivot
    tabela_consolidada = df_consolidado.pivot_table(
        index=['municipio_uf', 'faixa_etaria_agrupada'],
        columns='sexo',
        values='valor',
        aggfunc='sum',
        fill_value=0
    )
    
    # Reordenar colunas
    colunas_ordem = ['Total', 'Homens', 'Mulheres']
    colunas_disponiveis = [col for col in colunas_ordem if col in tabela_consolidada.columns]
    tabela_consolidada = tabela_consolidada[colunas_disponiveis]
    
    return tabela_consolidada

def formatar_planilha_excel(ws, tabela, titulo):
    """
    Aplica formatação à planilha Excel
    """
    # Estilo do cabeçalho
    header_font = Font(bold=True, color="FFFFFF")
    header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
    header_border = Border(
        left=Side(style="thin"),
        right=Side(style="thin"),
        top=Side(style="thin"),
        bottom=Side(style="thin")
    )
    
    # Estilo dos dados
    data_border = Border(
        left=Side(style="thin"),
        right=Side(style="thin"),
        top=Side(style="thin"),
        bottom=Side(style="thin")
    )
    
    # Adicionar título
    ws.cell(row=1, column=1, value=titulo)
    ws.cell(row=1, column=1).font = Font(bold=True, size=14)
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=len(tabela.columns) + 1)
    
    # Adicionar dados da tabela
    for r_idx, row in enumerate(dataframe_to_rows(tabela, index=True, header=True), start=3):
        for c_idx, value in enumerate(row, start=1):
            cell = ws.cell(row=r_idx, column=c_idx, value=value)
            cell.border = data_border
            
            # Aplicar formatação ao cabeçalho
            if r_idx == 3:  # Linha do cabeçalho
                cell.font = header_font
                cell.fill = header_fill
                cell.alignment = Alignment(horizontal="center")
            
            # Formatação de números
            elif isinstance(value, (int, float)) and not pd.isna(value):
                cell.number_format = '#,##0'
                cell.alignment = Alignment(horizontal="right")
    
    # Ajustar largura das colunas
    for column in ws.columns:
        max_length = 0
        column_letter = None
        for cell in column:
            if hasattr(cell, 'column_letter'):
                column_letter = cell.column_letter
                try:
                    max_length = max(max_length, len(str(cell.value or "")))
                except:
                    pass
        if column_letter:
            ws.column_dimensions[column_letter].width = min(max_length + 2, 50)

def gerar_relatorio_completo():
    """
    Função principal que gera todas as tabelas
    """
    print("=== Gerador de Tabelas de Autismo por Município ===\n")
    
    # 1. Carregar dados
    print("1. Carregando dados...")
    try:
        df = pd.read_csv('dados_autismo_consolidados.csv')
        print(f"   OK Dados carregados: {len(df)} registros")
    except FileNotFoundError:
        print("   ERRO: Arquivo 'dados_autismo_consolidados.csv' não encontrado")
        return
    
    # 2. Filtrar dados para municípios alvo
    print("\n2. Filtrando dados para municípios específicos...")
    df_filtrado = filtrar_dados_municipios(df)
    print(f"   OK Dados filtrados: {len(df_filtrado)} registros")
    
    # 3. Agrupar faixas etárias
    print("\n3. Agrupando faixas etárias...")
    df_agrupado = agrupar_faixas_etarias(df_filtrado)
    print(f"   OK Dados agrupados: {len(df_agrupado)} registros")
    
    # 4. Gerar tabelas individuais por município
    print("\n4. Gerando tabelas por município...")
    municipios_alvo = obter_municipios_disponiveis()
    
    # Criar arquivo Excel com múltiplas abas
    wb = Workbook()
    wb.remove(wb.active)  # Remove a aba padrão
    
    # Contador de municípios processados
    municipios_processados = 0
    
    # Processar municípios do PE
    for municipio in municipios_alvo['PE']:
        tabela = criar_tabela_por_municipio(df_agrupado, 'PE', municipio)
        if tabela is not None:
            ws = wb.create_sheet(title=f"{municipio} (PE)")
            titulo = f"Pessoas com Autismo por Faixa Etária e Sexo - {municipio} (PE)"
            formatar_planilha_excel(ws, tabela, titulo)
            municipios_processados += 1
            print(f"   OK {municipio} (PE)")
    
    # Processar municípios do RN
    for municipio in municipios_alvo['RN']:
        tabela = criar_tabela_por_municipio(df_agrupado, 'RN', municipio)
        if tabela is not None:
            ws = wb.create_sheet(title=f"{municipio} (RN)")
            titulo = f"Pessoas com Autismo por Faixa Etária e Sexo - {municipio} (RN)"
            formatar_planilha_excel(ws, tabela, titulo)
            municipios_processados += 1
            print(f"   OK {municipio} (RN)")
    
    # 5. Criar tabela consolidada
    print(f"\n5. Criando tabela consolidada...")
    tabela_consolidada = criar_tabela_consolidada(df_agrupado)
    
    ws_consolidada = wb.create_sheet(title="Consolidado", index=0)
    titulo_consolidado = "Pessoas com Autismo por Faixa Etária e Sexo - Todos os Municípios"
    formatar_planilha_excel(ws_consolidada, tabela_consolidada, titulo_consolidado)
    print("   OK Tabela consolidada criada")
    
    # 6. Salvar arquivo Excel
    import datetime
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    nome_arquivo = f"tabelas_autismo_municipios_{timestamp}.xlsx"
    wb.save(nome_arquivo)
    print(f"\nSUCESSO: Relatório gerado com sucesso!")
    print(f"   Arquivo: {nome_arquivo}")
    print(f"   Municipios processados: {municipios_processados}")
    print(f"   Total de abas: {len(wb.sheetnames)}")
    
    # 7. Mostrar resumo dos dados
    print(f"\n=== Resumo dos Dados ===")
    print(f"Estados: {', '.join(df_agrupado['uf'].unique())}")
    print(f"Municípios: {', '.join(sorted(df_agrupado['municipio'].unique()))}")
    print(f"Faixas etárias agrupadas: {', '.join(sorted(df_agrupado['faixa_etaria_agrupada'].unique()))}")
    
    return nome_arquivo

if __name__ == "__main__":
    arquivo_gerado = gerar_relatorio_completo()
    
    if arquivo_gerado:
        print(f"\nProcesso concluído! Arquivo '{arquivo_gerado}' está pronto para uso.")