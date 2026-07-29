import time
from datetime import datetime

import yaml

from src.feeder import Feeder
from src.notifier import Notifier
from src.strategy import build_strategy
from src.trade_cal import is_trading_time, next_open_in


def load_config(path: str = "config.yaml") -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def wait_for_open(feeder: Feeder, notifier: Notifier) -> None:
    while True:
        if is_trading_time():
            return
        secs = next_open_in()
        if secs is None or secs < 0:
            now = datetime.now()
            if now.weekday() >= 5:
                print(f"[{now:%Y-%m-%d %H:%M:%S}] 周末休市，明天见。", flush=True)
                time.sleep(60 * 60)
                continue
            print(f"[{now:%Y-%m-%d %H:%M:%S}] 已收盘，等待次日开盘...", flush=True)
            time.sleep(60)
            continue
        print(f"[{datetime.now():%H:%M:%S}] 非交易时段，距离开盘 {secs // 60} 分钟。", flush=True)
        time.sleep(min(secs, 60))


def run() -> None:
    cfg = load_config()
    stocks: list[str] = cfg["stocks"]
    interval: int = cfg.get("interval", 120)
    strat_cfg: dict = cfg.get("strategy", {})

    feeder = Feeder()
    notifier = Notifier()
    strategies = [
        build_strategy(strat_cfg.get("name", "ma5_break"), code, notifier, **{
            k: v for k, v in strat_cfg.items() if k != "name"
        })
        for code in stocks
    ]

    print("=" * 60, flush=True)
    print(f"盯盘启动：{datetime.now():%Y-%m-%d %H:%M:%S}", flush=True)
    print(f"股票池: {stocks}", flush=True)
    print(f"策略: {strat_cfg.get('name')}  参数: {strat_cfg}", flush=True)
    print(f"查询间隔: {interval} 秒", flush=True)
    print("=" * 60, flush=True)

    wait_for_open(feeder, notifier)

    while True:
        if not is_trading_time():
            print(f"[{datetime.now():%H:%M:%S}] 午休 / 收盘，重置策略触发状态。", flush=True)
            for s in strategies:
                s.reset()
            wait_for_open(feeder, notifier)
            continue

        ts = datetime.now()
        print(f"\n--- [{ts:%Y-%m-%d %H:%M:%S}] 轮询开始 ---", flush=True)
        for s in strategies:
            try:
                quote = feeder.get_quote(s.code)
                history = feeder.get_daily_kline(s.code, count=max(s.params.get("ma_period", 5), 5))
                s.on_snapshot(quote, history)
            except Exception as e:
                print(f"[{s.code}] 错误: {e}", flush=True)

        print(f"--- 轮询结束，{interval} 秒后下一次 ---\n", flush=True)
        time.sleep(interval)


if __name__ == "__main__":
    try:
        run()
    except KeyboardInterrupt:
        print("\n用户中断，退出。", flush=True)
