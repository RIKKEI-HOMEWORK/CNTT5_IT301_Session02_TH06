"""Nghiệp vụ sổ quỹ tiền mặt trong ca của cửa hàng tiện lợi Circle K Lê Lợi.

Mỗi giao dịch là một list: [mã giao dịch, loại "THU" hoặc "CHI", số tiền (đồng)]. Sổ xếp theo thời gian.
"""
import sys
import timeit

OPENING = 2000000          # tiền quỹ đầu ca
SAMPLE_BOOK = [
    ["GD001", "THU", 450000], ["GD002", "CHI", 120000], ["GD003", "THU", 980000],
    ["GD004", "CHI", 300000], ["GD005", "THU", 215000], ["GD006", "CHI", 75000],
]


def make_book():
    """Có sẵn. Trả về bản sao sổ quỹ mẫu."""
    return [tx[:] for tx in SAMPLE_BOOK]


def make_big_book(n):
    """Có sẵn. Sổ quỹ giả lập n giao dịch dùng để đo hiệu năng."""
    return [[f"GD{k + 1:03d}", "THU" if k % 3 else "CHI", 1000 + k % 7 * 500] for k in range(n)]


def money(amount):
    """Có sẵn. 3150000 -> "3.150.000đ"."""
    return f"{amount:,}".replace(",", ".") + "đ"


def balance(book):
    """Số dư cuối = OPENING + tổng THU - tổng CHI."""
    _, _, current_balance = totals(book)
    return current_balance


def running_balances(book):
    """List số dư ngay sau từng giao dịch, theo thứ tự sổ. Phải làm trong một lượt duyệt (O(n)),
    không tính lại từ đầu cho mỗi dòng."""
    balances = []
    current = OPENING
    # Duyệt sổ đúng một lượt (O(n) thời gian) để cập nhật số dư liên tiếp
    for tx in book:
        kind = tx[1]
        amount = tx[2]
        if kind == "THU":
            current += amount
        elif kind == "CHI":
            current -= amount
        balances.append(current)
    return balances


def next_code(book):
    """Mã giao dịch tiếp theo: "GD" + số thứ tự (ít nhất 3 chữ số), số thứ tự = số giao dịch hiện có + 1."""
    seq = len(book) + 1
    return f"GD{seq:03d}"


def add_tx(book, kind_text, amount_text):
    """Ghi giao dịch vào cuối sổ, trả về giao dịch mới. Lỗi (sổ giữ nguyên):
    "Loại giao dịch phải là THU hoặc CHI", "Số tiền phải là số nguyên dương",
    "Không đủ tiền trong quỹ: số dư <tiền>" (khi CHI lớn hơn số dư)."""
    if not isinstance(kind_text, str):
        raise ValueError("Loại giao dịch phải là THU hoặc CHI")
    kind = kind_text.strip().upper()
    if kind not in ("THU", "CHI"):
        raise ValueError("Loại giao dịch phải là THU hoặc CHI")

    if not isinstance(amount_text, str):
        raise ValueError("Số tiền phải là số nguyên dương")
    cleaned_amount = amount_text.strip()
    if not cleaned_amount.isdigit():
        raise ValueError("Số tiền phải là số nguyên dương")
    amount = int(cleaned_amount)
    if amount <= 0:
        raise ValueError("Số tiền phải là số nguyên dương")

    current_balance = balance(book)
    if kind == "CHI" and amount > current_balance:
        raise ValueError(f"Không đủ tiền trong quỹ: số dư {money(current_balance)}")

    tx = [next_code(book), kind, amount]
    book.append(tx)
    return tx


def totals(book):
    """(tổng THU, tổng CHI, số dư cuối)."""
    total_income = 0
    total_expense = 0
    # Cộng dồn một lượt trên sổ (O(n) thời gian, O(1) bộ nhớ phụ)
    for tx in book:
        kind = tx[1]
        amount = tx[2]
        if kind == "THU":
            total_income += amount
        elif kind == "CHI":
            total_expense += amount
    final_balance = OPENING + total_income - total_expense
    return total_income, total_expense, final_balance


def top_expenses(book, k):
    """k khoản CHI lớn nhất, lớn trước; bằng nhau giữ thứ tự trong sổ; không làm đổi book."""
    if k <= 0:
        return []
    # Lưu kèm chỉ số gốc để khi số tiền bằng nhau vẫn giữ đúng thứ tự xuất hiện trong sổ
    expenses = [(idx, tx) for idx, tx in enumerate(book) if tx[1] == "CHI"]
    expenses.sort(key=lambda item: (-item[1][2], item[0]))
    return [item[1][:] for item in expenses[:k]]


def benchmark(sizes, number=10):
    """Với từng n trong sizes, trên make_big_book(n): đo bằng timeit thời gian một lần balance (ms)
    và lấy sys.getsizeof của list sổ (byte). Trả về list bộ (n, ms, byte)."""
    results = []
    for n in sizes:
        big_book = make_big_book(n)
        elapsed_sec = timeit.timeit(lambda: balance(big_book), number=number)
        avg_ms = (elapsed_sec / number) * 1000.0
        list_bytes = sys.getsizeof(big_book)
        results.append((n, avg_ms, list_bytes))
    return results