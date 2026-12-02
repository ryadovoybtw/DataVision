import sqlite3
import pandas as pd
import numpy as np

COLUMNS = ['InvoiceNo','StockCode','Description','Quantity','InvoiceDate','UnitPrice','CustomerID','Country']

def clean(raw):
    missing = set(COLUMNS) - set(raw.columns)
    if missing:
        raise ValueError('Відсутні стовпці: ' + ', '.join(sorted(missing)))
    df = raw[COLUMNS].copy()
    df['InvoiceDate'] = pd.to_datetime(df['InvoiceDate'], errors='coerce', format='mixed') if int(pd.__version__.split('.')[0]) >= 2 else pd.to_datetime(df['InvoiceDate'], errors='coerce')
    for col in ['Quantity','UnitPrice']:
        df[col] = pd.to_numeric(df[col], errors='coerce').replace([np.inf,-np.inf], np.nan)
    df['Description'] = df['Description'].fillna('Без назви')
    df['CustomerID'] = df['CustomerID'].astype('string')
    df = df.dropna(subset=['InvoiceNo','StockCode','InvoiceDate','Quantity','UnitPrice','Country'])
    df['InvoiceNo'] = df['InvoiceNo'].astype(str)
    df['StockCode'] = df['StockCode'].astype(str)
    df = df.drop_duplicates()
    df = df[(df.Quantity > 0) & (df.UnitPrice > 0) & ~df.InvoiceNo.str.upper().str.startswith('C')].copy()
    df['Revenue'] = df.Quantity * df.UnitPrice
    q1,q3 = df.Revenue.quantile([.25,.75])
    df['Outlier'] = df.Revenue > q3 + 1.5*(q3-q1)
    return df, {'raw':len(raw),'clean':len(df),'removed':len(raw)-len(df),'unknown':int(df.CustomerID.isna().sum()),'outliers':int(df.Outlier.sum())}

SQL = '''WITH monthly AS (
 SELECT substr(InvoiceDate,1,7) AS month, SUM(Revenue) AS revenue,
 COUNT(DISTINCT InvoiceNo) AS orders FROM sales GROUP BY month
) SELECT month, revenue, orders,
 SUM(revenue) OVER (ORDER BY month ROWS UNBOUNDED PRECEDING) AS cumulative,
 LAG(revenue) OVER (ORDER BY month) AS previous
 FROM monthly ORDER BY month'''

def monthly(df):
    with sqlite3.connect(':memory:') as con:
        df.to_sql('sales',con,index=False,if_exists='replace')
        return pd.read_sql_query(SQL,con)

def metrics(df):
    orders = df.InvoiceNo.nunique()
    clients = df.dropna(subset=['CustomerID']).groupby('CustomerID').InvoiceNo.nunique()
    return {'revenue':float(df.Revenue.sum()),'orders':int(orders),'average':float(df.Revenue.sum()/orders) if orders else 0,'customers':len(clients),'repeat':float((clients>1).mean()*100) if len(clients) else 0}

def cohorts(df):
    x = df.dropna(subset=['CustomerID']).copy()
    if x.empty: return pd.DataFrame()
    x['month'] = x.InvoiceDate.dt.to_period('M')
    x['cohort'] = x.groupby('CustomerID')['month'].transform('min')
    x['age'] = (x.month.dt.year-x.cohort.dt.year)*12+x.month.dt.month-x.cohort.dt.month
    counts = x.groupby(['cohort','age']).CustomerID.nunique().unstack()
    result = counts.div(counts[0],axis=0)*100
    last = x.month.max()
    result = result.reindex(columns=range((last.year-x.cohort.min().year)*12+last.month-x.cohort.min().month+1))
    for c in result.index:
        for age in result.columns:
            if c+int(age)<=last and pd.isna(result.loc[c,age]): result.loc[c,age]=0
    result.index = result.index.astype(str)
    return result
