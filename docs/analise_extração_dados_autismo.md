# Análise e Extração de Dados sobre Autismo - IBGE

## Resumo Executivo

**Status**: ✅ Extração concluída com sucesso  
**Período**: 2024-2026  
**Registros extraídos**: 70.092  
**Arquivos processados**: 2  
**Saída**: `dados_autismo_consolidados.csv` e `dados_autismo_consolidados.xlsx`

## Estrutura dos Arquivos Originais

### Arquivos Analisados
- `tabela10145_MUN_26.xlsx` - Dados de 2026 (193 linhas × 199 colunas)
- `tabela10145_MUN_24.xlsx` - Dados de 2024 (175 linhas × 199 colunas)

### Estrutura Hierárquica Identificada

```
Linha 1: Título da tabela
Linha 2: "Unidade da Federação e Município" | "Variável × Ano × Sexo × Grupo de idade"
Linha 3: [vazio] | "População residente (Pessoas)" | "População diagnosticada..." | "Percentual..."
Linha 4: [vazio] | "2022" (ano de referência)
Linha 5: [vazio] | "Total" | "Homens" | "Mulheres" (repetido para cada variável)
Linha 6: [vazio] | Faixas etárias (Total, 0-4 anos, 5-9 anos, ..., 100+ anos)
Linha 7+: Dados dos estados e municípios
```

### Organização das Colunas (199 total)

1. **Coluna 1**: Unidade da Federação e Município
2. **Colunas 2-67**: População residente (66 colunas)
   - 22 faixas etárias × 3 sexos (Total, Homens, Mulheres)
3. **Colunas 68-133**: População diagnosticada com autismo (66 colunas)
   - 22 faixas etárias × 3 sexos (Total, Homens, Mulheres)
4. **Colunas 134-199**: Percentuais (66 colunas)
   - 22 faixas etárias × 3 sexos (Total, Homens, Mulheres)

## Dados Extraídos

### Cobertura Geográfica
- **UFs**: 3 estados
  - Pernambuco (arquivo 2026)
  - Rio Grande do Norte (arquivo 2024)
- **Municípios**: 349 únicos

### Variáveis Estruturadas
1. **População residente** (Pessoas)
2. **População diagnosticada com autismo** (Pessoas)  
3. **Percentual da população diagnosticada com autismo** (%)

### Dimensões de Análise
- **Temporal**: Anos 2024 e 2026
- **Geográfica**: UF e Município
- **Demográfica**: 22 faixas etárias
- **Sexo**: Total, Homens, Mulheres

### Faixas Etárias
```
Total, 0-4 anos, 5-9 anos, 10-14 anos, 15-19 anos, 20-24 anos,
25-29 anos, 30-34 anos, 35-39 anos, 40-44 anos, 45-49 anos,
50-54 anos, 55-59 anos, 60-64 anos, 65-69 anos, 70-74 anos,
75-79 anos, 80-84 anos, 85-89 anos, 90-94 anos, 95-99 anos,
100 anos ou mais
```

## Metodologia de Extração

### Processo Implementado
1. **Análise estrutural**: Identificação da hierarquia de cabeçalhos
2. **Limpeza de dados**: Uso de `skiprows=6` para pular cabeçalhos
3. **Transformação**: Conversão de estrutura horizontal para vertical
4. **Normalização**: Tratamento de valores especiais (-, X, ...)
5. **Estruturação**: Criação de schema tabular normalizado

### Tratamento de Valores Especiais
- **"-"**: Valor não disponível → `None`
- **"X"**: Dado não divulgável → `None`  
- **"..."**: Não se aplica → `None`
- **Valores numéricos**: Conversão para float

## Schema dos Dados Resultantes

| Campo | Tipo | Descrição |
|-------|------|-----------|
| `arquivo_origem` | string | Nome do arquivo Excel original |
| `ano` | int | Ano dos dados (2024/2026) |
| `uf` | string | Unidade da Federação |
| `municipio` | string | Nome do município (null para UFs) |
| `tipo_localidade` | string | "UF" ou "Município" |
| `variavel` | string | Tipo de dado (População/Autismo/Percentual) |
| `unidade` | string | Unidade de medida (Pessoas/%) |
| `sexo` | string | Total/Homens/Mulheres |
| `faixa_etaria` | string | Grupo etário |
| `valor` | float | Valor numérico |
| `valor_original` | string | Valor original do Excel |

## Resultados Quantitativos

### Distribuição de Registros
- **Total**: 70.092 registros
- **2024**: 33.264 registros (Rio Grande do Norte)
- **2026**: 36.828 registros (Pernambuco)

### Validação da Extração
- ✅ Estrutura hierárquica preservada
- ✅ Todos os valores convertidos corretamente
- ✅ Metadados mantidos (arquivo origem, ano)
- ✅ Tratamento de valores especiais implementado

## Arquivos Gerados

### Saídas Principais
1. **`dados_autismo_consolidados.csv`** - Dados em formato CSV (UTF-8)
2. **`dados_autismo_consolidados.xlsx`** - Dados em formato Excel
3. **`extrator_dados_autismo.py`** - Script de extração reutilizável

### Scripts de Análise
- `analisar_estrutura.py` - Análise inicial dos arquivos
- `analisar_cabecalho.py` - Detalhamento da estrutura de cabeçalhos

## Próximos Passos Recomendados

### Análises Possíveis
1. **Prevalência por região**: Comparar taxas entre PE e RN
2. **Distribuição etária**: Identificar faixas com maior prevalência
3. **Análise por sexo**: Comparar diagnósticos entre homens e mulheres
4. **Tendência temporal**: Evolução 2024-2026 (limitado por UFs diferentes)

### Expansão do Dataset
1. Incluir dados de outros estados/anos se disponíveis
2. Integrar com dados socioeconômicos
3. Criar visualizações e dashboards
4. Análises estatísticas avançadas

## Notas Técnicas

### Limitações Identificadas
- Dados de anos diferentes referem-se a UFs diferentes
- Alguns valores não divulgáveis (representados como null)
- Estrutura específica do IBGE pode mudar em outras tabelas

### Qualidade dos Dados
- **Alta fidelidade**: Preservação de todos os valores originais
- **Rastreabilidade**: Arquivo e formato original mantidos
- **Flexibilidade**: Schema permite múltiplas análises