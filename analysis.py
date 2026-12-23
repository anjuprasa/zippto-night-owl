import duckdb, numpy as np, pandas as pd
from scipy import stats
db=duckdb.connect()
db.execute(open('sql/01_clean.sql').read())
q=lambda s: db.execute(s).df()
for i,s in enumerate([x for x in open('sql/02_questions.sql').read().split(';') if x.strip()],1):
    print(f'\nQ{i}\n',q(s).to_string(index=False))
print('\nQUALITY\n',q("""SELECT (SELECT count(*) FROM raw) raw_rows,(SELECT count(*) FROM dedup) after_dedup,
(SELECT count(*) FROM dedup WHERE is_test) test_rows,(SELECT count(*) FROM clean) after_test,
(SELECT count(*) FROM raw WHERE city NOT IN ('Bengaluru','Mumbai','Gurugram','Hyderabad')) bad_city,
(SELECT count(*) FROM clean WHERE status='REFUNDED') refund_rows,(SELECT count(*) FROM clean WHERE status='CANCELLED') cancelled,
(SELECT count(*) FROM refunds r ANTI JOIN d USING(order_id)) unmatched_refunds,
(SELECT count(*) FROM raw WHERE created_at LIKE '%Z' AND (hour(CAST(replace(replace(created_at,'T',' '),'Z','') AS TIMESTAMP))<4)<>(hour(CAST(replace(replace(created_at,'T',' '),'Z','') AS TIMESTAMP)+INTERVAL 330 MINUTE)<4)) night_label_wrong_without_tz""").T.to_string())
d=q('SELECT * FROM d'); sn=q('SELECT * FROM store_nights'); exp=q('SELECT * FROM exp')
k=d.night & d.since_launch; d['cm']=d.variable_margin; d.loc[k,'cm']-=2300/d[k].groupby(['store_id',d[k].ts_ist.dt.date]).order_id.transform('size')
d[['order_id','customer_id','store_id','city','ts_ist','gmv','refund','on_time','cm','grp']].to_parquet('data/orders.parquet',compression='zstd',index=False)
sn.to_parquet('data/store_nights.parquet',index=False)
L=d[d.since_launch]
band=pd.cut(L.ts_ist.dt.hour,[-1,3,9,15,21,23],labels=['00-04','04-10','10-16','16-22','22-24'])
t=L.assign(band=band).groupby(['band','city'],observed=True).variable_margin.agg(['sum','count'])
for c,v in sn.groupby('city').store_cost.sum().items(): t.loc[('00-04',c),'sum']-=v
print('\nMARGIN band x city\n',(t['sum']/t['count']).unstack().round(2))
print('empty store nights',q("SELECT count(*) FROM store_nights s ANTI JOIN d ON d.store_id=s.store_id AND CAST(d.ts_ist AS DATE)=s.night_date AND d.night").iloc[0,0])
n=L[L.night]
print('night parts per order: revenue',round((n.variable_margin+58+7).mean(),2),'rider 58 pack 7 store',round(sn.store_cost.sum()/len(n),2),'refund cost at 22%',round(.22*n.refund.mean(),2))
# experiment
u=exp.set_index('customer_id')[['experiment_group']]
def add(name,s): u[name]=s.reindex(u.index).fillna(0)
g=n.groupby('customer_id'); add('night_orders',g.size()); u['converted']=(u.night_orders>0).astype(float)
add('night_margin',g.variable_margin.sum()); add('total_margin',L.groupby('customer_id').variable_margin.sum())
add('day_orders',L[~L.night].groupby('customer_id').size())
u['night_aov']=g.gmv.mean().reindex(u.index)
pre=d[~d.since_launch].groupby('customer_id'); add('pre_orders',pre.size()); add('pre_gmv',pre.gmv.sum())
def cmp(m):
    a=u[u.experiment_group=='free_delivery'][m].dropna(); b=u[u.experiment_group=='control'][m].dropna()
    diff=a.mean()-b.mean(); se=np.sqrt(a.var()/len(a)+b.var()/len(b))
    return dict(metric=m,free=a.mean(),control=b.mean(),diff=diff,low=diff-1.96*se,high=diff+1.96*se,lift_pct=100*diff/b.mean(),p=stats.ttest_ind(a,b,equal_var=False).pvalue)
res=pd.DataFrame([cmp(m) for m in ['pre_orders','pre_gmv','converted','night_orders','night_aov','night_margin','day_orders','total_margin']])
res.to_csv('outputs/experiment.csv',index=False); print('\n',res.round(4).to_string(index=False))
c=u.experiment_group.value_counts(); print('SRM p',stats.chisquare(c.values).pvalue)
cu=q("SELECT * FROM read_csv('raw/customers.csv')").merge(exp,on='customer_id'); print('city balance p',stats.chi2_contingency(pd.crosstab(cu.city,cu.experiment_group))[1])
w=((n.ts_ist-pd.Timestamp('2026-09-28')).dt.days//7)+1
wk=n.assign(w=w).groupby(['w','grp']).size().unstack()/c[['control','free_delivery']]
wk['lift_pct']=100*(wk.free_delivery/wk.control-1); wk.to_csv('outputs/weekly.csv'); print(wk.round(4))
for nm,mask in [('early',w<=4),('late',w>4)]: add(nm,n[mask].groupby('customer_id').size())
u['late_minus_early']=u.late-u.early
for m in ['early','late','late_minus_early']: print(cmp(m))
# 4-week forecast: linear trend on weekly night orders
y=n.groupby(w).size(); x=y.index.values; f=stats.linregress(x,y); r=np.std(y-(f.intercept+f.slope*x),ddof=2)
print('\nweekly night orders',y.to_dict()); print('forecast wk9-12',[round(f.intercept+f.slope*k) for k in range(9,13)],'+/-',round(2*r),'slope',round(f.slope))
