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
  const now=Math.floor(Date.now()/1000);
  const body={name:'farm1',remain_quota:0,expired_time:now+30*24*3600,unlimited_quota:true,model_limits_enabled:false,model_limits:'',allow_ips:'',group:'',cross_group_retry:false};
  const r=await fetch(base+'/api/token/',{method:'POST',headers:H,credentials:'include',body:JSON.stringify(body)});
  return {s:r.status,b:(await r.text()).slice(0,1500)};
}""")
print(json.dumps(res,indent=1))
pw.stop()
