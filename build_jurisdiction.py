from pathlib import Path
import requests,json,hashlib,zipfile,csv,io,re,shutil,datetime
import duckdb
from build import q,sha,dump,RESERVE
ROOT=Path(__file__).resolve().parent;root=ROOT/'jurisdiction';root.mkdir(exist_ok=True);archives=root/'archives';archives.mkdir(exist_ok=True);inventory=json.loads((ROOT/'jurisdiction-inventory.json').read_text());results=[]
c=duckdb.connect(str(root/'jurisdiction.duckdb'),config={'threads':'1','memory_limit':'128MiB','max_temp_directory_size':'0B'})
c.execute('create table if not exists _metadata(table_name varchar primary key,row_count bigint,description varchar,source_url varchar,built_at timestamp)');c.execute('create table if not exists _columns(table_name varchar,column_name varchar,data_type varchar,description varchar)');c.execute('create table if not exists _source_rows(archive varchar,member varchar,source_row integer,classification varchar,cells_json varchar)')
for item in inventory:
 url=item['url']
 if not url.startswith('https://www.cms.gov/') or not url.endswith('.zip'):continue
 tag=hashlib.sha256(url.encode()).hexdigest()[:12];p=archives/(tag+'.zip');receipt=archives/(tag+'.json')
 if receipt.exists():
  old=json.loads(receipt.read_text())
  if old.get('row_policy')=='all_nonblank_records_after_header':results.append(old);continue
  backup=receipt.with_suffix('.initial.json')
  if not backup.exists():backup.write_bytes(receipt.read_bytes())
 assert shutil.disk_usage(root).free>RESERVE+128*1024**2
 if not p.exists():
  if url.endswith('2026-dmepos-jurisdiction-list-july.zip') and (root/'july2026.zip').exists():shutil.copyfile(root/'july2026.zip',p)
  else:
   r=requests.get(url,timeout=40);r.raise_for_status();assert len(r.content)<8*1024**2;p.write_bytes(r.content)
 rec=dict(**item,sha256=sha(p),archive_bytes=p.stat().st_size,tables=[],excluded_members=[],retrieved_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),row_policy='all_nonblank_records_after_header')
 with zipfile.ZipFile(p) as z:
  assert z.testzip() is None
  for i,n in enumerate(z.namelist()):
   has_csv=any(k.lower().endswith('.csv') for k in z.namelist())
   if not (n.lower().endswith('.csv') or (not has_csv and n.lower().endswith('.txt'))):rec['excluded_members'].append(dict(member=n,reason='Alternate workbook/document; retained, not counted as duplicate data'));continue
   b=z.read(n)
   try:s=b.decode('utf-8-sig');encoding='utf-8-sig'
   except UnicodeDecodeError:s=b.decode('cp1252');encoding='cp1252'
   delimiter='\t' if n.lower().endswith('.txt') else ','
   records=list(csv.reader(io.StringIO(s,newline=''),delimiter=delimiter));hi=next((i for i,r in enumerate(records) if r and r[0].strip().upper()=='HCPCS'),None);assert hi is not None,(n,'header')
   header=records[hi];cols=[k.strip() or 'blank_column_'+str(j+1) for j,k in enumerate(header)];assert len(set(k.lower() for k in cols))==len(cols);data=[];audit=[]
   for j,r in enumerate(records):
    isdata=j>hi and any(x.strip() for x in r);kind='data' if isdata else 'header' if j==hi else 'blank' if not any(x.strip() for x in r) else 'preamble_or_note';audit.append([tag,n,str(j+1),kind,json.dumps(r,ensure_ascii=False)])
    if isdata:
     assert len(r)<=len(cols) or not any(r[len(cols):]);data.append(tuple((r+['']*len(cols))[:len(cols)]+[item['title'],n,str(j+1)]))
   assert data;table='jurisdiction_'+tag+'_'+str(i+1);c.execute('begin')
   try:
    c.execute('create or replace table '+q(table)+' ('+','.join(q(k)+' varchar' for k in cols+['source_edition','source_member','source_row'])+')');c.execute('insert into '+q(table)+' select '+','.join('r['+str(i+1)+']' for i in range(len(data[0])))+' from unnest(?::varchar[][]) t(r)',[data]);c.execute('delete from _source_rows where archive=? and member=?',[tag,n]);c.execute('insert into _source_rows select r[1],r[2],r[3]::integer,r[4],r[5] from unnest(?::varchar[][]) t(r)',[audit])
    assert c.execute('select * from '+q(table)+' order by rowid').fetchall()==data;assert [json.loads(x[0]) for x in c.execute('select cells_json from _source_rows where archive=? and member=? order by source_row',[tag,n]).fetchall()]==records
    c.execute('insert or replace into _metadata values(?,?,?,?,current_timestamp)',[table,len(data),item['title'],url]);c.execute('delete from _columns where table_name=?',[table]);c.executemany('insert into _columns values(?,?,?,?)',[(table,k,'VARCHAR','Original source field: '+original) for k,original in zip(cols,header)]);c.execute('commit')
   except Exception:c.execute('rollback');raise
   rec['tables'].append(dict(table=table,member=n,rows=len(data),source_rows=len(records),header_row=hi+1,columns=cols,original_header=header,member_sha256=hashlib.sha256(b).hexdigest(),encoding=encoding,all_cells_equal=True,all_source_rows_preserved=True))
 rec['status']='recognized_csv_products_validated' if rec['tables'] else 'workbook_only_parser_pending';c.execute('checkpoint');dump(receipt,rec);results.append(rec);print(item['title'],len(rec['tables']),flush=True)
c.close();dump(root/'INVENTORY_CHECKPOINT.json',dict(status='CSV products validated; public client gates pending',archives=results,database_sha256=sha(root/'jurisdiction.duckdb')))
