
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

app = FastAPI(title="FX Sentinel AI Auto Trader")

class AccountSelection(BaseModel):
    mode: str

@app.get("/api/health")
def health():
    return {
        "status": "online",
        "app": "FX Sentinel AI Auto Trader",
        "version": "0.2",
        "ea_connected": False,
        "trading_enabled": False
    }

@app.get("/api/status")
def status():
    return {
        "connection": "NOT CONNECTED",
        "platform": "MT4",
        "risk_percent": 0.75,
        "account_mode": "DEMO",
        "trading_enabled": False
    }

@app.post("/api/account")
def select_account(selection: AccountSelection):
    mode = selection.mode.upper()

    if mode not in ["DEMO", "LIVE"]:
        return {"success": False, "message": "Invalid account mode"}

    return {
        "success": True,
        "selected_mode": mode,
        "message": "Selection received. MT4 account verification is not connected yet.",
        "trading_enabled": False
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
button:disabled{opacity:.5}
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
<p class="small" id="message">Demo selected. MT4 connection is still pending.</p>
</div>

<div class="card">
<h2>MT4 CONNECTION</h2>
<div class="status">NOT CONNECTED</div>
<p class="small">Waiting for the MT4 Expert Advisor to connect and verify your account.</p>
</div>

<div class="card">
<h2>RISK PER TRADE</h2>
<div class="value">0.75%</div>
<p class="small">Initial risk setting. Actual risk depends on execution.</p>
</div>

<div class="card">
<h2>TRADING ENGINE</h2>
<div class="status">DISABLED</div>
<p class="small">Trading cannot start until the EA verifies the selected broker account and passes safety checks.</p>
<button disabled>START TRADING — NOT CONNECTED</button>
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
 document.getElementById("message").textContent=
 "Press SAVE to submit your "+mode+" selection.";
}

async function saveMode(){
 const message=document.getElementById("message");
 message.textContent="Saving selection...";
 try{
  const response=await fetch("/api/account",{
   method:"POST",
   headers:{"Content-Type":"application/json"},
   body:JSON.stringify({mode:selected})
  });
  const data=await response.json();
  message.textContent=data.message;
 }catch(error){
  message.textContent="Could not save selection. Please try again.";
 }
}
</script>
</body>
</html>
"""
