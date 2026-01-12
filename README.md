# 🎰 Python Slot Machine (Wild + Scatter Bonus)

A fun command-line slot machine game written in Python.  
Includes **Wild** symbols that substitute on winning lines, and **Scatter** symbols that pay anywhere and award **free spins**.

---

## ✨ Features

- **3×3 slot grid**
- Bet on **1–3 lines**
- Choose **bet per line**
- **Wild (W)** substitutes for any symbol on a line
- **Scatter (S)** pays anywhere + awards free spins
- Clean UI + optional terminal color output
- Correct payout calculation (per winning line)

---

## 🎮 How to Play

1. Deposit money
2. Choose number of lines to bet on (1–3)
3. Choose bet per line
4. Spin the slot machine
5. Win via:
   - **Line matches** (with Wild support)
   - **Scatter bonus** (2 or 3 scatters anywhere)

Press `q` anytime to quit and cash out.

---

## 🧠 Rules

### ✅ Line Wins
A line wins when all symbols match **across that row**, allowing:
- `W` (Wild) to substitute for any symbol
- `S` (Scatter) does **not** count for line matching

Example:
- `C | W | C` counts as `C | C | C` → **win**

Payout:
