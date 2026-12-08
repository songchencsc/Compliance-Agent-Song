"""Local synthetic review UI; renders untrusted values as text nodes."""
HTML = """<!doctype html>
<html lang="en"><meta charset="utf-8"><title>Compliance review demo</title>
<style>
body{font:16px system-ui;margin:32px;max-width:1100px;color:#17365d}
textarea{width:100%;height:180px}button{padding:10px;margin:8px 0}
table{border-collapse:collapse;width:100%}td,th{border:1px solid #ccc;padding:10px;text-align:left}
pre{white-space:pre-wrap;overflow-wrap:anywhere}
</style>
<h1>Compliance review dashboard</h1>
<p>Synthetic local prototype. All decisions pending human approval.</p>
<label for="payload">Review JSON</label>
<textarea id="payload">{"bulletin":{"scheme":"VISA","bulletin_id":"DEMO","revision":"1","title":"Synthetic","requirements":[{"requirement_id":"R1","summary":"ATM example","categories":["ATM"]}]},"reviews":[]}</textarea>
<button id="run">Generate matrix</button>
<button id="download" disabled>Download Excel (displayed matrix)</button>
<p id="status" role="status"></p><table id="matrix"></table><pre id="details"></pre>
<script>
const el=id=>document.getElementById(id);
let snapshot=null;
async function request(path,payload){
 return fetch(path,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)});
}
function row(values){
 const tr=document.createElement('tr');
 for(const value of values){const td=document.createElement('td');td.textContent=value;tr.append(td);}
 el('matrix').append(tr);
}
el('run').onclick=async()=>{
 el('run').disabled=true;el('download').disabled=true;snapshot=null;
 el('matrix').replaceChildren();el('details').textContent='';
 try{
 const payload=JSON.parse(el('payload').value);
 const res=await request('/review/matrix',payload);if(!res.ok)throw Error('Invalid review input');
 const data=await res.json();snapshot={...payload,config_release:data.config_release};
 row(['Requirement','S01','S02','S03','S04','Teams']);
 for(const r of data.rows)row([r.requirement_id,...['S01','S02','S03','S04'].map(s=>r.systems[s].proposed_decision+' / '+r.systems[s].approval_status),r.suggested_teams.join(', ')]);
 el('details').textContent=JSON.stringify(data,null,2);el('status').textContent='Release '+data.config_release;
}catch(e){el('status').textContent=e.message;snapshot=null;}
 finally{el('run').disabled=false;el('download').disabled=!snapshot;}};
el('download').onclick=async()=>{
 if(!snapshot)return;
 el('run').disabled=true;el('download').disabled=true;
 try{
 const res=await request('/review/report',snapshot);if(!res.ok)throw Error('Invalid review input');
 const url=URL.createObjectURL(await res.blob());const a=document.createElement('a');a.href=url;a.download='review.xlsx';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
}catch(e){el('status').textContent=e.message;}
 finally{el('run').disabled=false;el('download').disabled=!snapshot;}};
</script></html>"""
