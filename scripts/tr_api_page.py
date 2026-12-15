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
  try{
    const r=await fetch(base+'/api/user/self',{headers:H,credentials:'include'});
    out.self={s:r.status,b:(await r.text()).slice(0,400)};
  }catch(e){out.selfErr=''+e}
  try{
    const r=await fetch(base+'/api/token/?p=0&size=20',{headers:H,credentials:'include'});
    out.tokens={s:r.status,b:(await r.text()).slice(0,1500)};
  }catch(e){out.tokErr=''+e}
  return out;
}""")
print(json.dumps(res,indent=1)[:3000])
pw.stop()
