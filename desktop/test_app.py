import json,shutil,tempfile,threading,unittest,pathlib,urllib.request as u,urllib.error
import server as s
class T(unittest.TestCase):
    def setUp(self):
        s.D=pathlib.Path(tempfile.mkdtemp());s.SESS.clear();s.init()
        self.v=s.ThreadingHTTPServer(("127.0.0.1",0),s.S);threading.Thread(target=self.v.serve_forever,daemon=True).start()
    def tearDown(self): self.v.shutdown();self.v.server_close();shutil.rmtree(s.D)
    def call(self,p,b=None,c=""):
        req=u.Request(f"http://127.0.0.1:{self.v.server_port}/api/{p}",None if b is None else json.dumps(b).encode(),{"Content-Type":"application/json","Cookie":c})
        try: r=u.urlopen(req)
        except urllib.error.HTTPError as e: return e.code,""
        return r.status,(r.headers["Set-Cookie"] or "").split(";")[0]
    def test_roles(self):
        a={"email":"a@x.tn","password":"password-1"};n={"email":"n@x.tn","password":"password-2"}
        admin=self.call("login",a)[1];self.assertEqual(self.call("user",n,admin)[0],200)
        an=self.call("login",n)[1]
        self.assertEqual(self.call("simulate",{},an)[0],200)
        self.assertEqual(self.call("site",{},an)[0],403)
        self.assertEqual(self.call("user",n,an)[0],403)
    def test_refus(self):
        self.assertEqual(self.call("data")[0],401)
        self.assertEqual(self.call("login",{"email":"a@x.tn","password":"court"})[0],400)
    def test_regles(self):
        self.assertEqual(s.classify(443,9000,0)[0],"DDoS")
        self.assertEqual(s.classify(22,10,40)[0],"Brute Force")
        self.assertIsNone(s.classify(443,10,0))
class ML(unittest.TestCase):
    def test_pipeline(self):
        import ml
        t=pathlib.Path(tempfile.mkdtemp())
        rows="".join(f"80,{i},BENIGN\n80,{i+1000},DDoS\n" for i in range(100))
        (t/"f.csv").write_text(" Destination Port, Flow Duration, Label\n"+rows)
        ml.train(t,t,frac=1.0)
        self.assertEqual(ml.predict(" Destination Port, Flow Duration\n80,1050\n",t/"model.joblib"),["DDoS"])
if __name__=="__main__": unittest.main()
