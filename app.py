
import os
import secrets
from datetime import datetime, timezone

from fastapi import FastAPI, Header, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

app = FastAPI(title="FX Sentinel AI Auto Trader")

selected_account = "DEMO"
ea_connected = False
ea_account_mode = None
ea_broker = None
last_heartbeat = None


class AccountSelection(BaseModel):
    mode: str


class Heartbeat(BaseModel):
    account_mode: str
    broker: str = "Unknown"


def authenticate(token):
    expected = os.getenv("EA_API_TOKEN", "")
    if not expected:
        raise HTTPException(503, "EA_API_TOKEN is not configured")
    if not secrets.compare_digest(token or "", expected):
        raise HTTPException(401, "Invalid EA token")


@app.get("/api/health")
def health():
    return {
        "status": "online",
        "app": "FX Sentinel AI Auto Trader",
        "version": "0.2",
        "ea_connected": ea_connected,
        "trading_enabled": False
    }


@app.get("/api/status")
def status():
    return {
        "connection": "CONNECTED" if ea_connected else "NOT CONNECTED",
        "platform": "MT4",
        "risk_percent": 0.75,
        "selected_account": selected_account,
        "ea_account_mode": ea_account_mode,
        "account_matches": (
            ea_connected and ea_account_mode == selected_account
        ),
        "broker": ea_broker,
        "last_heartbeat": last_heartbeat,
        "trading_enabled": False
    }


@app.post("/api/account")
def select_account(selection: AccountSelection):
    global selected_account

    mode = selection.mode.upper()
    if mode not in ["DEMO", "LIVE"]:
        raise HTTPException(400, "Choose DEMO or LIVE")

    selected_account = mode

    return {
        "success": True,
        "selected_mode": mode,
        "message": "Selection saved. MT4 must verify the actual account.",
        "trading_enabled": False
    }


@app.post("/api/ea/heartbeat")
def ea_heartbeat(
    data: Heartbeat,
    authorization: str = Header(default="")
):
    global ea_connected, ea_account_mode, ea_broker, last_heartbeat

    token = authorization.removeprefix("Bearer ").strip()
    authenticate(token)

    mode = data.account_mode.upper()
    if mode not in ["DEMO", "LIVE"]:
        raise HTTPException(400, "Invalid MT4 account mode")

    ea_connected = True
    ea_account_mode = mode
    ea_broker = data.broker
    last_heartbeat = datetime.now(timezone.utc).isoformat()

    matches = mode == selected_account

    return {
        "authenticated": True,
        "ea_connected": True,
        "selected_account": selected_account,
        "actual_account": mode,
        "account_matches": matches,
        "trading_enabled": False,
        "message": (
            "Account matches. Trading is still disabled pending testing."
            if matches else
            "ACCOUNT MISMATCH. Trading must remain disabled."
        )
    }


@app.get("/", response_class=HTMLResponse)
def dashboard():
    return """
<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#090512">
<title>FX Sentinel AI Auto Trader</title>
<style>
*{box-sizing:border-box}
body{margin:0;padding:20px;background:#090512;color:white;font-family:Arial}
h1{color:#c084fc;font-size:25px}
.sub{color:#aaa;font-size:12px}
.card{background:#160e25;border:1px solid #513078;border-radius:15px;padding:20px;margin:16px 0}
h2{font-size:15px;color:#e9d5ff}
.status{color:#ffbd59;font-weight:bold}
.value{font-size:27px;color:#f5d76e;font-weight:bold}
.small{font-size:12px;color:#aaa;line-height:1.6}
.buttons{display:flex;gap:10px}
button{flex:1;padding:15px;border:1px solid #68408d;border-radius:10px;background:#241334;color:white;font-weight:bold}
button.selected{background:#7135a5;border:2px solid #e9d5ff}
.save{width:100%;margin-top:14px;background:#7135a5}
footer{text-align:center;color:#777;font-size:11px;margin:30px 0}
</style>
</head>
<body>
<h1>FX SENTINEL AI</h1>
<div class="sub">AUTOMATED TRADING CONTROL • VERSION 0.2</div>

<div class="card">
<h2>SELECT TRADING ACCOUNT</h2>
<div class="buttons">
<button id="demo" class="selected" onclick="choose('DEMO')">DEMO</button>
<button id="live" onclick="choose('LIVE')">LIVE</button>
</div>
<p class="status" id="selection">DEMO SELECTED</p>
<button class="save" onclick="saveMode()">SAVE ACCOUNT SELECTION</button>
<p class="small" id="message">Select your account mode.</p>
</div>

<div class="card">
<h2>MT4 CONNECTION</h2>
<div class="status" id="connection">NOT CONNECTED</div>
<p class="small" id="accountCheck">Waiting for authenticated MT4 heartbeat.</p>
<p class="small" id="broker"></p>
<button onclick="refreshStatus()">REFRESH CONNECTION</button>
</div>

<div class="card">
<h2>RISK PER TRADE</h2>
<div class="value">0.75%</div>
<p class="small">Initial risk preference. Actual risk depends on execution.</p>
</div>

<div class="card">
<h2>TRADING ENGINE</h2>
<div class="status">DISABLED</div>
<p class="small">Automated trading remains disabled while the MT4 bridge is tested.</p>
</div>

<div class="card">
<h2>SMC SCALPING STRATEGY</h2>
<p>Order Blocks • Fair Value Gaps • CHOCH</p>
<p class="small">Supply and Demand • Liquidity Sweeps</p>
</div>

<footer>FX SENTINEL AI • PRIVATE TRADING PROJECT</footer>

<script>
let selected = "DEMO";

function choose(mode){
 selected = mode;
 document.getElementById("demo").classList.toggle("selected",mode==="DEMO");
 document.getElementById("live").classList.toggle("selected",mode==="LIVE");
 document.getElementById("selection").textContent=mode+" SELECTED";
 document.getElementById("message").textContent="Press SAVE to submit "+mode+".";
}

async function saveMode(){
 const message=document.getElementById("message");
 message.textContent="Saving...";
 try{
  const response=await fetch("/api/account",{
   method:"POST",
   headers:{"Content-Type":"application/json"},
   body:JSON.stringify({mode:selected})
  });
  const data=await response.json();
  message.textContent=data.message;
  await refreshStatus();
 }catch(error){
  message.textContent="Could not save selection.";
 }
}

async function refreshStatus(){
 try{
  const response=await fetch("/api/status");
  const data=await response.json();
  document.getElementById("connection").textContent=data.connection;
  document.getElementById("accountCheck").textContent=
   data.ea_connected
   ? "Selected: "+data.selected_account+" | MT4 account: "+data.ea_account_mode+
     " | Match: "+(data.account_matches?"YES":"NO")
   : "Waiting for authenticated MT4 heartbeat.";
  document.getElementById("broker").textContent=
   data.broker ? "Broker: "+data.broker : "";
 }catch(error){
  document.getElementById("connection").textContent="STATUS UNAVAILABLE";
 }
}
refreshStatus();
</script>
</body>
</html>
"""


