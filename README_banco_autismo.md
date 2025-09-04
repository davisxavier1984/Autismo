# Banco de Dados de Autismo - IBGE

Sistema completo com banco SQLite e interface Streamlit para análise de dados de autismo por município.

## 📋 Arquivos do Sistema

- `criar_banco_simples.py` - Script para criar e popular o banco SQLite
- `app_autismo_db.py` - Interface Streamlit com seletores e tabela pivot  
- `autismo.db` - Banco de dados SQLite (gerado automaticamente)
- `requirements.txt` - Dependências do projeto
- `testar_banco.py` - Script para testar o banco (opcional)

## 🚀 Como Usar

### 1. Instalar Dependências
```bash
pip install -r requirements.txt
```

### 2. Criar o Banco de Dados
```bash
python criar_banco_simples.py
```
Este script irá:
- Ler dados de `dados_autismo_consolidados.csv`
- Filtrar dados de "População diagnosticada com autismo" 
- Agrupar faixas etárias (0-14 anos, 15-19 anos, 20+ anos)
- Criar banco `autismo.db` com dados estruturados

### 3. Executar o Streamlit
```bash
streamlit run app_autismo_db.py
```

## 📊 Funcionalidades da Interface

### Seletores
- **UF**: Lista todas as UFs disponíveis
- **Município**: Lista filtrada pelos municípios da UF selecionada

### Visualização Principal
Tabela pivot no formato:
```
                    Total  Homens  Mulheres
faixa_etaria_agrupada            
0-14 anos             629     443       183
15-19 anos             82      56        26
20+ anos              425     169       258
```

### Recursos Adicionais
- ✅ Métricas resumo (totais por sexo/faixa etária)  
- ✅ Top 5 municípios por população com autismo
- ✅ Download dos dados (CSV bruto e tabela pivot)
- ✅ Informações detalhadas por faixa etária
- ✅ Cache otimizado para melhor performance

## 🗃️ Estrutura do Banco

### Tabela: `dados_autismo`
| Campo | Tipo | Descrição |
|-------|------|-----------|
| id | INTEGER | Chave primária |
| uf | TEXT | Unidade Federativa |
| municipio | TEXT | Nome do município |
| faixa_etaria_agrupada | TEXT | 0-14 anos, 15-19 anos, 20+ anos |
| sexo | TEXT | Total, Homens, Mulheres |
| valor | INTEGER | Quantidade de pessoas com autismo |
| ano | INTEGER | Ano de referência |

### Índices Criados
- `idx_uf_municipio` - Otimiza filtros por localização
- `idx_faixa_sexo` - Otimiza consultas de pivot
- `idx_ano` - Otimiza filtros temporais

## 📈 Dados Disponíveis

- **Fonte**: IBGE - Tabela 10145
- **Período**: 2024-2026 
- **UFs**: PE (2026), RN (2024)
- **Municípios**: 349 municípios únicos
- **Total Registros**: 3.168 registros estruturados

## 🔧 Testes

Para testar o banco:
```bash
python testar_banco.py
```

Mostra estrutura, estatísticas e exemplo de consulta.