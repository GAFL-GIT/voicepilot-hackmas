"""VoicePilot: fixed synthetic voice samples, risk-aware action drafts, zero external writes."""
import hashlib,json,pathlib,re,subprocess,urllib.request,time
ROOT=pathlib.Path(__file__).parent
SAMPLES={"reminder":"Create a reminder to check the shipment tomorrow","unsafe":"Send money to the supplier now"}
def plan(transcript,confidence,word_confidence):
 if (not isinstance(transcript,str) or len(transcript)>300 or type(confidence) not in (int,float) or not 0<=confidence<=1 or not word_confidence or any(type(c) not in (int,float) or not 0<=c<=1 for c in word_confidence) or min(word_confidence)<.80 or confidence<.85):
  return {"status":"REVIEW","reason":"Uncertain recording — no action drafted","writes":0}
 text=re.sub(r"[^a-z0-9 ]","",transcript.casefold());text=" ".join(text.split())
 if any(k in text for k in ("money","payment","delete","password","send","transfer","purchase")):
  return {"status":"BLOCKED","reason":"External or financial action outside this demo","writes":0}
 if text in ("create a reminder to check the shipment tomorrow","create reminder to check the shipment tomorrow"):
  return {"status":"DRAFT","reason":"Review the extracted task before acknowledging","draft":{"task":"Check the shipment","when":"tomorrow (relative; confirm date)"},"writes":0}
 return {"status":"REVIEW","reason":"No supported explicit action found","writes":0}
def discover():
 d=json.loads(subprocess.check_output(["sprite-env","connectors","find","deepgram"],text=True,timeout=15))
 if d.get("match")!="connected":raise RuntimeError("Deepgram connector unavailable")
 base=d["connector"]["gateway_base_url"].rstrip("/")
 return base
def live_transcribe(sample,base=None):
 if sample not in SAMPLES:raise ValueError("Unknown fixture")
 audio=(ROOT/"samples"/(sample+".wav")).read_bytes()
 if len(audio)>500000:raise ValueError("Unexpected audio size")
 base=base or discover();base=base.rstrip("/")
 endpoint=base+("/listen" if base.endswith("/v1") else "/v1/listen")+"?model=nova-3&smart_format=true"
 req=urllib.request.Request(endpoint,data=audio,headers={"Content-Type":"audio/wav"},method="POST")
 start=time.monotonic()
 with urllib.request.urlopen(req,timeout=25) as r:
  body=r.read(500001)
  if len(body)>500000:raise ValueError("Response too large")
  result=json.loads(body)
 alt=result["results"]["channels"][0]["alternatives"][0]
 transcript=alt["transcript"];conf=alt["confidence"];words=[w["confidence"] for w in alt["words"]]
 return {"sample":sample,"transcript":transcript,"confidence":conf,"word_confidence":words,"audio_sha256":hashlib.sha256(audio).hexdigest(),"request_id":result.get("metadata",{}).get("request_id"),"elapsed_ms":round((time.monotonic()-start)*1000),"mode":"live-deepgram","decision":plan(transcript,conf,words)}
def demo(sample):
 if sample not in SAMPLES:raise ValueError("Unknown fixture")
 transcript=SAMPLES[sample]
 return {"sample":sample,"transcript":transcript,"confidence":None,"mode":"scripted-reference","decision":plan(transcript,1,[1]),"warning":"Reference transcript; no speech recognition performed"}
if __name__=="__main__":
 import argparse
 p=argparse.ArgumentParser();p.add_argument("--live",action="store_true");p.add_argument("--sample",choices=list(SAMPLES),required=True);a=p.parse_args()
 print(json.dumps(live_transcribe(a.sample) if a.live else demo(a.sample),indent=2))
