from pathlib import Path
import pandas as pd
import streamlit as st
import plotly.express as px
from analytics import clean, monthly, metrics, cohorts

st.set_page_config(page_title='DataVision Analytics',layout='wide')
st.title('DataVision Analytics')
st.caption('Навчальний аналітичний дашборд інтернет-магазину')
file = st.sidebar.file_uploader('Завантажте Online Retail (CSV або XLSX)',type=['csv','xlsx'])
try:
    if file is None:
        raw = pd.read_csv(Path(__file__).with_name('demo.csv'))
        st.warning('Демонстраційні синтетичні дані. Завантажте реальний набір для дослідження.')
    elif file.name.lower().endswith('.xlsx'):
        raw = pd.read_excel(file)
    else:
        raw = pd.read_csv(file)
    df, report = clean(raw)
except Exception as e:
    st.error(str(e)); st.stop()
if df.empty:
    st.info('Немає коректних продажів.'); st.stop()
start,end = df.InvoiceDate.min().date(),df.InvoiceDate.max().date()
dates = st.sidebar.date_input('Період',(start,end),min_value=start,max_value=end)
countries = st.sidebar.multiselect('Країни',sorted(df.Country.unique()))
if not isinstance(dates, (tuple, list)) or len(dates)!=2:
    st.info('Оберіть початок і кінець періоду.')
    st.stop()
filtered = df[df.InvoiceDate.dt.date.between(*dates)]
if countries: filtered = filtered[filtered.Country.isin(countries)]
if filtered.empty: st.info('За вибраними фільтрами продажів немає.'); st.stop()
m = metrics(filtered)
for col,(label,value) in zip(st.columns(5), [('Виторг, GBP',f"{m['revenue']:,.2f}"),('Замовлення',m['orders']),('Середній чек, GBP',f"{m['average']:,.2f}"),('Відомі клієнти',m['customers']),('Повторні покупці',f"{m['repeat']:.1f}%")]): col.metric(label,value)
a,b,c = st.tabs(['Продажі','Когорти','Якість даних'])
with a:
    mo = monthly(filtered)
    st.plotly_chart(px.line(mo,x='month',y='revenue',markers=True,title='Місячний виторг',labels={'month':'Місяць','revenue':'GBP'}),use_container_width=True)
    st.plotly_chart(px.line(mo,x='month',y='cumulative',title='Накопичений виторг'),use_container_width=True)
    top = filtered.groupby('Description',as_index=False).Revenue.sum().nlargest(10,'Revenue')
    st.plotly_chart(px.bar(top,x='Revenue',y='Description',orientation='h',title='Топ товарів за виторгом'),use_container_width=True)
    st.dataframe(mo,use_container_width=True)
    st.download_button('Завантажити звіт CSV',mo.to_csv(index=False).encode('utf-8-sig'),'report.csv','text/csv')
with b:
    st.caption('Когорти визначено за першою покупкою в межах вибраних даних. Майбутні періоди не заповнюються.')
    co = cohorts(filtered)
    if co.empty: st.info('Немає відомих клієнтів.')
    else:
        heatmap = px.imshow(co.round(1), text_auto=True, aspect='auto',
                            color_continuous_scale='Blues', zmin=0, zmax=100,
                            labels={'x':'Місяць після першої покупки',
                                    'y':'Когорта','color':'Утримання, %'},
                            title='Когортний аналіз, %')
        st.plotly_chart(heatmap, use_container_width=True)
        st.dataframe(co.round(1), use_container_width=True)
with c:
    st.caption('Показники очищення для всього завантаженого набору; таблиця нижче враховує фільтри.')
    st.write('Рядків до очищення:',report['raw'],'Після:',report['clean'],'Вилучено:',report['removed'])
    st.write('Без ID клієнта:',report['unknown'],'Викиди IQR (позначені, не вилучені):',report['outliers'])
    st.dataframe(filtered.head(100),use_container_width=True)
