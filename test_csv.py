from pathlib import Path
import pandas as pd
from analytics import clean, metrics, monthly, cohorts
raw = pd.read_csv(Path(__file__).with_name('DataVision_test.csv'))
df, report = clean(raw)
assert report == {'raw':14,'clean':9,'removed':5,'unknown':1,'outliers':2}
assert metrics(df) == {'revenue':1130.0,'orders':8,'average':141.25,'customers':4,'repeat':75.0}
assert monthly(df).revenue.tolist() == [40,50,1040]
assert monthly(df).cumulative.tolist() == [40,90,1130]
c = cohorts(df)
assert c.loc['2024-01'].tolist() == [100,50,50]
assert c.loc['2024-02',1] == 100
assert pd.isna(c.loc['2024-02',2])
print('Контрольний CSV: усі 7 перевірок пройдено.')
