import streamlit as st
import pandas as pd
import numpy as np

@st.cache_data
def load_data():
    """Carrega os dados de autismo consolidados."""
    try:
        df = pd.read_csv('dados_autismo_consolidados.csv')
        return df
    except FileNotFoundError:
        st.error("Arquivo 'dados_autismo_consolidados.csv' não encontrado. Verifique se está no diretório correto.")
        return pd.DataFrame()

def main():
    st.set_page_config(
        page_title="Dados de Autismo - IBGE",
        page_icon="📊",
        layout="wide"
    )
    
    st.title("📊 Análise de Dados sobre Autismo - IBGE")
    st.markdown("**Dados extraídos das tabelas do IBGE sobre população diagnosticada com autismo**")
    
    # Carregamento dos dados
    df = load_data()
    
    if df.empty:
        st.stop()
    
    # Informações gerais
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total de Registros", f"{len(df):,}")
    with col2:
        st.metric("UFs", df['uf'].nunique())
    with col3:
        st.metric("Municípios", df['municipio'].nunique())
    with col4:
        st.metric("Anos", f"{df['ano'].min()}-{df['ano'].max()}")
    
    # Seção para geração de tabelas demográficas específicas
    st.markdown("---")
    st.subheader("📋 Tabelas Demográficas por Faixa Etária")
    st.markdown("**Gerar tabelas com agrupamento de faixas etárias (0-14, 15-19, 20+) para municípios específicos**")
    
    col1, col2 = st.columns([3, 1])
    with col1:
        st.markdown("**Municípios incluídos:**")
        st.markdown("- **PE (2026):** Catende, Ribeirão, Gameleira, Água Preta, Bom Conselho, Nazaré da Mata, Águas Belas, Manari, Machados, Aracoiaba, Ipojuca")
        st.markdown("- **RN (2024):** Touros")
    
    with col2:
        if st.button("🔄 Gerar Tabelas", type="primary"):
            with st.spinner("Gerando tabelas demográficas..."):
                try:
                    import subprocess
                    result = subprocess.run(
                        ["python", "gerador_tabelas_demograficas.py"],
                        cwd=".",
                        capture_output=True,
                        text=True,
                        encoding='utf-8'
                    )
                    
                    if result.returncode == 0:
                        st.success("✅ Tabelas geradas com sucesso!")
                        # Oferecer download do arquivo
                        with open("tabelas_demograficas_municipios.xlsx", "rb") as file:
                            st.download_button(
                                label="📥 Baixar Tabelas Excel",
                                data=file.read(),
                                file_name="tabelas_demograficas_municipios.xlsx",
                                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                            )
                    else:
                        st.error(f"❌ Erro ao gerar tabelas: {result.stderr}")
                        
                except Exception as e:
                    st.error(f"❌ Erro ao executar geração: {str(e)}")
    
    # Sidebar para filtros
    st.sidebar.header("🎯 Filtros")
    
    # Filtro de UF
    ufs_disponveis = sorted(df['uf'].unique())
    uf_selecionada = st.sidebar.selectbox(
        "Selecione a UF:",
        options=ufs_disponveis,
        index=0
    )
    
    # Filtrar dados por UF
    df_uf = df[df['uf'] == uf_selecionada].copy()
    
    # Filtro de Município
    municipios_disponiveis = ['Todos'] + sorted([m for m in df_uf['municipio'].unique() if pd.notna(m)])
    municipio_selecionado = st.sidebar.selectbox(
        "Selecione o Município:",
        options=municipios_disponiveis,
        index=0
    )
    
    # Aplicar filtro de município
    if municipio_selecionado != 'Todos':
        df_filtrado = df_uf[df_uf['municipio'] == municipio_selecionado].copy()
    else:
        df_filtrado = df_uf.copy()
    
    # Filtros de Faixa Etária (3 seletores independentes)
    st.sidebar.markdown("---")
    st.sidebar.subheader("👥 Filtros de Faixa Etária")
    st.sidebar.markdown("*Selecione até 3 faixas etárias diferentes:*")
    
    faixas_disponiveis = sorted(df['faixa_etaria'].unique())
    
    # Seletor 1
    faixa_1 = st.sidebar.multiselect(
        "Faixa Etária 1:",
        options=faixas_disponiveis,
        default=[],
        key="faixa_1"
    )
    
    # Seletor 2
    faixa_2 = st.sidebar.multiselect(
        "Faixa Etária 2:",
        options=faixas_disponiveis,
        default=[],
        key="faixa_2"
    )
    
    # Seletor 3
    faixa_3 = st.sidebar.multiselect(
        "Faixa Etária 3:",
        options=faixas_disponiveis,
        default=[],
        key="faixa_3"
    )
    
    # Combinar todas as faixas selecionadas
    faixas_selecionadas = list(set(faixa_1 + faixa_2 + faixa_3))
    
    # Aplicar filtro de faixa etária se alguma foi selecionada
    if faixas_selecionadas:
        df_final = df_filtrado[df_filtrado['faixa_etaria'].isin(faixas_selecionadas)].copy()
    else:
        df_final = df_filtrado.copy()
    
    # Área principal - exibição dos dados
    st.markdown("---")
    
    # Informações dos filtros aplicados
    col1, col2 = st.columns([2, 1])
    with col1:
        st.subheader(f"📍 {uf_selecionada} - {municipio_selecionado}")
        if faixas_selecionadas:
            st.write(f"**Faixas etárias selecionadas:** {', '.join(faixas_selecionadas)}")
    
    with col2:
        st.metric("Registros Filtrados", f"{len(df_final):,}")
    
    # Dataframe principal
    if len(df_final) > 0:
        st.subheader("📋 Dados Filtrados")
        
        # Reorganizar colunas para melhor visualização
        colunas_ordenadas = [
            'ano', 'uf', 'municipio', 'tipo_localidade', 
            'variavel', 'sexo', 'faixa_etaria', 'valor', 
            'unidade', 'valor_original', 'arquivo_origem'
        ]
        
        df_exibicao = df_final[colunas_ordenadas].copy()
        
        # Formatação dos valores
        df_exibicao['valor'] = df_exibicao['valor'].apply(
            lambda x: f"{x:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.') 
            if pd.notna(x) else 'N/A'
        )
        
        # Exibir dataframe
        st.dataframe(
            df_exibicao,
            use_container_width=True,
            height=400
        )
        
        # Opção de download
        csv_data = df_final.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="📥 Download dos dados filtrados (CSV)",
            data=csv_data,
            file_name=f"autismo_dados_{uf_selecionada}_{municipio_selecionado}.csv",
            mime="text/csv"
        )
        
        # Estatísticas adicionais
        if len(df_final) > 0:
            st.markdown("---")
            st.subheader("📊 Resumo dos Dados")
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                variaveis_count = df_final['variavel'].value_counts()
                st.write("**Por Variável:**")
                for var, count in variaveis_count.items():
                    st.write(f"• {var}: {count}")
            
            with col2:
                sexo_count = df_final['sexo'].value_counts()
                st.write("**Por Sexo:**")
                for sexo, count in sexo_count.items():
                    st.write(f"• {sexo}: {count}")
            
            with col3:
                if len(faixas_selecionadas) > 0:
                    st.write("**Faixas Etárias:**")
                    for faixa in sorted(faixas_selecionadas):
                        count = len(df_final[df_final['faixa_etaria'] == faixa])
                        st.write(f"• {faixa}: {count}")
    
    else:
        st.warning("⚠️ Nenhum dado encontrado com os filtros selecionados.")
        st.info("💡 Tente ajustar os filtros para visualizar os dados.")
    
    # Rodapé com informações
    st.markdown("---")
    st.markdown("""
    **ℹ️ Informações sobre os dados:**
    - **Fonte**: IBGE - Tabela 10145
    - **Período**: 2024-2026
    - **Cobertura**: Pernambuco (2026) e Rio Grande do Norte (2024)
    - **Variáveis**: População residente, População diagnosticada com autismo, Percentuais
    """)

if __name__ == "__main__":
    main()