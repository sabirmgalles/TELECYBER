import csv,io,json,random,sqlite3,secrets,hashlib,ipaddress,webbrowser,datetime as dt
from http.server import BaseHTTPRequestHandler as H,ThreadingHTTPServer
from pathlib import Path
D=Path(__file__).parent; PORT=8765; SESS={}
ATT={"DDoS":"Activer le filtrage anti-DDoS","Brute Force":"Bloquer l'IP, imposer MFA","Port Scan":"Bloquer au pare-feu","Malware":"Isoler l'hôte","Suspicious":"Vérifier manuellement"}
def q(s,a=()):
    c=sqlite3.connect(D/"telecyber.db");c.row_factory=sqlite3.Row
    with c: r=[dict(x) for x in c.execute(s,a)]
    c.close();return r
def classify(port,pps,fails):
    if pps>5000: return "DDoS","CRITICAL"
    if fails>10: return "Brute Force","HIGH"
    if port in(4444,6667,31337): return "Malware","HIGH"
    if pps>800: return "Suspicious","MEDIUM"
    if port in(21,23,3389): return "Port Scan","LOW"
def add(src,dst,port,pps,fails):
    ipaddress.ip_address(src);ipaddress.ip_address(dst)
    k=classify(int(port),int(pps),int(fails))
    if k: q("insert into incidents(ts,src,dst,type,severity,status,action) values(?,?,?,?,?,'NEW',?)",(dt.datetime.now().isoformat(" ","seconds"),src,dst,*k,ATT[k[0]]))
def event(attack):
    r=random.randint
    p,n,f=random.choice([(443,9000,0),(22,50,40),(4444,90,0),(80,1500,0),(23,20,0)]) if attack else (443,r(5,300),0)
    return [f"203.0.113.{r(1,254)}",f"10.0.0.{r(1,254)}",p,n,f]
def init():
    q("create table if not exists users(email text primary key,salt blob,hash blob)")
    if "role" not in [c["name"] for c in q("pragma table_info(users)")]: q("alter table users add column role text default 'admin'")
    q("create table if not exists sites(id integer primary key,code text unique,name text,tech text,status text,lat real,lon real)")
    q("create table if not exists incidents(id integer primary key,ts,src,dst,type,severity,status,action)")
    if not q("select 1 from sites limit 1"):
        for i,(n,a,o) in enumerate([("Tunis",36.8,10.18),("Sfax",34.74,10.76),("Sousse",35.83,10.6),("Gafsa",34.43,8.78),("Bizerte",37.27,9.87),("Gabès",33.88,10.1)],1):
            q("insert into sites(code,name,tech,status,lat,lon) values(?,?,?,?,?,?)",(f"TN-{i:03}",n,"5G" if i<3 else "4G","DEGRADED" if i==4 else "ACTIVE",a,o))
        for i in range(25): add(*event(True))
def kdf(p,s): return hashlib.pbkdf2_hmac("sha256",p.encode(),s,200000)
class S(H):
    def log_message(self,*a): pass
    def out(self,d,code=200,type="application/json",cookie=None):
        b=d if isinstance(d,bytes) else json.dumps(d).encode()
        self.send_response(code);self.send_header("Content-Type",type)
        if cookie: self.send_header("Set-Cookie",f"s={cookie}; HttpOnly; SameSite=Strict; Path=/")
        self.end_headers();self.wfile.write(b)
    def auth(self): return next((v for t,v in SESS.items() if f"s={t}" in self.headers.get("Cookie","")),None)
    def do_GET(self):
        if self.path=="/": return self.out((D/"index.html").read_bytes(),type="text/html; charset=utf-8")
        if self.path=="/api/state": return self.out({"setup":not q("select 1 from users"),"auth":bool(self.auth())})
        if self.path=="/api/data" and self.auth():
            return self.out({"role":self.auth(),"sites":q("select * from sites"),"incidents":q("select * from incidents order by id desc limit 300")})
        self.out({"error":"Non autorisé"},401)
    def do_POST(self):
        try:
            if self.headers.get("Content-Type")!="application/json": raise ValueError("Format refusé")
            n=int(self.headers.get("Content-Length",0))
            if n>2_000_000: raise ValueError("Fichier trop grand")
            d=json.loads(self.rfile.read(n))
            if self.path=="/api/login":
                u=q("select * from users")
                if not u:
                    if len(d["password"])<8: raise ValueError("Mot de passe: 8 caractères minimum")
                    s=secrets.token_bytes(16);q("insert into users(email,salt,hash,role) values(?,?,?,'admin')",(d["email"],s,kdf(d["password"],s)));role="admin"
                else:
                    x=next((x for x in u if x["email"]==d["email"]),None)
                    if not x or not secrets.compare_digest(kdf(d["password"],x["salt"]),x["hash"]): raise ValueError("Email ou mot de passe incorrect")
                    role=x["role"]
                t=secrets.token_hex(24);SESS[t]=role;return self.out({},cookie=t)
            if not self.auth(): return self.out({"error":"Non autorisé"},401)
            if self.path in("/api/site","/api/user") and self.auth()!="admin": return self.out({"error":"Réservé à l'admin"},403)
            if self.path=="/api/user":
                if len(d["password"])<8 or "@" not in d["email"]: raise ValueError("Email valide et mot de passe de 8 caractères requis")
                s=secrets.token_bytes(16);q("insert into users(email,salt,hash,role) values(?,?,?,'analyst')",(d["email"],s,kdf(d["password"],s)))
            elif self.path=="/api/simulate":
                for i in range(10): add(*event(random.random()<.5))
            elif self.path=="/api/import":
                if "Destination Port" in d["csv"].split("\n")[0]:
                    import ml
                    for k in [k for k in ml.predict(d["csv"]) if k!="BENIGN"][:500]:
                        q("insert into incidents(ts,src,dst,type,severity,status,action) values(?,'n/a','n/a',?,'HIGH','NEW','Vérifier (détection ML)')",(dt.datetime.now().isoformat(" ","seconds"),k))
                else:
                    for r in csv.DictReader(io.StringIO(d["csv"])): add(r["src"],r["dst"],r["port"],r["pps"],r["fails"])
            elif self.path=="/api/status" and d["status"] in("NEW","INVESTIGATING","RESOLVED"):
                q("update incidents set status=? where id=?",(d["status"],d["id"]))
            elif self.path=="/api/site":
                q("insert into sites(code,name,tech,status,lat,lon) values(?,?,?,'ACTIVE',?,?)",(d["code"],d["name"],d["tech"],float(d["lat"]),float(d["lon"])))
            else: raise ValueError("Requête inconnue")
            self.out({})
        except Exception as e: self.out({"error":str(e)},400)
if __name__=="__main__":
    url=f"http://127.0.0.1:{PORT}"
    try: srv=ThreadingHTTPServer(("127.0.0.1",PORT),S)
    except OSError: webbrowser.open(url);raise SystemExit
    init();webbrowser.open(url);srv.serve_forever()
