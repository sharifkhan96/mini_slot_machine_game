import random
import time

# ------------------ CONFIG ------------------
MAX_LINES = 3
MAX_BET = 100
MIN_BET = 1

ROWS = 3
COLS = 3

# Symbol frequency in the reel pool (higher = more common)
SYMBOL_COUNT = {
    "A": 2,
    "B": 4,
    "C": 6,
    "D": 8,
    "W": 2,  # Wild (substitutes)
    "S": 2,  # Scatter (bonus)
}

# Value payout multipliers (per line bet)
SYMBOL_VALUE = {
    "A": 8,
    "B": 5,
    "C": 3,
    "D": 2,
    "W": 6,  # Wild pays too (if line becomes all wilds etc.)
    "S": 0,  # Scatter handled separately
}

SCATTER_PAYOUT = {2: 2, 3: 6}  # x bet (total_bet) paid if scatters appear anywhere
SCATTER_FREE_SPINS = {2: 1, 3: 3}

# ------------------ TERMINAL COLORS ------------------
RESET = "\033[0m"
BOLD = "\033[1m"
COLORS = {
    "A": "\033[95m",  # magenta
    "B": "\033[94m",  # blue
    "C": "\033[92m",  # green
    "D": "\033[93m",  # yellow
    "W": "\033[96m",  # cyan
    "S": "\033[91m",  # red
}

def c(symbol: str) -> str:
    return f"{BOLD}{COLORS.get(symbol, '')}{symbol}{RESET}"

# ------------------ CORE LOGIC ------------------
def build_symbol_pool(symbols: dict[str, int]) -> list[str]:
    pool = []
    for symbol, count in symbols.items():
        pool.extend([symbol] * count)
    return pool

def slot_machine_spin(rows: int, cols: int, symbols: dict[str, int]) -> list[list[str]]:
    """
    Returns columns (list of columns), each column is a list of symbols of length 'rows'
    """
    all_symbols = build_symbol_pool(symbols)
    columns = []

    for _ in range(cols):
        column = []
        current_symbols = all_symbols[:]
        for _ in range(rows):
            value = random.choice(current_symbols)
            current_symbols.remove(value)
            column.append(value)
        columns.append(column)

    return columns

def print_slot_machine(columns: list[list[str]]) -> None:
    print()
    for row in range(len(columns[0])):
        row_symbols = []
        for col in range(len(columns)):
            row_symbols.append(c(columns[col][row]))
        print(" | ".join(row_symbols))
    print()

def evaluate_line(line_symbols: list[str], values: dict[str, int]) -> tuple[bool, str]:
    """
    Checks if a line wins with WILD support.
    Rule: A line wins if all symbols match, allowing W to substitute.
    Returns (is_win, winning_symbol_used_for_payout)
    """
    # Remove wilds to find the "base" symbol (if any)
    non_wild = [s for s in line_symbols if s != "W" and s != "S"]
    if not non_wild:
        # e.g. W W W or W W S (but S shouldn't be in lines ideally)
        # If all wilds, treat as Wild payout
        return True, "W"

    target = non_wild[0]

    for s in line_symbols:
        if s == "W":
            continue
        if s == "S":
            return False, ""  # scatter doesn't count for line matching
        if s != target:
            return False, ""

    return True, target

def check_winnings(columns: list[list[str]], lines: int, bet: int, values: dict[str, int]) -> tuple[int, list[int]]:
    winnings = 0
    winning_lines = []

    # columns -> rows view
    for line_index in range(lines):
        line_symbols = [columns[col][line_index] for col in range(len(columns))]
        is_win, symbol = evaluate_line(line_symbols, values)
        if is_win:
            winnings += values[symbol] * bet
            winning_lines.append(line_index + 1)

    return winnings, winning_lines

def count_scatters(columns: list[list[str]]) -> int:
    return sum(1 for col in columns for s in col if s == "S")

def scatter_bonus(scatter_count: int, total_bet: int) -> tuple[int, int]:
    """
    Returns (bonus_winnings, free_spins)
    """
    bonus = 0
    spins = 0
    if scatter_count in SCATTER_PAYOUT:
        bonus = SCATTER_PAYOUT[scatter_count] * total_bet
        spins = SCATTER_FREE_SPINS[scatter_count]
    return bonus, spins

# ------------------ INPUTS ------------------
def deposit() -> int:
    while True:
        amount = input("💰 How much you wanna deposit? $").strip()
        if amount.isdigit():
            amount = int(amount)
            if amount > 0:
                return amount
        print("❌ Please enter a valid positive number.")

def get_number_of_lines() -> int:
    while True:
        lines = input(f"🎯 Enter lines to bet on (1-{MAX_LINES}): ").strip()
        if lines.isdigit():
            lines = int(lines)
            if 1 <= lines <= MAX_LINES:
                return lines
        print("❌ Enter a valid number of lines.")

def get_bet() -> int:
    while True:
        amount = input(f"🪙 Bet per line (${MIN_BET}-${MAX_BET}): ").strip()
        if amount.isdigit():
            amount = int(amount)
            if MIN_BET <= amount <= MAX_BET:
                return amount
        print(f"❌ Amount must be between ${MIN_BET} and ${MAX_BET}.")

# ------------------ GAME LOOP ------------------
def spin(balance: int, free_spins: int = 0) -> tuple[int, int]:
    """
    Returns (balance_change, updated_free_spins)
    """
    if free_spins > 0:
        lines = MAX_LINES
        bet = MIN_BET
        total_bet = 0
        print(f"🎁 FREE SPIN! ({free_spins} left after this)  | Auto: {lines} lines, bet ${bet}/line")
    else:
        lines = get_number_of_lines()
        while True:
            bet = get_bet()
            total_bet = bet * lines
            if total_bet > balance:
                print(f"❌ Insufficient balance. You have ${balance}, need ${total_bet}.")
            else:
                break

    print(f"\n🎰 Spinning... {'(FREE)' if free_spins else ''}")
    time.sleep(0.25)

    slots = slot_machine_spin(ROWS, COLS, SYMBOL_COUNT)
    print_slot_machine(slots)

    line_winnings, winning_lines = check_winnings(slots, lines, bet, SYMBOL_VALUE)

    scatters = count_scatters(slots)
    scatter_winnings, earned_free_spins = scatter_bonus(scatters, total_bet)

    total_won = line_winnings + scatter_winnings

    # Fun messaging
    if winning_lines:
        print(f"✅ Line win: ${line_winnings}  | Lines: {', '.join(map(str, winning_lines))}")
    else:
        print("😬 No line wins this time.")

    if scatters >= 2:
        print(f"💥 Scatter bonus! Found {c('S')} x{scatters} → +${scatter_winnings} and +{earned_free_spins} free spin(s)!")

    if total_won >= 10 * (total_bet if total_bet else 1):
        print("🏆 BIG WIN!!!")

    # Update free spins
    if free_spins > 0:
        free_spins -= 1
    free_spins += earned_free_spins

    balance_change = total_won - total_bet
    print(f"📌 Result: won ${total_won} {'(FREE SPIN)' if total_bet == 0 else f' - bet ${total_bet}'}")
    return balance_change, free_spins

def main():
    print(f"{BOLD}🎲 Welcome to the Slot Machine!{RESET}")
    print("Symbols: A B C D | Wild: W | Scatter: S")
    print("Wild (W) substitutes for any symbol on a line.")
    print("Scatter (S) pays anywhere + can give free spins.\n")

    balance = deposit()
    free_spins = 0

    while True:
        print(f"\n💳 Balance: ${balance}  | 🎁 Free spins: {free_spins}")
        action = input("Press ENTER to spin, or type 'q' to cash out: ").strip().lower()

        if action == "q":
            break

        if balance <= 0 and free_spins == 0:
            print("💀 You're out of money. Deposit more next time!")
            break

        change, free_spins = spin(balance, free_spins)
        balance += change

    print(f"\n👋 Cashing out... You are left with ${balance}")

if __name__ == "__main__":
    main()
