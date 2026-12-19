"""Gera report/Relatorio_Vendas.html (autocontido) a partir de data/processed/fato_vendas_tratado.csv.
Uso (na raiz do repo): python src/build_html.py"""
import json, pathlib
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parent.parent
m = pd.read_csv(ROOT/'data/processed/fato_vendas_tratado.csv', parse_dates=['Date'])
m['PName'] = m.ProductName + ' ' + m.Color + ' (#' + m.ProductID.astype(str) + ')'
cities = sorted(m.City.unique())
ctry = {c: m[m.City == c].Country.iloc[0] for c in cities}
prods = m[['ProductID','PName','SubCategory','Category']].drop_duplicates().sort_values('ProductID')
reps = sorted(m['Sales Rep Name'].unique())
ci = {c:i for i,c in enumerate(cities)}; pi = {p:i for i,p in enumerate(prods.ProductID)}; ri = {r:i for i,r in enumerate(reps)}
g = m.groupby(['Date','City','ProductID','Sales Rep Name']).agg(rev=('TotalRevenue','sum'), cost=('TotalCost','sum'), u=('Units','sum')).reset_index()
base = pd.Timestamp('2014-01-01')
rows = [[int((d-base).days), ci[c], pi[p], ri[rp], round(a,2), round(b,2), int(u)]
        for d,c,p,rp,a,b,u in g[['Date','City','ProductID','Sales Rep Name','rev','cost','u']].itertuples(index=False)]
data = dict(cities=cities, countries=[ctry[c] for c in cities], prods=prods[['PName','SubCategory','Category']].values.tolist(), reps=reps, rows=rows)
html = (ROOT/'src/template.html').read_text(encoding='utf-8')
vendor = ROOT/'vendor/chart.umd.js'   # opcional: se existir, embute o Chart.js (HTML funciona offline)
if vendor.exists():
    chart = '<script>' + vendor.read_text(encoding='utf-8') + '</script>'
else:
    chart = '<script src="https://cdnjs.cloudflare.com/ajax/libs/Chart.js/4.4.1/chart.umd.min.js"></script>'
html = html.replace('<script>/*CHARTJS*/</script>', chart)
html = html.replace('/*DATA*/null', json.dumps(data, separators=(',',':')))
out = ROOT/'report/Relatorio_Vendas.html'; out.parent.mkdir(exist_ok=True); out.write_text(html, encoding='utf-8'); print('ok', out, len(rows), 'linhas agregadas')
