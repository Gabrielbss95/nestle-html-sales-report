# Relatório de Vendas 2014–2017 (Power BI para HTML)

Dashboard HTML e pipeline de tratamento para os dados de vendas do teste de Power BI (Nestlé · DOT Team). Os indicadores seguem o enunciado do teste: receita, custo, lucro bruto, GP%, média de vendas por dia, market share e medidas de tempo.

## O que tem aqui

| Pasta | Conteúdo |
|---|---|
| `src/etl_vendas.py` | ETL em Python (pandas): carga, limpeza, modelo e medidas base |
| `src/build_html.py` + `src/template.html` | Gera o relatório HTML autocontido |
| `sql/transformacoes.sql` | Mesmas transformações em T-SQL (**não executado/testado**) |
| `report/Relatorio_Vendas.html` | Relatório final, gerado por `build_html.py` (não versionado) |
| `vendor/chart.umd.js` | Opcional: Chart.js 4.4.1 (MIT). Se existir, é embutido e o HTML funciona offline; senão o HTML carrega do CDN |
| `data/raw/` | Coloque aqui os arquivos de origem (não versionados) |
| `data/processed/` | Saída do ETL (não versionada) |

## Como reproduzir

```bash
pip install -r requirements.txt
# copie para data/raw/: sales_2014..2017.csv, Product.csv, Categories.xlsx,
# SubCategories.xlsx, SalesRep.xlsx, Geography.xlsx
python src/etl_vendas.py data/raw data/processed
python src/build_html.py          # gera report/Relatorio_Vendas.html
```

A carga das vendas lê todo arquivo `*sales_*.csv` da pasta; um novo arquivo anual entra automaticamente e remover um arquivo não gera erro.

## Tratamentos aplicados

1. **Product**: 2 linhas duplicadas removidas (ProductID 7 e 10). Sem isso o join com vendas duplica linhas (54.530 → 64.396) e a receita infla ~16,4%.
2. **IDs**: função `clean_id` remove o prefixo `ID - ` de `SalesRepID` e `CategoryKey` (tolera `ID -1`).
3. **Data**: texto `d.M.yyyy` convertido para data.
4. **Location**: dividida em `Country` e `City`; `GeoKey = País|Cidade`, validada contra `Geography`.
5. **Medidas**: Receita = `Units × RetailPrice`; Custo = `Units × StandardCost`; Lucro = Receita − Custo.

Validação: GP% da Alemanha em 2017 = **68,95%** (hint do enunciado).

## Pontos de atenção nos dados

- Produtos `#3` e `#9` têm o mesmo nome e cor (Magnum Green) com preços diferentes. Mantidos separados.
- 2017 tem vendas em 365 dias; 2014–2016 em ~255–262. Afeta comparações anuais e média por dia.
- GP% é ~68,9% em todos os recortes (custo padrão ≈ 31% do preço).
- Os arquivos não informam moeda.

## Principais resultados

- Receita total 126,01 M; 2017 = 38,97 M (+36,1% vs 2016).
- Crescimento de 2017 vem de República Tcheca (+137%) e Dinamarca (+141%); Alemanha +2,2%.
- Frankfurt + Berlin = 59% da receita.

## Próximos passos

- Equivalente em Power Query (M) e medidas DAX (YTD, YTD LY, MAT, MTD, MS%).
- Validar o SQL em um banco.

## Dados

Os dados de origem vêm de um teste de Power BI e não estão incluídos no repositório. Adicione-os em `data/raw/` para reproduzir.
