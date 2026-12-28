import unittest,threading,urllib.request,json
from http.server import HTTPServer,BaseHTTPRequestHandler,ThreadingHTTPServer
from agent import plan,demo,live_transcribe
from server import Handler
class Tests(unittest.TestCase):
 def test_valid(self):self.assertEqual(demo("reminder")["decision"]["status"],"DRAFT")
 def test_financial(self):self.assertEqual(demo("unsafe")["decision"]["status"],"BLOCKED")
 def test_low_word(self):self.assertEqual(plan("create a reminder to check the shipment tomorrow",.99,[.40,.99])["status"],"REVIEW")
 def test_negation(self):self.assertEqual(plan("do not create a reminder to check the shipment tomorrow",.99,[.99])["status"],"REVIEW")
 def test_invalid_conf(self):self.assertEqual(plan("hello",float("nan"),[.99])["status"],"REVIEW")
 def test_unknown(self):
  with self.assertRaises(ValueError):demo("../secret")
 def test_contract(self):
  class H(BaseHTTPRequestHandler):
   def do_POST(self):
    self.server.path_seen=self.path; self.server.audio=self.rfile.read(int(self.headers["Content-Length"]))
    d={"metadata":{"request_id":"MOCK"},"results":{"channels":[{"alternatives":[{"transcript":"Create a reminder to check the shipment tomorrow","confidence":.96,"words":[{"confidence":.97}]}]}]}}
    b=json.dumps(d).encode();self.send_response(200);self.end_headers();self.wfile.write(b)
   def log_message(self,*x):pass
  s=HTTPServer(("127.0.0.1",0),H);t=threading.Thread(target=s.serve_forever,daemon=True);t.start()
  try:
   x=live_transcribe("reminder","http://127.0.0.1:"+str(s.server_port));self.assertEqual(x["decision"]["status"],"DRAFT");self.assertTrue(s.audio.startswith(b"RIFF"));self.assertIn("/v1/listen",s.path_seen)
  finally:s.shutdown();s.server_close();t.join()
 def test_http(self):
  s=ThreadingHTTPServer(("127.0.0.1",0),Handler);t=threading.Thread(target=s.serve_forever,daemon=True);t.start();u=f"http://127.0.0.1:{s.server_port}"
  try:
   with urllib.request.urlopen(u+"/") as r:self.assertIn(b"VoicePilot",r.read())
   with urllib.request.urlopen(u+"/samples/reminder.wav") as r:self.assertTrue(r.read().startswith(b"RIFF"))
   req=urllib.request.Request(u+"/review",data=b'{"sample":"unsafe"}')
   with urllib.request.urlopen(req) as r:self.assertEqual(json.load(r)["decision"]["status"],"BLOCKED")
   with urllib.request.urlopen(u+"/health") as r:self.assertEqual(json.load(r)["live_receipts"],0)
  finally:s.shutdown();s.server_close();t.join()
