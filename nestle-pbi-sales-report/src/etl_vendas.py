"""ETL - Nestlé PBI Test. Uso: python etl_vendas.py <pasta_dados> <pasta_saida>
Replica em pandas o que seria feito no Power Query (M)."""
import sys, re, glob, os, json
import pandas as pd

src, dst = sys.argv[1], sys.argv[2]
os.makedirs(dst, exist_ok=True)

# 2.3 - função escalar que remove o prefixo "ID - " (tolera "ID -1", "ID - 2", "ID-3")
def clean_id(v):
    if pd.isna(v): return None
    return int(re.sub(r"^\s*ID\s*-\s*", "", str(v)).strip())

def find(pattern):
    # casa o nome exato do arquivo (aceita prefixo de upload "hash-"), evitando "Categories" casar "SubCategories"
    return [f for f in glob.glob(os.path.join(src, "*")) if re.search(rf"(^|-){re.escape(pattern)}$", os.path.basename(f))][0]

# 1.1 - Dimensões (PK única)
prod = pd.read_csv(find("Product.csv"))
n0 = len(prod)
prod = prod.drop_duplicates()                       # IDs 7 e 10 duplicados (linhas idênticas)
assert prod.ProductID.is_unique, "ProductID ainda duplicado"
print(f"Product: {n0} -> {len(prod)} linhas")

cat = pd.read_excel(find("Categories.xlsx"))
sub = pd.read_excel(find("SubCategories.xlsx"))
sub["CategoryKey"] = sub["CategoryKey"].map(clean_id)
rep = pd.read_excel(find("SalesRep.xlsx"))
rep["SalesRepID"] = rep["SalesRepID"].map(clean_id)
geo = pd.read_excel(find("Geography.xlsx"))
for d, k in [(cat,"CategoryKey"),(sub,"SubCategoryKey"),(rep,"SalesRepID")]:
    assert d[k].is_unique, k
# 2.2 - GeoKey (Country|Town) único
geo["GeoKey"] = geo["Country"].str.strip() + "|" + geo["Town"].str.strip()
assert geo.GeoKey.is_unique

# 1.2 - Fato: todos os CSVs da pasta (novo arquivo anual entra automaticamente)
files = sorted(glob.glob(os.path.join(src, "*[Ss]ales_*.csv")))
sales = pd.concat([pd.read_csv(f) for f in files], ignore_index=True)
print("Arquivos de vendas:", [os.path.basename(f) for f in files], len(sales))

# 2.1 - Location -> Country / City ; Date texto d.M.yyyy -> date
sales[["Country","City"]] = sales["Location"].str.split(";", expand=True)
sales["Date"] = pd.to_datetime(sales["Date"], format="%d.%m.%Y")
sales["GeoKey"] = sales["Country"].str.strip() + "|" + sales["City"].str.strip()
assert sales.GeoKey.isin(geo.GeoKey).all()
assert sales.fSalesPrimaryKey.is_unique

# Modelo
m = (sales.merge(prod, on="ProductID", validate="m:1")
          .merge(sub.rename(columns={"SubCategory Name":"SubCategory"}), left_on="Sub Category Key", right_on="SubCategoryKey", validate="m:1")
          .merge(cat, on="CategoryKey", validate="m:1")
          .merge(rep, on="SalesRepID", validate="m:1"))
assert len(m) == len(sales)
# 3.1-3.3
m["TotalRevenue"] = m.Units * m.RetailPrice
m["TotalCost"] = m.Units * m.StandardCost
m["GrossProfit"] = m.TotalRevenue - m.TotalCost
m.to_csv(os.path.join(dst, "fato_vendas_tratado.csv"), index=False)

# Validação do hint do PDF: GP% Alemanha 2017 = 68,95%
g = m[(m.Country=="Germany") & (m.Date.dt.year==2017)]
print(f"GP% Alemanha 2017: {100*g.GrossProfit.sum()/g.TotalRevenue.sum():.2f}%")
