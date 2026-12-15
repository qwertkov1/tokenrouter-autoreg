import time, json
from playwright.sync_api import sync_playwright
pw = sync_playwright().start()
browser = pw.chromium.connect_over_cdp("http://127.0.0.1:9333")
ctx = browser.contexts[0]
page = ctx.pages[0]
page.goto("https://www.tokenrouter.com/console/token", wait_until="domcontentloaded", timeout=30000)
time.sleep(4)
res = page.evaluate("""async()=>{
  const tok=localStorage.getItem('pbd_main_token')||localStorage.getItem('token');
  const uid=localStorage.getItem('tokenRouterUserId');
  const base='https://tokenrouter-backend-api.tokenrouter.com/backend-api';
  const H={'Authorization':'Bearer '+tok,'TokenRouter-User':uid,'Content-Type':'application/json'};
  const out={};
  for (const id of [2153300,2153282,2153260,2153223]){
    try{
      const r=await fetch(base+'/api/token/'+id+'/key',{method:'POST',headers:H,credentials:'include'});
      out[id]={s:r.status,b:(await r.text()).slice(0,300)};
    }catch(e){out[id]={err:''+e}}
  }
  return out;
}""")
print(json.dumps(res,indent=1))
pw.stop()
