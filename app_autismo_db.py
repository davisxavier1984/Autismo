import streamlit as st
import sqlite3
import pandas as pd
import os

def conectar_banco():
    """Conecta ao banco SQLite de dados de autismo"""
    if not os.path.exists('autismo.db'):
        st.error("❌ Banco de dados não encontrado! Execute primeiro o script 'criar_banco_simples.py'")
        st.info("💡 Execute: `python criar_banco_simples.py`")
        st.stop()
    
    return sqlite3.connect('autismo.db')

@st.cache_data
def carregar_ufs():
    """Carrega lista de UFs disponíveis"""
    conn = conectar_banco()
    df = pd.read_sql_query("SELECT DISTINCT uf FROM dados_autismo ORDER BY uf", conn)
    conn.close()
    return df['uf'].tolist()

@st.cache_data
def carregar_municipios(uf_selecionada):
    """Carrega municípios de uma UF específica"""
    conn = conectar_banco()
    df = pd.read_sql_query(
        "SELECT DISTINCT municipio FROM dados_autismo WHERE uf = ? ORDER BY municipio", 
        conn, 
        params=[uf_selecionada]
    )
    conn.close()
    return df['municipio'].tolist()

@st.cache_data
def carregar_dados_municipio(uf, municipio):
    """Carrega dados de autismo para um município específico"""
    conn = conectar_banco()
    
    query = """
    SELECT faixa_etaria_agrupada, sexo, valor, ano
    FROM dados_autismo 
    WHERE uf = ? AND municipio = ?
    ORDER BY ano DESC, faixa_etaria_agrupada, sexo
    """
    
    df = pd.read_sql_query(query, conn, params=[uf, municipio])
    conn.close()
    return df

def criar_tabela_pivot(df_dados):
    """Cria tabela pivot no formato solicitado"""
    if df_dados.empty:
        return None
    
    # Usar dados do ano mais recente
    ano_mais_recente = df_dados['ano'].max()
    df_ano = df_dados[df_dados['ano'] == ano_mais_recente].copy()
    
    if df_ano.empty:
        return None
    
    # Criar pivot table
    pivot = df_ano.pivot_table(
        index='faixa_etaria_agrupada',
        columns='sexo', 
        values='valor',
        aggfunc='sum',
        fill_value=0
    )
    
    # Reordenar colunas se existirem
    colunas_ordem = ['Total', 'Homens', 'Mulheres']
    colunas_disponiveis = [col for col in colunas_ordem if col in pivot.columns]
    if colunas_disponiveis:
        pivot = pivot[colunas_disponiveis]
    
    # Reordenar linhas
    faixas_ordem = ['0-14 anos', '15-19 anos', '20+ anos']
    faixas_disponiveis = [faixa for faixa in faixas_ordem if faixa in pivot.index]
    if faixas_disponiveis:
        pivot = pivot.reindex(faixas_disponiveis)
    
    return pivot, ano_mais_recente

@st.cache_data
def obter_estatisticas_gerais():
    """Obtém estatísticas gerais do banco"""
    conn = conectar_banco()
    
    stats = {}
    
    # Total de registros
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM dados_autismo")
    stats['total_registros'] = cursor.fetchone()[0]
    
    # Total UFs
    cursor.execute("SELECT COUNT(DISTINCT uf) FROM dados_autismo")
    stats['total_ufs'] = cursor.fetchone()[0]
    
    # Total municípios  
    cursor.execute("SELECT COUNT(DISTINCT municipio) FROM dados_autismo")
    stats['total_municipios'] = cursor.fetchone()[0]
    
    # Anos disponíveis
    cursor.execute("SELECT MIN(ano), MAX(ano) FROM dados_autismo")
    ano_min, ano_max = cursor.fetchone()
    stats['anos'] = f"{ano_min}-{ano_max}"
    
    # Top 5 municípios por população com autismo
    cursor.execute("""
        SELECT uf, municipio, SUM(valor) as total
        FROM dados_autismo 
        WHERE sexo = 'Total' AND faixa_etaria_agrupada != 'Total'
        GROUP BY uf, municipio
        ORDER BY total DESC
        LIMIT 5
    """)
    
    top_municipios = cursor.fetchall()
    stats['top_municipios'] = [(f"{mun} ({uf})", total) for uf, mun, total in top_municipios]
    
    conn.close()
    return stats

def main():
    st.set_page_config(
        page_title="Banco de Dados - Autismo",
        page_icon="🧠",
        layout="wide"
    )
    
    st.title("🧠 Banco de Dados de Autismo - IBGE")
    
    # Verificar se banco existe
    if not os.path.exists('autismo.db'):
        st.error("❌ **Banco de dados não encontrado!**")
        st.markdown("Execute: `python criar_banco_simples.py`")
        st.stop()
    
    # Seletores na área principal
    col1, col2 = st.columns(2)
    
    with col1:
        ufs_disponiveis = carregar_ufs()
        if not ufs_disponiveis:
            st.error("Nenhuma UF encontrada no banco de dados!")
            st.stop()
            
        uf_selecionada = st.selectbox(
            "Selecione a UF:",
            options=ufs_disponiveis,
            index=0
        )
    
    with col2:
        municipios_disponiveis = carregar_municipios(uf_selecionada)
        if not municipios_disponiveis:
            st.error(f"Nenhum município encontrado para {uf_selecionada}")
            st.stop()
        
        municipio_selecionado = st.selectbox(
            "Selecione o Município:",
            options=municipios_disponiveis,
            index=0
        )
    
    # Título da seleção
    st.subheader(f"{municipio_selecionado} ({uf_selecionada})")
    
    # Carregar dados do município
    dados_municipio = carregar_dados_municipio(uf_selecionada, municipio_selecionado)
    
    if dados_municipio.empty:
        st.warning(f"⚠️ Nenhum dado encontrado para {municipio_selecionado} ({uf_selecionada})")
        st.stop()
    
    # Criar tabela pivot
    resultado_pivot = criar_tabela_pivot(dados_municipio)
    
    if resultado_pivot is None:
        st.warning("⚠️ Não foi possível criar a tabela pivot com os dados disponíveis")
        st.stop()
    
    pivot_table, ano_referencia = resultado_pivot
    
    # Exibir tabela pivot
    styled_table = pivot_table.style.format("{:,.0f}").set_table_styles([
        {'selector': 'th', 'props': [('background-color', '#f0f2f6'), ('font-weight', 'bold')]},
        {'selector': 'td', 'props': [('text-align', 'right')]},
        {'selector': 'th.row_heading', 'props': [('text-align', 'left')]}
    ])
    
    st.dataframe(styled_table, use_container_width=True)
    
    # Preparar dados Excel com tabela pivot
    from io import BytesIO
    import openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment
    
    # Criar arquivo Excel em memória
    output = BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        # Aba com tabela pivot formatada
        pivot_table.to_excel(writer, sheet_name='Dados Autismo', index=True)
        
        # Acessar a planilha para formatação
        worksheet = writer.sheets['Dados Autismo']
        
        # Formatação do cabeçalho
        header_fill = PatternFill(start_color='366092', end_color='366092', fill_type='solid')
        header_font = Font(color='FFFFFF', bold=True)
        
        # Aplicar formatação ao cabeçalho
        for cell in worksheet[1]:
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal='center')
        
        for cell in worksheet['A']:
            if cell.row > 1:  # Pular cabeçalho
                cell.font = Font(bold=True)
                cell.alignment = Alignment(horizontal='left')
        
        # Formatação dos números
        for row in worksheet.iter_rows(min_row=2, min_col=2):
            for cell in row:
                if cell.value and isinstance(cell.value, (int, float)):
                    cell.number_format = '#,##0'
                    cell.alignment = Alignment(horizontal='right')
        
        # Ajustar largura das colunas
        for column in worksheet.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    max_length = max(max_length, len(str(cell.value or "")))
                except:
                    pass
            worksheet.column_dimensions[column_letter].width = min(max_length + 2, 30)
    
    excel_data = output.getvalue()
    
    st.download_button(
        label="📊 Download Excel",
        data=excel_data,
        file_name=f"autismo_{municipio_selecionado}_{uf_selecionada}_{ano_referencia}.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

if __name__ == "__main__":
    main()