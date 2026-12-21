"""Conservative deterministic momentum bot for pumpfun-replay/v2.

Strategy:
- Watch every coin's bonding-curve price (virtual quote / virtual token).
- Enter only coins showing real traction: >=15 trades seen, real quote
  reserves >= 2 SOL (so the 1%-of-reserve order cap allows >=0.02 SOL),
  price up 8%-250% from first sighting (momentum, not yet vertical).
- Stake 0.03 SOL per coin (capped by the size cap), max 5 open (harness cap),
  at most 30 entries total, then stop: fees bleed most bots, and a prize
  needs net PnL > 0, so preserving a small profit beats overtrading.
- Exit on +60% take-profit, -25% stop-loss, or after ~4000 slots held
  (~27 minutes); 30 entries gives 20+ round trips for the guardrail.
- Never re-enter a coin once exited; fully deterministic (no clock/random).
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bot  # noqa: E402

SOL = makefun_bot.LAMPORTS_PER_SOL
STAKE = 3 * SOL // 100       # 0.03 SOL
MIN_BUY = SOL // 50          # 0.02 SOL (guardrail needs >=0.01 round trips)
MIN_REAL_RESERVE = 2 * SOL
MIN_TRADES = 15
TAKE_PROFIT = 1.60
STOP_LOSS = 0.75
MAX_HOLD_SLOTS = 4000
MAX_ENTRIES = 30             # stop after 30 entries: preserve PnL, limit fee bleed
MAX_SLIPPAGE_BPS = 1500

first_price = {}   # mint -> first seen price (float, quote per token)
entry_slot = {}    # mint -> slot position first observed
done = set()       # mints exited or skipped for good
entries_sent = 0


def price(curve):
    if curve.virtual_token_reserves <= 0:
        return None
    return curve.virtual_quote_reserves / curve.virtual_token_reserves


def on_batch(state, batch):
    caps = state.hello["caps"]
    tx = state.tx_fee_lamports()
    free = state.free_cash_lamports()
    orders = []

    # Track first-seen prices for momentum measurement.
    for mint, curve in state.curves.items():
        if mint not in first_price:
            p = price(curve)
            if p:
                first_price[mint] = p

    # Exits first: take-profit / stop-loss / time stop.
    pending_sells = {p.order["mint"] for p in state.pending.values() if p.order["side"] == "sell"}
    for mint, holding in list(state.positions.items()):
        if mint in pending_sells:
            continue
        curve = state.curves.get(mint)
        if curve is None or curve.complete:
            continue
        if mint not in entry_slot:
            entry_slot[mint] = state.slot
        p = price(curve)
        if p is None or holding.cost_lamports <= 0:
            continue
        value = holding.token_amount * p
        ratio = value / holding.cost_lamports
        held = state.slot - entry_slot[mint]
        if ratio >= TAKE_PROFIT or ratio <= STOP_LOSS or held >= MAX_HOLD_SLOTS:
            if len(orders) < caps["max_orders_per_batch"] and free >= tx:
                orders.append({"side": "sell", "mint": mint,
                               "token_amount": holding.token_amount,
                               "max_slippage_bps": MAX_SLIPPAGE_BPS})
                free -= tx
                done.add(mint)

    global entries_sent
    # Entries: momentum coins with traction, in first-seen order.
    slots = caps["max_open_positions"] - state.committed_position_count()
    pending_buys = {p.order["mint"] for p in state.pending.values() if p.order["side"] == "buy"}
    for mint, curve in state.curves.items():
        if slots <= 0 or entries_sent >= MAX_ENTRIES or len(orders) >= caps["max_orders_per_batch"]:
            break
        if mint in done or mint in state.positions or mint in pending_buys:
            continue
        if curve.complete or curve.trades < MIN_TRADES:
            continue
        if curve.real_quote_reserves < MIN_REAL_RESERVE:
            continue
        p = price(curve)
        base = first_price.get(mint)
        if not p or not base:
            continue
        move = p / base
        if move < 1.08 or move > 3.5:
            continue
        cap = state.max_buy_lamports(mint)
        amount = min(cap, STAKE)
        if amount < MIN_BUY or free < amount + tx:
            continue
        orders.append({"side": "buy", "mint": mint, "quote_lamports": amount,
                       "max_slippage_bps": MAX_SLIPPAGE_BPS})
        free -= amount + tx
        slots -= 1
        entries_sent += 1
        done.add(mint)  # one attempt per coin, even if rejected
    return orders


if __name__ == "__main__":
    makefun_bot.run(on_batch)
