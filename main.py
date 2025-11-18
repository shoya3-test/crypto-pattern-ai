import ccxt
import mplfinance as mpf
import pandas as pd
import ccxt.async_support as ccxt  # ← これだけ変更！！
import mplfinance as mpf
import pandas as pd
import matplotlib.pyplot as plt
import asyncio
from datetime import datetime
import json
import urllib.request
from inference_sdk import InferenceHTTPClient

# 以下は全部同じ
BINANCE_API = "GXOFmHzeDweUvTyKTKMBB9rrzppdT8JfI2sA2DMIoi1vRwIcNYq0MuILjjosgJdk"
BINANCE_SECRET = "gdJH1P5zntZAaM57CyTxh1FqEdLkAsU3NfW9oS27wOIvLj6X69nwZRk7iPPLswqX"
DISCORD_WEBHOOK = "https://discord.com/api/webhooks/1439613044500988035/eIPsoxp1oLXILKq31_yCjQSclx2x_KbFtoJ0SQi4fk-L194u3YPo-jyKHeEuwBCpdtNY"

client = InferenceHTTPClient(
    api_url="https://detect.roboflow.com",
    api_key="PDPyKEPUZM11Dgka47SI"
)

def send(msg):
    try:
        urllib.request.urlopen(urllib.request.Request(
            DISCORD_WEBHOOK,
            data=json.dumps({"content": msg}).encode(),
            headers={"Content-Type": "application/json"},
            method="POST"
        ))
    except: pass

async def run():
    exchange = ccxt.binance({
        'apiKey': BINANCE_API,
        'secret': BINANCE_SECRET,
        'enableRateLimit': True,
    })
    send("AI自動売買 起動完了！！（ccxt版）1秒ごとに監視開始")

    while True:
        try:
            ohlcv = await exchange.watch_ohlcv('BTC/USDT', '1s', limit=200)
            # 以下全部同じ！！（省略）
            df = pd.DataFrame(ohlcv, columns=['t','o','h','l','c','v'])
            df['t'] = pd.to_datetime(df['t'], unit='ms')
            df.set_index('t', inplace=True)

            plt.figure(figsize=(12,8))
            mpf.plot(df.tail(150), type='candle', style='binance', axisoff=True)
            plt.savefig('chart.png', bbox_inches='tight', dpi=150, facecolor='black')
            plt.close()

            result = client.infer("chart.png", model_id="crypto-robo/find-charts-2-v6hpn")
            patterns = [p['class'] for p in result.get('predictions',[]) if p['confidence']>0.7]

            if patterns:
                msg = f"パターン発見！！\n{patterns}\n買い注文実行"
                send(msg)
                print(msg)
                await exchange.create_market_buy_order('BTC/USDT', 0.001)

            await asyncio.sleep(1)

        except Exception as e:
            send(f"エラー: {e}")
            await asyncio.sleep(5)

    await exchange.close()

asyncio.run(run())