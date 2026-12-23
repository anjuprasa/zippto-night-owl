import pandas as pd, streamlit as st
st.set_page_config(page_title='Zippto Night Owl',layout='wide')
@st.cache_data
def load():
    d=pd.read_parquet('data/orders.parquet')
    d['week']=d.ts_ist.dt.to_period('W-SUN').dt.start_time.dt.date
    d['hour_band']=pd.cut(d.ts_ist.dt.hour,[-1,3,9,15,21,23],labels=['00-04','04-10','10-16','16-22','22-24']).astype(str)
    return d
d=load()
st.title('Zippto Night Owl')
st.caption('Delivered orders, IST. Night = 00:00-04:00. Margin excludes refunds; night store cost is spread over each store-night.')
if st.sidebar.toggle('Since launch only (28 Sep)',True): d=d[d.ts_ist>='2026-09-28']
for col,label in [('city','City'),('hour_band','Hour band'),('week','Week (Monday)'),('grp','Experiment group')]:
    pick=st.sidebar.multiselect(label,sorted(d[col].unique()))
    if pick: d=d[d[col].isin(pick)]
if d.empty: st.warning('No orders for these filters.'); st.stop()
c=d.customer_id.value_counts()
m=st.columns(6)
for col,(k,v) in zip(m,[('Orders',f'{len(d):,}'),('GMV',f'₹{d.gmv.sum()/1e6:.2f}M'),('AOV',f'₹{d.gmv.mean():.0f}'),('Margin / order',f'₹{d.cm.mean():.2f}'),('Repeat rate',f'{(c>=2).mean():.1%}'),('On-time',f'{d.on_time.mean():.1%}')]): col.metric(k,v)
def summary(by):
    g=d.groupby(by)
    t=g.agg(orders=('gmv','size'),gmv=('gmv','sum'),aov=('gmv','mean'),margin_per_order=('cm','mean'),on_time_pct=('on_time','mean'))
    n=d.groupby([by,'customer_id']).size()
    t['repeat_rate_pct']=(n>=2).groupby(level=0).mean()*100; t['on_time_pct']*=100
    return t.round(2)
a,b=st.columns(2)
a.subheader('Margin per order by hour band'); a.bar_chart(summary('hour_band').margin_per_order)
b.subheader('Orders by week'); b.line_chart(d.groupby('week').size())
st.subheader('Drill-down: city → store → orders')
st.dataframe(summary('city'),width='stretch')
city=st.selectbox('City',sorted(d.city.unique())); d=d[d.city==city]
st.dataframe(summary('store_id'),width='stretch')
store=st.selectbox('Store',sorted(d.store_id.unique()))
st.dataframe(d[d.store_id==store].sort_values('ts_ist',ascending=False).head(500)[['order_id','ts_ist','gmv','refund','cm','on_time','grp']],width='stretch',hide_index=True)
