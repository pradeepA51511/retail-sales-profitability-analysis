from pathlib import Path
import os, sys
import nbformat as nb
from nbclient import NotebookClient

root=Path(__file__).resolve().parents[1]
(root/'.runtime').mkdir(exist_ok=True)
os.chdir(root/'notebooks')
os.environ['PATH']=str(Path(sys.executable).parent)+os.pathsep+os.environ['PATH']
os.environ['JUPYTER_RUNTIME_DIR']=str(root/'.runtime')
for key in ['IPYTHONDIR','MPLCONFIGDIR','JUPYTER_CONFIG_DIR','JUPYTER_DATA_DIR']:
    os.environ[key]=str(root/'.runtime'/key)
m,c=nb.v4.new_markdown_cell,nb.v4.new_code_cell
book=nb.v4.new_notebook(cells=[
m('# Retail | Where does revenue translate into profit?\nOrders only. Amounts in source units. Boundary months are shaded.'),
c("""%matplotlib inline
import pandas as pd
import matplotlib.pyplot as plt
import sqlite3
db=sqlite3.connect('../data/processed/sales.sqlite')
d=pd.read_sql('select * from detail',db)
assert len(d)==d.RowID.nunique()
display(d[['Sales','Profit','Discount','Quantity']].describe())
print('Loss lines',sum(d.Profit<0))"""),
c("""t=pd.read_csv('../reports/results/monthly.csv')
fig,axes=plt.subplots(2,1,figsize=(10,5),sharex=True)
for ax,k,color in zip(axes,['Sales','Profit'],['#175784','#00756D']):
    ax.plot(t.index,t[k],color=color)
    ax.axhline(0,color='gray',lw=.7)
    ax.set_ylabel(k)
    for i in t.index[t.Interior==0]:
        ax.axvspan(i-.5,i+.5,color='gray',alpha=.2)
axes[1].set_xticks(t.index[::6],t.Month[::6],rotation=30)
plt.tight_layout()
plt.show()
display(t.tail(6))"""),
m('Compare 2017 and 2018 for full interior years. The last month has no growth estimate.'),
c("""def summary(key):
    a=d.groupby(key).agg(Lines=('RowID','size'),Sales=('Sales','sum'),Profit=('Profit','sum'))
    a['Margin %']=100*a.Profit/a.Sales.where(a.Sales!=0)
    return a.round(2)
for key in ['Category','Region','Segment','Band']:
    display(summary(key))
a=summary('SubCategory').sort_values('Profit')
a.Profit.plot.barh(figsize=(8,5),color=['#A54216' if v<0 else '#175784' for v in a.Profit],title='Net profit by subcategory')
plt.axvline(0,color='black',lw=.7)
plt.tight_layout()
plt.show()
db.close()"""),
m('Furniture has substantial sales but thin margins. Bands above 20% have negative aggregate profit. Compare similar products and regions before changing promotions.')])
NotebookClient(book,kernel_name='python3',timeout=150).execute()
nb.write(book,'retail.ipynb')


