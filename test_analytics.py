import pandas as pd
from analytics import clean, monthly, metrics, cohorts, COLUMNS
raw=pd.DataFrame([['1','A','A',2,'2024-01-01',5,1,'UK'],['2','A','A',1,'2024-02-01',5,1,'UK'],['3','B','B',1,'2024-02-01',7,2,'UK'],['C4','A','A',-1,'2024-02-01',5,1,'UK']],columns=COLUMNS)
df,r=clean(raw)
assert r['clean']==3
assert metrics(df)['revenue']==22
assert metrics(df)['orders']==3
assert metrics(df)['repeat']==50
assert monthly(df).cumulative.tolist()==[10,22]
assert cohorts(df).loc['2024-01',1]==100
print('Усі 6 перевірок пройдено.')
