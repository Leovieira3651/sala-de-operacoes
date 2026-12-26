import json, urllib.request
from datetime import datetime, timezone, timedelta

PARES = ["BTCUSDT", "ETHUSDT", "SOLUSDT"]

def velas(par):
    url = f"https://data-api.binance.vision/api/v3/klines?symbol={par}&interval=1h&limit=50"
    with urllib.request.urlopen(url, timeout=20) as r:
        return json.load(r)[:-1]  # ignora a vela ainda aberta

def media(v, n):
    return sum(v[-n:]) / n

try:
    ops = json.load(open("operacoes.json", encoding="utf-8"))
except FileNotFoundError:
    ops = []

for par in PARES:
    k = velas(par)
    fech = [float(x[4]) for x in k]
    maxima, minima = float(k[-1][2]), float(k[-1][3])
    vela = k[-1][0]
    aberta = next((o for o in ops if o.get("par") == par and o["status"] == "Aberta"), None)
    if aberta:
        if vela > aberta["vela"]:
            stop, alvo = float(aberta["stop"]), float(aberta["alvo"])
            compra = aberta["lado"] == "Compra"
            if (minima <= stop) if compra else (maxima >= stop):
                aberta["status"] = "Encerrada no stop"
            elif (maxima >= alvo) if compra else (minima <= alvo):
                aberta["status"] = "Encerrada no alvo"
        continue
    antes = media(fech[:-1], 9) - media(fech[:-1], 21)
    agora = media(fech, 9) - media(fech, 21)
    if antes <= 0 < agora:
        lado, s = "Compra", 1
    elif antes >= 0 > agora:
        lado, s = "Venda", -1
    else:
        continue
    p = fech[-1]
    hora = datetime.now(timezone(timedelta(hours=-3))).strftime("%d/%m %H:%M")
    ops.insert(0, {"par": par, "vela": vela, "ativo": par, "mercado": "Cripto (simulação)",
                   "lado": lado, "entrada": f"{p:.2f}", "stop": f"{p*(1-0.02*s):.2f}",
                   "alvo": f"{p*(1+0.04*s):.2f}", "status": "Aberta", "hora": hora})

with open("operacoes.json", "w", encoding="utf-8") as f:
    json.dump(ops[:30], f, ensure_ascii=False, indent=2)
