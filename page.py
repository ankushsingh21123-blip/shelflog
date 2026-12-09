PAGE = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>ShelfLog</title><style>
body{font-family:system-ui,sans-serif;max-width:700px;margin:22px auto;padding:0 14px;background:#f6f8f4;color:#1e2a1e}
h1{margin:0 0 2px}.card{background:#fff;border-radius:12px;padding:14px;margin:12px 0;box-shadow:0 1px 4px #0001}
input{padding:7px;border:1px solid #cfdcc9;border-radius:7px;box-sizing:border-box;margin:3px 0}
.row{display:flex;gap:6px;flex-wrap:wrap}.row>*{flex:1;min-width:90px}
button{padding:8px 12px;border:0;border-radius:7px;background:#3f7d3f;color:#fff;cursor:pointer}
button.alt{background:#8a9a8a}small{color:#5f6f5f}#msg{color:#a3240f;min-height:1.2em}
table{width:100%;border-collapse:collapse;font-size:14px}td,th{padding:4px 6px;border-bottom:1px solid #eef2ea;text-align:left}
.low{color:#b3261e;font-weight:600}</style></head><body>
<h1>ShelfLog</h1><small>Demo project, synthetic data. Stock in/out, reorder levels, low-stock flags.</small>
<div class="card"><b>New item</b><div class="row"><input id="sku" placeholder="SKU"><input id="name" placeholder="Name"><input id="lvl" type="number" min="0" placeholder="Reorder level"></div>
<button id="mk">Add item</button></div><div id="msg"></div>
<div class="card"><b>Items</b><div id="list"></div></div>
<script>
const msg=t=>document.getElementById('msg').textContent=t||'';
async function api(u,m,b){const r=await fetch(u,{method:m||'GET',headers:{'Content-Type':'application/json'},body:b?JSON.stringify(b):undefined});
const j=await r.json();if(!r.ok)throw new Error(j.error);return j}
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
async function load(){const d=await api('/api/items');
document.getElementById('list').innerHTML='<table><tr><th>SKU</th><th>Name</th><th>Qty</th><th>Move</th><th></th></tr>'+
d.items.map(i=>'<tr class="'+(i.low_stock?'low':'')+'"><td>'+esc(i.sku)+'</td><td>'+esc(i.name)+'</td><td>'+i.qty+'</td>'+
'<td><button data-in="'+i.sku+'">+1</button> <button class="alt" data-out="'+i.sku+'">-1</button></td>'+
'<td><button class="alt" data-del="'+i.sku+'">x</button></td></tr>').join('')+'</table>'+
(d.low_stock.length?'<p class="low">Low stock: '+d.low_stock.join(', ')+'</p>':'')}
document.getElementById('mk').onclick=async()=>{try{msg();await api('/api/items','POST',{sku:sku.value,name:name.value,reorder_level:+lvl.value||0});sku.value=name.value=lvl.value='';load()}catch(e){msg(e.message)}};
document.getElementById('list').onclick=async e=>{const t=e.target;try{msg();
if(t.dataset.in){await api('/api/items/'+t.dataset.in+'/movements','POST',{delta:1});load()}
if(t.dataset.out){await api('/api/items/'+t.dataset.out+'/movements','POST',{delta:-1});load()}
if(t.dataset.del){await api('/api/items/'+t.dataset.del,'DELETE');load()}}catch(x){msg(x.message)}};
load();</script></body></html>"""
