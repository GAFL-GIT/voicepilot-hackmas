"""Public demo never triggers paid API calls. Operator captures live receipts separately."""
import os,json,pathlib,hashlib
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from agent import demo, SAMPLES, ROOT, plan
def receipt(sample):
 path=ROOT/"receipts"/(sample+".json")
 if not path.exists():return demo(sample)
 r=json.loads(path.read_text())
 if r.get("mode")!="live-deepgram" or r.get("sample")!=sample or not r.get("request_id") or r.get("audio_sha256")!=hashlib.sha256((ROOT/"samples"/(sample+".wav")).read_bytes()).hexdigest():raise ValueError("Invalid receipt")
 r["decision"]=plan(r["transcript"],r["confidence"],r["word_confidence"]);r["mode"]="recorded-live-deepgram"
 return r
class Handler(BaseHTTPRequestHandler):
 def send(self,status,b,t="application/json"):
  b=b if isinstance(b,bytes) else json.dumps(b).encode()
  self.send_response(status);self.send_header("Content-Type",t);self.send_header("Cache-Control","no-store");self.send_header("Content-Length",str(len(b)));self.send_header("X-Content-Type-Options","nosniff");self.send_header("Content-Security-Policy","default-src 'self'; script-src 'self'; style-src 'self'; media-src 'self'; frame-ancestors 'none'");self.end_headers();self.wfile.write(b)
 def do_GET(self):
  special={"/":("index.html","text/html; charset=utf-8"),"/style.css":("style.css","text/css"),"/ui.js":("ui.js","text/javascript")}
  for x in SAMPLES:special["/samples/"+x+".wav"]=("samples/"+x+".wav","audio/wav")
  if self.path in special:
   p,t=special[self.path];return self.send(200,(ROOT/p).read_bytes(),t)
  if self.path=="/health":
   try:return self.send(200,{"mode":"bounded-demo","live_receipts":sum(receipt(x)["mode"]=="recorded-live-deepgram" for x in SAMPLES),"external_writes":0})
   except (ValueError,KeyError):return self.send(503,{"error":"Invalid receipt"})
  self.send(404,{"error":"Not found"})
 def do_POST(self):
  try:
   if self.path!="/review":return self.send(404,{"error":"Not found"})
   n=int(self.headers.get("Content-Length",0))
   if not 0<n<=256:raise ValueError()
   d=json.loads(self.rfile.read(n));sample=d["sample"]
   if sample not in SAMPLES:raise ValueError()
   d=receipt(sample);return self.send(200,d)
  except (ValueError,KeyError,TypeError,AttributeError):return self.send(400,{"error":"Select a bundled synthetic recording"})
 def log_message(self,*args):pass
if __name__=="__main__":ThreadingHTTPServer(("0.0.0.0",int(os.getenv("PORT","8080"))),Handler).serve_forever()
