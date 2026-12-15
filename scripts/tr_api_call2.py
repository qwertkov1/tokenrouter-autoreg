import re, json, urllib.request

hdr = open(r"C:/Users/Administrator/tmp/tokenrouter/tr_hdr.txt", encoding="utf-8", errors="replace").read()
cookies = re.findall(r'[Ss]et-[Cc]ookie:\s*([^\r\n]+)', hdr)
pairs = [c.split(';')[0].strip() for c in cookies]
cookie_hdr = '; '.join(pairs)
# also grab cliToken from login json
lj = json.load(open(r"C:/Users/Administrator/tmp/tokenrouter/tr_login.json"))
cli = lj['data']['cliToken']

BASE = "https://tokenrouter-backend-api.tokenrouter.com/backend-api"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0.0.0 Safari/537.36"

def call(path, headers):
    req = urllib.request.Request(BASE + path, headers={**headers, "User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.status, r.read().decode()[:1200]
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()[:400]
    except Exception as e:
        return -1, str(e)

tests = {
 "cookie+user": {"Cookie": cookie_hdr, "New-Api-User": "31407"},
 "cookie+auth": {"Cookie": cookie_hdr, "Authorization": "Bearer " + cli},
 "cookie only": {"Cookie": cookie_hdr},
 "session=cli": {"Cookie": "session=" + cli, "New-Api-User": "31407"},
 "auth cli": {"Authorization": "Bearer " + cli, "New-Api-User": "31407"},
}
for name, h in tests.items():
    s, b = call("/api/user/self", h)
    print(name, "->", s, b[:150].replace("\n"," "))
