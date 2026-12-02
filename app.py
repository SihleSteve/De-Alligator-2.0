
from fastapi import FastAPI
from fastapi.responses import HTMLResponse

app = FastAPI(title="FX Sentinel AI Auto Trader")

@app.get("/api/health")
def health():
    return {
        "status": "online",
        "app": "FX Sentinel AI Auto Trader",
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

@app.get("/", response_class=HTMLResponse)
def dashboard():
    return """
<!DOCTYPE html>
<html>
<head>
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#090512">
<title>FX Sentinel AI Auto Trader</title>
<style>
*{box-sizing:border-box}
body{margin:0;padding:20px;background:#090512;color:white;font-family:Arial}
h1{color:#c084fc;font-size:25px}
.sub{color:#aaa;font-size:13px}
.card{background:#160e25;border:1px solid #513078;border-radius:15px;padding:20px;margin:15px 0}
h2{font-size:16px;color:#e9d5ff}
.status{color:#ffbd59;font-weight:bold}
.value{font-size:28px;color:#f5d76e;font-weight:bold}
.small{font-size:12px;color:#aaa;line-height:1.6}
button{width:100%;padding:14px;border:0;border-radius:10px;background:#513078;color:white;font-weight:bold;margin-top:10px}
button:disabled{opacity:.55}
footer{text-align:center;color:#777;font-size:11px;margin:30px 0}
</style>
</head>
<body>
<h1>FX SENTINEL AI</h1>
<div class="sub">AUTOMATED TRADING CONTROL • VERSION 0.2</div>

<div class="card">
<h2>MT4 CONNECTION</h2>
<div class="status">NOT CONNECTED</div>
<p class="small">Waiting for your MT4 Expert Advisor.</p>
</div>

<div class="card">
<h2>ACCOUNT MODE</h2>
<div class="value">DEMO</div>
<p class="small">Demo testing first. Live trading is disabled.</p>
</div>

<div class="card">
<h2>RISK PER TRADE</h2>
<div class="value">0.75%</div>
<p class="small">Initial risk preference. Actual risk depends on execution.</p>
</div>

<div class="card">
<h2>TRADING ENGINE</h2>
<div class="status">NOT CONNECTED</div>
<p class="small">Trading remains disabled until the MT4 connection is installed and tested.</p>
<button disabled>START TRADING — NOT AVAILABLE</button>
<button disabled>STOP TRADING — NOT CONNECTED</button>
</div>

<div class="card">
<h2>MARKET STRATEGY</h2>
<p>SMC SCALPING</p>
<p class="small">Order Blocks • Fair Value Gaps • CHOCH • Supply and Demand • Liquidity Sweeps</p>
</div>

<footer>FX SENTINEL AI • PRIVATE TRADING PROJECT</footer>
</body>
</html>
"""
