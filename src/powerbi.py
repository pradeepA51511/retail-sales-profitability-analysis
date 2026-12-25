"""Generate the local PBIP from CSV headers and versioned M and DAX sources."""
import csv
import json
from pathlib import Path
from uuid import uuid5, NAMESPACE_URL

root = Path(__file__).resolve().parents[1]
bi = root/'powerbi'
data = root/'data/processed'
out = bi/'local'
model = out/'Retail.SemanticModel'
report = out/'Retail.Report'
definition = report/'definition'
base = 'https://developer.microsoft.com/json-schemas/fabric/'
prefix = 'item/report/definition/'

def write(path, obj, schema=None):
    path.parent.mkdir(exist_ok=True, parents=True)
    if schema:
        obj = {'$schema':base+schema+'/schema.json', **obj}
    path.write_text(json.dumps(obj, indent=2),encoding='utf8')

def read(name):
    return (bi/name).read_text(encoding='utf-8-sig').strip()

write(out/'Retail.pbip',dict(version='1.0',artifacts=[dict(report=dict(path=report.name))],
    settings=dict(enableAutoRecovery=True)), 'pbip/pbipProperties/1.0.0')
write(model/'definition.pbism',dict(version='1.0',settings={}), 'item/semanticModel/definitionProperties/1.0.0')
write(report/'definition.pbir',dict(version='4.0',datasetReference=dict(byPath=dict(path='../'+model.name))),
      'item/report/definitionProperties/2.0.0')

measures=[]
for block in read('measures.dax').split('\n\n'):
    name,expr=block.split(' =',1)
    measure=dict(name=name,expression=expr.strip())
    if name!='Source Window':
        measure['formatString']=('0.00%' if name.endswith(('Share','MoM','YoY','Rate','Margin'))
            else '#,0' if name in ['Orders','Lines','Customers','Repeat Customers'] else '#,0.00')
    measures.append(measure)
fields={m['name']:('FactSales','Measure') for m in measures}
tables=[]
relationships=[]
for table in ['FactSales','DimCustomer','DimDate','DimProduct','DimGeography','Refresh']:
    columns=[]
    with (data/(table+'.csv')).open(encoding='utf8') as f:
        headers=next(csv.reader(f))
    key={'DimDate':'OrderDate','DimCustomer':'CustomerKey','DimGeography':'GeographyKey','DimProduct':'ProductKey'}.get(table)
    for col in headers:
        dtype=('dateTime' if col in ['ShipDate','OrderDate','FirstOrder','LastOrder'] else
            'double' if col in ['Profit','Sales','Discount'] else
            'int64' if col.endswith('Key') or col in ['RowID','Year','Quantity','Interior'] else 'string')
        c=dict(name=col,dataType=dtype,sourceColumn=col,summarizeBy='none')
        if dtype=='dateTime':
            c.update(formatString='yyyy-MM-dd',annotations=[dict(name='UnderlyingDateTimeDataType',value='Date')])
        if col=='Discount':
            c['formatString']='0%'
        if col==key:
            c['isKey']=True
        columns.append(c)
        fields[col]=(table,'Column')
    t=dict(name=table,columns=columns,partitions=[dict(name=table,mode='import',
        source=dict(type='m',expression=f'LoadTable("{table}")'))])
    if table=='FactSales':
        t['measures']=measures
    if table=='DimDate':
        t['dataCategory']='Time'
    if key:
        relationships.append(dict(name=str(uuid5(NAMESPACE_URL,table)),fromTable='FactSales',
            fromColumn=key,toTable=table,toColumn=key,crossFilteringBehavior='oneDirection'))
    tables.append(t)
expressions=[dict(name='DataFolder',kind='m',expression=f'"{data}" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]'),
             dict(name='LoadTable',kind='m',expression=read('LoadTable.m'))]
write(model/'model.bim',dict(compatibilityLevel=1600,model=dict(culture='en-US',defaultPowerBIDataSourceVersion='powerBI_V3',
    sourceQueryCulture='en-US',tables=tables,relationships=relationships,expressions=expressions)))
write(definition/'version.json',dict(version='2.0.0'),prefix+'versionMetadata/1.0.0')
write(report/'StaticResources/RegisteredResources/Ledger.json',json.loads(read('theme.json')))
write(definition/'report.json',dict(themeCollection=dict(customTheme=dict(name='Ledger.json',reportVersionAtImport='5.55',type='RegisteredResources')),
    resourcePackages=[dict(name='RegisteredResources',type='RegisteredResources',items=[dict(name='Ledger.json',path='Ledger.json',type='CustomTheme')])]),
    prefix+'report/2.0.0')

def field(name):
    table,kind=fields[name]
    return {kind:dict(Expression=dict(SourceRef=dict(Entity=table)),Property=name)}

def projection(name):
    return dict(field=field(name),queryRef=fields[name][0]+'.'+name,nativeQueryRef=name)

def lit(v):
    return dict(expr=dict(Literal=dict(Value=v)))

def props(**kw):
    return [dict(properties=kw)]

def color(hexcode):
    return dict(solid=dict(color=lit("'#"+hexcode+"'")))

pages=[]
def visual(kind,title,box,sort=None,asc=False,**roles):
    global count
    count+=1
    name=f'{count:020x}'
    x,y,width,height=box
    pos=dict(x=x,y=y,width=width,height=height,z=count,tabOrder=count)
    state={k:dict(projections=[projection(f) for f in v.split('|')]) for k,v in roles.items()}
    query=dict(queryState=state)
    if sort:
        query['sortDefinition']=dict(sort=[dict(field=field(sort),direction='Ascending' if asc else 'Descending')])
    container=dict(background=props(show=lit('true'),color=color('FFFFFF'),transparency=lit('0D')))
    if title:
        container['title']=props(show=lit('true'),text=lit("'"+title+"'"),fontSize=lit('12D'),fontColor=color('163B57'),bold=lit('true'))
    v=dict(visualType=kind,visualContainerObjects=container)
    if roles:
        v['query']=query
    if kind=='slicer':
        v.update(syncGroup=dict(groupName=roles['Values'],fieldChanges=True,filterChanges=True),
            objects=dict(data=props(mode=lit("'Dropdown'"))))
    if kind=='card':
        v['objects']=dict(labels=props(fontSize=lit('12D' if y>630 else '23D'),labelDisplayUnits=lit('1D'),color=color('005F61')),
                          categoryLabels=props(show=lit('false')))
    if kind=='actionButton':
        v['visualContainerObjects']['visualLink']=props(show=lit('true'),type=lit("'ClearAllSlicers'"))
    write(folder/'visuals'/name/'visual.json',dict(name=name,position=pos,visual=v),prefix+'visualContainer/2.1.0')

def page(n,title):
    global folder,count
    count=n*100
    name=f'{n:020x}'
    pages.append(name)
    folder=definition/'pages'/name
    meta=dict(name=name,displayName=title,displayOption='FitToPage',width=1280,height=720,
        objects=dict(background=props(color=color('EDF3F6'),transparency=lit('0D'))))
    if n==2:
        meta.update(type='Drillthrough',pageBinding=dict(name='ProductBinding',type='Drillthrough',
            parameters=[dict(name='Product',boundFilter='ProductFilter',fieldExpr=field('ProductKey'))]),
            filterConfig=dict(filters=[dict(name='ProductFilter',field=field('ProductKey'),type='Categorical',howCreated='Drillthrough')]))
    write(folder/'page.json',meta,prefix+'page/2.0.0')
    for i,k in enumerate(['Month','Category','Region']):
        visual('slicer','',(16+350*i,10,338,64),Values=k)
    visual('actionButton','Reset slicers',(1066,10,198,64))
    visual('card','',(16,664,1248,45),Values='Source Window')

def cards(names):
    w=1260/len(names)
    for i,k in enumerate(names):
        visual('card',k,(16+w*i,86,w-12,100),Values=k)

def table(title,box,values,sort='Total Profit',asc=False):
    visual('tableEx',title,box,sort,asc,Values=values)

page(1,'Business Overview')
cards(['Total Sales','Total Profit','Margin','Orders','AOV'])
for i,k in enumerate(['Total Sales','Total Profit']):
    visual('lineChart',k+' by month',(16+630*i,198,618,225),'Month',True,Category='Month',Y=k,Tooltips='Sales MoM|Sales YoY' if not i else 'Margin|Lines')
for i,k in enumerate(['Category','Region']):
    table(k+' performance',(16+630*i,435,618,217),f'{k}|Total Sales|Total Profit|Margin|{k} Sales Share|{k} Profit Share')

page(2,'Profitability Investigation')
for i,title in enumerate(['Highest net profit','Lowest net profit']):
    table(title,(16+630*i,86,618,182),'ProductKey|Total Profit|Margin|ProductName',asc=bool(i))
table('Discount bands and volume',(16,280,618,184),'Band|Lines|Orders|Total Sales|Total Profit|Margin','Band',True)
table('Sales and margin by category',(646,280,618,184),'Category|Total Sales|Margin|Total Profit','Total Sales')
table('Loss lines by order',(16,476,1248,176),'OrderID|RowID|OrderDate|Region|Discount|Loss Amount|ProductName','Loss Amount',True)

page(3,'Customer and Regional Analysis')
cards(['Customers','Repeat Customers','Repeat Rate'])
visual('clusteredBarChart','Profit by segment',(16,198,510,190),'Total Profit',Category='Segment',Y='Total Profit',Tooltips='Total Sales|Margin|Customers')
table('Regional comparison',(538,198,726,190),'Region|Total Sales|Total Profit|Margin|Customers|Orders')
table('Customer contribution',(16,400,714,252),'CustomerID|Orders|Total Sales|Total Profit|CustomerID Sales Share|CustomerID Profit Share','Total Sales')
table('Product detail  /  Right-click to investigate',(742,400,522,252),'ProductKey|Total Profit|ProductName')
write(definition/'pages/pages.json',dict(pageOrder=pages,activePageName=pages[0]),prefix+'pagesMetadata/1.0.0')
print(out/'Retail.pbip')
