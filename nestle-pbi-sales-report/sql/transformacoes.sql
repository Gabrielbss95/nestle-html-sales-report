-- T-SQL equivalente ao ETL (staging: stg_sales, stg_product, stg_subcategory, stg_salesrep, stg_geography, stg_category)
-- 2.3 Função escalar: remove "ID - " (tolera "ID -1", "ID - 2")
CREATE FUNCTION dbo.fnCleanID (@v NVARCHAR(20)) RETURNS INT AS
BEGIN
  RETURN TRY_CAST(LTRIM(RTRIM(STUFF(@v, 1, CHARINDEX('-', @v), ''))) AS INT);  -- usa o 1º hífen
END;
GO
-- Dimensões com PK única
CREATE VIEW dbo.dimProduct AS            -- remove duplicados exatos (IDs 7 e 10)
SELECT DISTINCT ProductID,[Sub Category Key] AS SubCategoryKey,Color,ProductName,RetailPrice,StandardCost FROM dbo.stg_product;
GO
CREATE VIEW dbo.dimSubCategory AS
SELECT SubCategoryKey, dbo.fnCleanID(CategoryKey) AS CategoryKey, [SubCategory Name] AS SubCategory FROM dbo.stg_subcategory;
GO
CREATE VIEW dbo.dimSalesRep AS
SELECT dbo.fnCleanID(SalesRepID) AS SalesRepID, [Sales Rep Name] AS SalesRepName FROM dbo.stg_salesrep;
GO
CREATE VIEW dbo.dimGeography AS         -- 2.2 GeoKey
SELECT Country, Town AS City, CONCAT(Country,'|',Town) AS GeoKey FROM dbo.stg_geography;
GO
-- Fato: unifica anos (UNION ALL; para novo ano, carregar em stg_sales), split de Location, data d.M.yyyy
CREATE VIEW dbo.factSales AS
SELECT s.fSalesPrimaryKey, s.ProductID, s.SalesRepID,
       LEFT(s.Location, CHARINDEX(';',s.Location)-1)  AS Country,
       SUBSTRING(s.Location, CHARINDEX(';',s.Location)+1, 100) AS City,
       CONCAT(LEFT(s.Location, CHARINDEX(';',s.Location)-1),'|',SUBSTRING(s.Location,CHARINDEX(';',s.Location)+1,100)) AS GeoKey,
       DATEFROMPARTS(PARSENAME(s.[Date],1), PARSENAME(s.[Date],2), PARSENAME(s.[Date],3)) AS SaleDate,  -- 'd.M.yyyy'
       s.Units,
       s.Units*p.RetailPrice   AS TotalRevenue,   -- 3.1
       s.Units*p.StandardCost  AS TotalCost,      -- 3.2
       s.Units*(p.RetailPrice-p.StandardCost) AS GrossProfit  -- 3.3
FROM dbo.stg_sales s JOIN dbo.dimProduct p ON p.ProductID = s.ProductID;
GO
-- 3.4 GP% por país/cidade/produto e 3.5 média de vendas por dia (dias com venda)
SELECT Country, City, SUM(GrossProfit)/SUM(TotalRevenue) AS GPPct,
       SUM(TotalRevenue)/COUNT(DISTINCT SaleDate) AS AvgSalesPerDay
FROM dbo.factSales GROUP BY Country, City;
-- 3.6 MS% por país (ano 2017)
SELECT Country, SUM(TotalRevenue)/SUM(SUM(TotalRevenue)) OVER () AS MSPct
FROM dbo.factSales WHERE YEAR(SaleDate)=2017 GROUP BY Country;
