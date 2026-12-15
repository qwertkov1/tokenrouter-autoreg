import time, json
from playwright.sync_api import sync_playwright
pw=sync_playwright().start()
b=pw.chromium.connect_over_cdp("http://127.0.0.1:9334")
pg=b.contexts[0].pages[0]
# re-fill form first (it was reset)
EMAIL="USER_ALIAS@gmail.com"; PASSWORD="Sb#k9x2mq7vz41"; CODE="30707891"
setv=lambda n,v: pg.evaluate("""([n,v])=>{const el=document.querySelector(`input[name="${n}"]`);if(!el)return false;const s=Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype,'value').set;s.call(el,v);el.dispatchEvent(new Event('input',{bubbles:true}));el.dispatchEvent(new Event('change',{bubbles:true}));el.dispatchEvent(new Event('blur',{bubbles:true}));return true}""",[n,v])
print(setv("signup_email",EMAIL),setv("signup_verification_code",CODE),setv("signup_password",PASSWORD))
# get FRESH turnstile token right now
ts=pg.evaluate("""()=>{const i=document.querySelector('input[name="cf-turnstile-response"]');return i?i.value:''}""")
print("ts len:",len(ts))
# call register API directly like the app does
res=pg.evaluate("""async([email,pw,code,ts])=>{
  const base='https://tokenrouter-backend-api.tokenrouter.com/backend-api';
  const body={username:email,password:pw,password2:pw,email:email,verification_code:code,aff_code:localStorage.getItem('aff')||''};
  const r=await fetch(base+'/api/user/register?turnstile='+encodeURIComponent(ts),{method:'POST',headers:{'Content-Type':'application/json'},credentials:'include',body:JSON.stringify(body)});
  return {s:r.status,b:(await r.text()).slice(0,800)};
}""",[EMAIL,PASSWORD,CODE,ts])
print(json.dumps(res,indent=1))
pw.stop()
