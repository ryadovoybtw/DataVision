import random
from pathlib import Path
import pandas as pd
r=random.Random(26)
rows=[]
products=[('A','Чашка',5.5),('B','Свічка',3.2),('C','Блокнот',4.0),('D','Подарункова коробка',7.8)]
for month in range(1,7):
    for j in range(30+month*5):
        customer=r.randint(1,40+month*10)
        country='United Kingdom' if customer%3 else 'France'
        date=f'2011-{month:02}-{r.randint(1,28):02} 12:00:00'
        for code,name,price in r.sample(products,r.randint(1,3)):
            rows.append([f'{month:02}{j:04}',code,name,r.randint(1,8),date,price,customer,country])
rows += [rows[0].copy(),['C001','A','Чашка',-2,'2011-06-12 12:00:00',5.5,1,'France'],['X001','B','Свічка',3,'2011-06-12 12:00:00',3.2,None,'France']]
pd.DataFrame(rows,columns=['InvoiceNo','StockCode','Description','Quantity','InvoiceDate','UnitPrice','CustomerID','Country']).to_csv(Path(__file__).with_name('demo.csv'),index=False)
