from pathlib import Path
import json,csv
root=Path(__file__).resolve().parents[1]
base=root/'07_Power_BI'
def save(path,obj):
    f=base/path
    f.parent.mkdir(parents=True,exist_ok=True)
    f.write_text(json.dumps(obj,indent=2),encoding='utf8')
def schema(name,v='1.0.0'):
    return {'$schema':'https://developer.microsoft.com/json-schemas/fabric/'+('item/'+name).replace('item/../','')+'/'+v+'/schema.json'}
save('Fraud.pbip',{**schema('../pbip/pbipProperties'),'version':'1.0','artifacts':[{'report':{'path':'Fraud.Report'}}],'settings':{'enableAutoRecovery':True}})
save('Fraud.Report/definition.pbir',{**schema('report/definitionProperties','2.0.0'),'version':'4.0','datasetReference':{'byPath':{'path':'../Fraud.SemanticModel'}}})
save('Fraud.SemanticModel/definition.pbism',{'version':'1.0','settings':{}})
path=root/'03_Results/hourly.csv'
cols=next(csv.reader(path.open()))
types={c:'int64' for c in cols if c!='hour_id'}
mt={'int64':'Int64.Type','decimal':'Currency.Type','double':'type number','boolean':'type logical','string':'type text'}
columns=[dict(name=c,sourceColumn=c,dataType=types.get(c,'string')) for c in cols]
m=['let',f'  Source = Csv.Document(File.Contents("{path}"),[Delimiter=",",Encoding=65001,QuoteStyle=QuoteStyle.Csv]),','  Headers = Table.PromoteHeaders(Source),','  Typed = Table.TransformColumnTypes(Headers, {'+', '.join('{"'+c['name']+'", '+mt[c['dataType']]+'}' for c in columns)+'}, "en-US")','in Typed']
measures=[dict(name=n,expression=e,formatString=f) for n,e,f in [
('Alerts',"SUM('Hourly'[reviews])",'#,0'),
('Detected',"SUM('Hourly'[found])",'#,0'),
('Misses',"SUM('Hourly'[missed])",'#,0'),
('False positives',"SUM('Hourly'[false_alerts])",'#,0'),
('Precision',"DIVIDE([Detected],[Alerts])",'0.0%'),
('Recall',"DIVIDE([Detected],SUM('Hourly'[frauds]))",'0.0%'),
('Transactions',"SUM('Hourly'[volume])",'#,0')]]
table=dict(name='Hourly',columns=columns,measures=measures,partitions=[dict(name='Hourly',mode='import',source=dict(type='m',expression=m))])
save('Fraud.SemanticModel/model.bim',dict(name='Fraud',compatibilityLevel=1600,model=dict(culture='en-US',defaultPowerBIDataSourceVersion='powerBI_V3',sourceQueryCulture='en-US',annotations=[dict(name='PBI_QueryOrder',value='["Hourly"]')],tables=[table])))
r='Fraud.Report/definition/'
save(r+'version.json',{**schema('report/definition/versionMetadata'),'version':'2.0.0'})
save(r+'report.json',{**schema('report/definition/report','2.0.0'),'themeCollection':{'baseTheme':{'name':'CY24SU10','reportVersionAtImport':'5.59','type':'SharedResources'}}})
pg='a1010000000000000001'
save(r+'pages/pages.json',{**schema('report/definition/pagesMetadata'),'pageOrder':[pg],'activePageName':pg})
r+='pages/'+pg+'/'
save(r+'page.json',{**schema('report/definition/page','2.0.0'),'name':pg,'displayName':'Fraud review | Final 12 hours | Five reviews per hour','displayOption':'FitToPage','width':1280,'height':760})
def visual(i,t,x,y,w,h,**roles):
    name=f'{i:020x}'
    q={}
    for role,fields in roles.items():
        q[role]={'projections':[{'field':{('Column' if c in cols else 'Measure'):{'Expression':{'SourceRef':{'Entity':'Hourly'}},'Property':c}},'queryRef':'Hourly.'+c} for c in fields]}
    save(r+'visuals/'+name+'/visual.json',{**schema('report/definition/visualContainer','2.1.0'),'name':name,'position':dict(x=x,y=y,width=w,height=h,z=i,tabOrder=i),'visual':dict(visualType=t,query=dict(queryState=q))})
for i,n in enumerate(['Detected','Misses','Precision','Recall']):
    visual(i+1,'card',i*320,0,316,145,Values=[n])
visual(5,'columnChart',0,155,1070,280,Category=['hour_id'],Y=['Detected','Misses'])
visual(6,'slicer',1080,155,190,570,Values=['hour_id'])
visual(7,'tableEx',0,445,1060,305,Values=['hour_id','Transactions','Alerts','Detected','Misses','False positives','Precision','Recall'])
