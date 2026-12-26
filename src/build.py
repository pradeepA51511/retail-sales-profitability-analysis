from pathlib import Path
import sqlite3
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'data/processed'
RESULT = ROOT/'reports/results'
cols = """RowID OrderID OrderDate ShipDate ShipMode CustomerID CustomerName Segment CountryRegion City State PostalCode Region ProductID Category SubCategory ProductName Sales Quantity Discount Profit""".split()

def check(condition, message):
    if not condition:
        raise ValueError(message)

def clean(raw):
    d = raw.copy()
    d.columns = d.columns.str.replace('[^a-zA-Z0-9]', '', regex=True)
    check(set(cols) <= set(d), f'Missing {set(cols)-set(d)}')
    d = d[cols].replace(r'^\s*$', np.nan, regex=True)
    reasons = pd.Series('', index=d.index)
    def flag(mask, text):
        reasons.loc[mask.fillna(True)] += text + '|'
    for c in cols:
        if c in ['OrderDate','ShipDate']:
            d[c] = pd.to_datetime(d[c], errors='coerce', cache=False).dt.normalize()
        elif c in ['RowID','Quantity','Sales','Profit','Discount','PostalCode']:
            d[c] = pd.to_numeric(d[c],errors='coerce').replace([np.inf,-np.inf],np.nan)
        else:
            d[c] = d[c].astype('string').str.strip()
        if c != 'PostalCode':
            flag(d[c].isna(), 'missing/invalid '+c)
    for c in ['Quantity','RowID']:
        flag((d[c]<=0)|(d[c]%1!=0),'invalid '+c)
    flag(~d.Discount.between(0,1),'discount outside 0-1')
    flag(d.ShipDate<d.OrderDate,'ship before order')
    flag(d.RowID.duplicated(False),'repeated RowID')
    rejected = raw.assign(Reason=reasons)[reasons!='']
    rejected.to_csv(OUT/'rejected.csv',index=False)
    d = d[reasons==''].copy()
    check(len(d)>0,'No usable lines')
    d[['RowID','Quantity']] = d[['RowID','Quantity']].astype(int)
    flag(d.PostalCode.isna().reindex(raw.index,fill_value=False),'missing postal')
    d.PostalCode = d.PostalCode.astype('Int64').astype('string').str.zfill(5)
    for key, fields in [('CustomerID',['CustomerName','Segment']),('OrderID',['CustomerID','OrderDate']),('ProductID',['ProductName','Category','SubCategory'])]:
        conflict = d.groupby(key)[fields].transform('nunique').gt(1).any(axis=1)
        flag(conflict.reindex(raw.index,fill_value=False),key+' conflict')
        if key!='ProductID' and conflict.any():
            raw.loc[conflict[conflict].index].assign(Reason=reasons).to_csv(OUT/'flags.csv',index=False)
            raise ValueError(key+' conflict, review flags')
    flag(d.drop(columns='RowID').duplicated(keep=False).reindex(raw.index,fill_value=False),'similar lines')
    flags = d.assign(Reason=reasons).query("Reason != ''")
    flags.to_csv(OUT/'flags.csv',index=False)
    check(len(raw)==len(d)+len(rejected) and d.RowID.is_unique,'grain')
    audit = {}
    for c in ['Sales','Profit']:
        v = pd.to_numeric(raw[c],errors='coerce').replace([np.inf,-np.inf],np.nan)
        a,b,t = v.sum(),v.loc[rejected.index].sum(),d[c].sum()
        check(abs(a-b-t)<1e-6,c)
        audit[c] = [a,b,t]
    print(pd.DataFrame(audit,index=['finite input','excluded','retained']).to_string(float_format='{:.6f}'.format))
    print('input, excluded, retained, flagged',len(raw),len(rejected),len(d),len(flags))
    print(flags.Reason.value_counts(),d.groupby('ProductID').ProductName.nunique().gt(1).sum())
    return d

def verify(f,dim,key):
    check(dim[key].is_unique and dim[key].notna().all() and f[key].isin(dim[key]).all(),key)

def model(d):
    tables = {}
    for name,attrs in [('Product','ProductID ProductName Category SubCategory'),
                       ('Customer','CustomerID Segment'),
                       ('Geography','CountryRegion Region State City PostalCode')]:
        key = name+'Key'
        d[key] = d.groupby(attrs.split(),dropna=False).ngroup()+1
        dim = d[[key]+attrs.split()].drop_duplicates()
        verify(d,dim,key)
        tables['Dim'+name] = dim
    lo,hi = d.OrderDate.min(),d.OrderDate.max()
    dates = pd.date_range(f'{lo.year}-01-01',f'{hi.year}-12-31')
    cal = pd.DataFrame(dict(OrderDate=dates,Year=dates.year,Month=dates.strftime('%Y-%m')))
    cal['Interior'] = ((dates>=lo.replace(day=1)+pd.offsets.MonthBegin(1)) &
                       (dates<hi.replace(day=1))).astype(int)
    verify(d,cal,'OrderDate')
    tables['DimDate'] = cal
    d['Band'] = pd.cut(d.Discount,[-1,0,.1,.2,.3,1],labels=['A None','B (0,10%]','C (10,20%]','D (20,30%]','E >30%'])
    tables['FactSales'] = d['RowID OrderID OrderDate ShipDate ShipMode ProductKey CustomerKey GeographyKey Sales Profit Quantity Discount Band'.split()].copy()
    tables['Refresh'] = pd.DataFrame([dict(FirstOrder=str(lo.date()),LastOrder=str(hi.date()),BuiltUTC=pd.Timestamp.now('UTC').strftime('%Y-%m-%d %H:%M UTC'))])
    return tables

def reconcile(d,db):
    rows=[]
    months = sorted(d.OrderDate.dt.strftime('%Y-%m').unique())
    month = months[min(1, len(months) - 1)]
    cat,reg = d.iloc[0][['Category','Region']]
    for label,mask,condition,args in [
        ('All',d.RowID.notna(),'1',()),
        (month,d.OrderDate.dt.strftime('%Y-%m')==month,'Month=?',(month,)),
        (cat+' / '+reg,(d.Category==cat)&(d.Region==reg),'Category=? AND Region=?',(cat,reg))]:
        x=d[mask]
        expected=[len(x),x.Sales.sum(),x.Profit.sum(),x.OrderID.nunique(),x.CustomerID.nunique()]
        actual=db.execute('SELECT count(*),sum(Sales),sum(Profit),count(distinct OrderID),count(distinct CustomerID) FROM detail WHERE '+condition,args).fetchone()
        np.testing.assert_allclose(expected,actual,rtol=0,atol=1e-6)
        _,s,p,o,_=expected
        rows.append([label,*expected,p/s if s else None,s/o if o else None])
    r=pd.DataFrame(rows,columns='Filter Lines Sales Profit Orders Customers Margin AOV'.split())
    r.to_csv(ROOT/'reports/reconciliation.csv',index=False)
    print(r.to_string(index=False))

def main():
    OUT.mkdir(exist_ok=True, parents=True)
    RESULT.mkdir(exist_ok=True,parents=True)
    path, = [p for p in (ROOT/'data/raw').glob('*') if p.suffix in ['.xls','.xlsx','.csv']]
    sheets = {'Orders':pd.read_csv(path,dtype=str)} if path.suffix=='.csv' else pd.read_excel(path,sheet_name=None)
    for n,x in sheets.items():
        print(n,len(x))
        print(pd.DataFrame(dict(type=x.dtypes,missing=x.isna().sum(),distinct=x.nunique())))
    d=clean(sheets['Orders'])
    print(d.CountryRegion.unique(),d.OrderDate.min(),d.OrderDate.max())
    with sqlite3.connect(OUT/'sales.sqlite') as db:
        for n,t in model(d).items():
            print(n,len(t))
            for c in ['OrderDate','ShipDate']:
                if c in t:
                    t[c]=t[c].dt.strftime('%Y-%m-%d')
            t.to_csv(OUT/(n+'.csv'),index=False)
            t.to_sql(n,db,index=False,if_exists='replace')
        for statement in (ROOT/'sql/analysis.sql').read_text(encoding='utf-8-sig').split(';'):
            if statement.strip().startswith('--'):
                name=statement.strip().split()[1]
                pd.read_sql_query(statement,db).to_csv(RESULT/(name+'.csv'),index=False)
            elif statement.strip():
                db.execute(statement)
        reconcile(d,db)

if __name__=='__main__':
    main()



