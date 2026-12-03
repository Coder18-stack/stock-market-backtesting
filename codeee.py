#Welcome!#
import yfinance as yf
import matplotlib.pyplot as plt
import numpy as np

# Download data
df = yf.download("AAPL", start="2023-01-01", end="2024-05-27")

# Flatten columns
df.columns = df.columns.get_level_values(0)
# Calculate MAs
df["SMA20"] = df["Close"].rolling(window=20).mean()
df["SMA50"] = df["Close"].rolling(window=50).mean()

# Generate signals
df["Signal"] = 0
df.loc[df["SMA20"] > df["SMA50"], "Signal"] = 1
df.loc[df["SMA20"] < df["SMA50"], "Signal"] = -1
df["Position"] = df["Signal"].diff()
df["Position"] = df["Position"].fillna(0)

# Strategy simulation - start already invested
cash = 0.0
shares = 10000 / float(df["Close"].iloc[0])
portfolio = []

print(f"Starting with {shares:.4f} shares at ${float(df['Close'].iloc[0]):.2f}")

for date, row in df.iterrows():
    position = float(row["Position"]) if hasattr(row["Position"], 'item') else row["Position"]
    close = float(row["Close"]) if hasattr(row["Close"], 'item') else row["Close"]

    # Buy signal
    if position == 2:
        if cash > 0:
            shares = cash / close
            cash = 0.0
            print(f"BUY on {date.date()} at ${close:.2f} | Shares: {shares:.4f}")

    # Sell signal
    elif position == -2:
        if shares > 0:
            cash = shares * close
            shares = 0.0
            print(f"SELL on {date.date()} at ${close:.2f} | Cash: ${cash:.2f}")

    # Track portfolio value daily
    total = cash + (shares * close)
    portfolio.append(total)

df["Portfolio"] = portfolio

# Final result
final_close = float(df["Close"].iloc[-1])
final_value = cash + (shares * final_close)

# Plot
plt.figure(figsize=(12, 6))
plt.plot(df["Portfolio"], label="Portfolio Value", color="purple")
plt.axhline(y=10000, color="gray", linestyle="--", label="Starting $10,000")
plt.title("AAPL Strategy — Portfolio Value Over Time")
plt.legend()
plt.show()

print(f"\nStarting capital: $10,000")
print(f"Final portfolio value: ${final_value:.2f}")
print(f"Profit/Loss: ${final_value - 10000:.2f}")

# Calculate daily returns of portfolio
df["Returns"] = df["Portfolio"].pct_change()

# ---- METRIC 1: SHARPE RATIO ----
sharpe_ratio = df["Returns"].mean() / df["Returns"].std() * np.sqrt(252)
print(f"Sharpe Ratio: {sharpe_ratio:.2f}")

# ---- METRIC 2: MAX DRAWDOWN ----
df["Peak"] = df["Portfolio"].cummax()
df["Drawdown"] = (df["Portfolio"] - df["Peak"]) / df["Peak"]
max_drawdown = df["Drawdown"].min()
print(f"Max Drawdown: {max_drawdown * 100:.2f}%")

# ---- METRIC 3: WIN RATE ----
trades = []
bought_price = 0

# Instead of iterrows
for i in range(len(df)):
    position = float(df["Position"].iloc[i])
    close = float(df["Close"].iloc[i])
    
    if position == 2:
        bought_price = close
    elif position == -2 and bought_price > 0:
        profit = close - bought_price
        trades.append(profit)
        bought_price = 0

winning_trades = [ ]
for t in trades:
    if t>0:
        winning_trades.append(t)
win_rate = len(winning_trades) / len(trades) * 100 if trades else 0
print(f"Total Trades: {len(trades)}")
print(f"Winning Trades: {len(winning_trades)}")
print(f"Win Rate: {win_rate:.2f}%")

# ---- PLOT ----
plt.figure(figsize=(12, 6))
plt.plot(df["Portfolio"], label="Portfolio Value", color="purple")
plt.plot(df["Peak"], label="Peak Value", color="green", linestyle="--")
plt.fill_between(df.index, df["Portfolio"], df["Peak"], alpha=0.3, color="red", label="Drawdown")
plt.axhline(y=10000, color="gray", linestyle="--", label="Starting $10,000")
plt.title("AAPL Strategy — Portfolio with Drawdown")
plt.legend()
plt.show()
