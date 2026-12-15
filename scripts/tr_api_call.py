import re, json, urllib.request

hdr = open(r"C:/Users/Administrator/tmp/tokenrouter/tr_hdr.txt", encoding="utf-8", errors="replace").read()
# extract set-cookie pairs (headers may be folded); take name=value before ;
cookies = re.findall(r'[Ss]et-[Cc]ookie:\s*([^\r\n]+)', hdr)
pairs = []
for c in cookies:
    pairs.append(c.split(';')[0].strip())
cookie_hdr = '; '.join(pairs)
print("cookies found:", len(pairs), [p.split('=')[0] for p in pairs])

BASE = "https://tokenrouter-backend-api.tokenrouter.com/backend-api"
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0.0.0 Safari/537.36",
      "Cookie": cookie_hdr, "Content-Type": "application/json"}

def call(method, path, body=None):
    req = urllib.request.Request(BASE + path, method=method,
        data=json.dumps(body).encode() if body is not None else None, headers=UA)
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.status, r.read().decode()[:2000]
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()[:2000]
    except Exception as e:
        return -1, str(e)

s, b = call("GET", "/api/user/self")
print("self:", s, b[:300])
s, b = call("GET", "/api/token/?p=0&size=20")
print("tokens:", s, b[:1500])
