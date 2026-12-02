
#property strict
#property version "0.20"
#property description "FX Sentinel AI MT4 Connection Bridge"

input string ServerURL = "https://de-alligator-2-0.onrender.com";
input string EA_API_TOKEN = "PASTE_YOUR_PRIVATE_TOKEN_HERE";
input int HeartbeatSeconds = 30;

string GetAccountMode()
{
   long mode = AccountInfoInteger(ACCOUNT_TRADE_MODE);

   if(mode == ACCOUNT_TRADE_MODE_DEMO)
      return "DEMO";

   if(mode == ACCOUNT_TRADE_MODE_REAL)
      return "LIVE";

   return "UNKNOWN";
}

void SendHeartbeat()
{
   if(EA_API_TOKEN == "PASTE_YOUR_PRIVATE_TOKEN_HERE" ||
      StringLen(EA_API_TOKEN) < 32)
   {
      Print("FX Sentinel: Configure your private API token.");
      return;
   }

   string url = ServerURL + "/api/ea/heartbeat";

   string mode = GetAccountMode();
   string broker = AccountCompany();

   string body =
      "{\"account_mode\":\"" + mode +
      "\",\"broker\":\"" + broker + "\"}";

   char postData[];
   char result[];
   string responseHeaders;

   StringToCharArray(body, postData, 0, WHOLE_ARRAY, CP_UTF8);
   ArrayResize(postData, ArraySize(postData) - 1);

   string headers =
      "Content-Type: application/json\r\n"
      "Authorization: Bearer " + EA_API_TOKEN + "\r\n";

   ResetLastError();

   int response = WebRequest(
      "POST",
      url,
      headers,
      10000,
      postData,
      result,
      responseHeaders
   );

   if(response == -1)
   {
      Print("FX Sentinel connection error: ", GetLastError());
      Print("Check MT4 WebRequest allowed URLs.");
      return;
   }

   string responseText = CharArrayToString(result, 0, -1, CP_UTF8);

   Print("FX Sentinel HTTP response: ", response);
   Print("FX Sentinel server: ", responseText);

   if(response == 200)
      Print("FX Sentinel heartbeat sent. Trading remains disabled.");
}

int OnInit()
{
   Print("FX Sentinel MT4 Bridge starting.");

   EventSetTimer(MathMax(HeartbeatSeconds, 10));

   SendHeartbeat();

   return INIT_SUCCEEDED;
}

void OnTimer()
{
   SendHeartbeat();
}

void OnDeinit(const int reason)
{
   EventKillTimer();
   Print("FX Sentinel MT4 Bridge stopped.");
}

void OnTick()
{
   // Connection bridge only. No trades are opened.
}
