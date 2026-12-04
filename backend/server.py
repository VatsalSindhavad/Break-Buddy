"""Local sample-match API for Break Buddy. Standard-library Python only."""
from http.server import BaseHTTPRequestHandler, HTTPServer
from threading import Lock
from urllib.parse import urlparse
from os import environ
import json

TARGET=181
OPPONENT_SCORE="180/6 · 20 overs"
INITIAL={"runs":132,"wickets":4,"balls":92}
EVENTS=[
 {"runs":0,"label":"·","text":"Dot ball. Bowler keeps the pressure on.","kind":"","important":False},
 {"runs":1,"label":"1","text":"Worked away for a single. The chase keeps moving.","kind":"","important":False},
 {"runs":2,"label":"2","text":"Good running between the wickets: two more.","kind":"","important":False},
 {"runs":4,"label":"4","text":"A boundary! The required rate drops and momentum shifts.","kind":"boundary","important":True},
 {"runs":0,"label":"W","text":"WICKET! A big moment: the set batter is gone.","kind":"wicket","important":True},
 {"runs":1,"label":"1","text":"New batter gets off strike with a single.","kind":"","important":False},
 {"runs":6,"label":"6","text":"SIX! That changes the equation in a flash.","kind":"boundary","important":True},
 {"runs":0,"label":"·","text":"Dot ball to finish the over.","kind":"","important":False},
 {"runs":1,"label":"1","text":"A quiet single to start the next over.","kind":"","important":False},
 {"runs":0,"label":"W","text":"WICKET! Another twist in the chase.","kind":"wicket","important":True},
]
state=dict(INITIAL); history=[]; event_index=0; lock=Lock()

def snapshot():
    balls_left=max(0,120-state["balls"]); runs_needed=max(0,TARGET-state["runs"])
    required_rate=runs_needed*6/balls_left if balls_left else 99.0
    finished=state["runs"]>=TARGET or state["balls"]>=120 or state["wickets"]>=10
    if state["runs"]>=TARGET:
        result=f"Bangladesh win by {10-state['wickets']} wickets."
    elif finished:
        result=f"India win by {TARGET-state['runs']-1} runs."
    else:
        result=""
    # A simple, visible match-pressure estimate. It reads the current chase only;
    # it does not pretend to predict the next ball or a safe time to leave.
    pressure=3 if required_rate>=13 else 2 if required_rate>=10 else 1 if required_rate>8 else 0
    pressure += 3 if state["wickets"]>=7 else 1 if state["wickets"]>=5 else 0
    pressure += int(balls_left<=18)
    risk="high" if pressure>=5 else "medium" if pressure>=2 else "low"
    if finished:
        advice=result+" The sample innings ends here, at 20 overs at the latest."
        title="Innings complete"; window_title="Final result"
    elif risk=="high":
        advice=f"They need {runs_needed} from {balls_left} balls with {10-state['wickets']} wickets left. This is a tense phase; if you step away, keep an alert on. A key moment can happen on any ball."
        title="A tense phase — stay close"; window_title="High match pressure"
    elif risk=="medium":
        advice=f"They need {runs_needed} from {balls_left} balls at {required_rate:.2f} an over. The chase is competitive, so take a short break only if your moment alerts are on."
        title="A short break, alerts on"; window_title="Competitive chase"
    else:
        advice=f"They need {runs_needed} from {balls_left} balls at {required_rate:.2f} an over, with {10-state['wickets']} wickets left. Current pressure is lower, though the next ball is never predictable."
        title="A calmer score state"; window_title="Lower match pressure"
    return {**state,"target":TARGET,"opponentScore":OPPONENT_SCORE,"ballsLeft":balls_left,"runsNeeded":runs_needed,"requiredRate":required_rate,"risk":risk,"finished":finished,"result":result,"adviceTitle":title,"advice":advice,"windowTitle":window_title,"recent":history[-6:]}

class Handler(BaseHTTPRequestHandler):
    def send_json(self,data,status=200):
        body=json.dumps(data).encode(); self.send_response(status); self.send_header("Content-Type","application/json; charset=utf-8"); self.send_header("Content-Length",str(len(body))); self.send_header("Cache-Control","no-store"); self.end_headers(); self.wfile.write(body)
    def do_GET(self):
        path=urlparse(self.path).path
        if path=="/health":
            return self.send_json({"status":"ok"})
        if path=="/api/match":
            with lock: return self.send_json(snapshot())
        self.send_json({"error":"not found"},404)
    def do_POST(self):
        global state,history,event_index
        path=urlparse(self.path).path
        with lock:
            if path=="/api/next-ball":
                if state["balls"]>=120 or state["runs"]>=TARGET or state["wickets"]>=10:
                    return self.send_json(snapshot())
                event=EVENTS[event_index%len(EVENTS)]; event_index+=1; state["balls"]+=1; state["runs"]+=event["runs"]
                if event["kind"]=="wicket": state["wickets"]+=1
                history.append(event); return self.send_json(snapshot())
            if path=="/api/reset":
                state=dict(INITIAL); history=[]; event_index=0; return self.send_json(snapshot())
        self.send_json({"error":"not found"},404)
    def log_message(self,fmt,*args): print(f"[Break Buddy API] {self.address_string()} - {fmt % args}")

if __name__=="__main__":
    host=environ.get("HOST","127.0.0.1")
    port=int(environ.get("PORT","8000"))
    print(f"Break Buddy Python API listening at http://{host}:{port}")
    HTTPServer((host,port),Handler).serve_forever()
