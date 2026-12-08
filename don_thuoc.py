import re

NEW = "MOI"
CANCELLED = "HUY"
_CODE_PATTERN = re.compile(r"PC\d{4}")


def make_orders():  
    return [
        ["PC1001", NEW, 120000],
        ["PC1002", CANCELLED, 85000],
        ["PC1003", NEW, 230000],
        ["PC1003", NEW, 230000],
        ["PC1003", NEW, 230000],
        ["PC1004", CANCELLED, 56000],
        ["PC1005", NEW, 99000],
        ["PC1005", NEW, 99000],
        ["PC1006", NEW, 310000],
    ]


def normalize_code(text):
    return text.strip().upper()


def is_valid_code(code):
    return _CODE_PATTERN.fullmatch(code) is not None


def parse_amount(text):
    text = text.strip()
    if text.isascii() and text.isdigit() and int(text) > 0:
        return int(text)
    return None


def add_order(orders, code, amount):
    orders.append([code, NEW, amount])


def cancel_order(orders, code):
    cancelled = 0
    for order in orders:
        if order[0] == code and order[1] == NEW:
            order[1] = CANCELLED
            cancelled += 1
    return cancelled


def compact(orders):
    write_index = 0
    assignments = 0
    for read_index in range(len(orders)):  
        if orders[read_index][1] == NEW:
            orders[write_index] = orders[read_index]
            assignments += 1
            write_index += 1
    return write_index, assignments


def drop_cancelled(orders):
    original_size = len(orders)
    kept, _ = compact(orders)
    del orders[kept:]  
    return original_size - kept


def merge_duplicates(orders):
    if len(orders) < 2:
        return 0
    write_index = 1  
    for read_index in range(1, len(orders)):
        if orders[read_index][0] != orders[write_index - 1][0]:
            orders[write_index] = orders[read_index]
            write_index += 1
    removed = len(orders) - write_index
    del orders[write_index:]
    return removed


def reverse_in_place(orders):
    left = 0
    right = len(orders) - 1
    while left < right:
        orders[left], orders[right] = orders[right], orders[left]
        left += 1
        right -= 1


def format_order(order):
    return f"{order[0]} | {order[1]} | {order[2]}"