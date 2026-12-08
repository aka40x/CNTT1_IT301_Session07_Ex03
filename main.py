import sys

import don_thuoc as dt


def read_line(prompt):
    try:
        return input(prompt)
    except EOFError:
        return None


def show_orders(orders):
    if not orders:
        print("Danh sách trống.")
        return
    for order in orders:
        print(dt.format_order(order))


def receive_order(orders):
    text = read_line("Mã đơn: ")
    if text is None:
        return
    code = dt.normalize_code(text)
    if not dt.is_valid_code(code):
        print("Mã đơn không hợp lệ. Mã gồm PC và 4 chữ số.")
        return
    text = read_line("Số tiền: ")
    if text is None:
        return
    amount = dt.parse_amount(text)
    if amount is None:
        print("Số tiền phải là số nguyên dương.")
        return
    dt.add_order(orders, code, amount)
    print(f"Đã nhận đơn {code}.")


def cancel_order(orders):
    text = read_line("Mã đơn: ")
    if text is None:
        return
    code = dt.normalize_code(text)
    if not dt.is_valid_code(code):
        print("Mã đơn không hợp lệ. Mã gồm PC và 4 chữ số.")
        return
    cancelled = dt.cancel_order(orders, code)
    if cancelled == 0:
        print("Không có đơn nào đang MOI với mã này.")
    else:
        print(f"Đã hủy {cancelled} đơn.")


def cleanup(orders):
    print("1. Bỏ đơn hủy  2. Gộp đơn trùng liền nhau  3. Đảo thứ tự")
    choice = read_line("Chọn thao tác: ")
    if choice is None:
        return
    choice = choice.strip()
    if choice == "1":
        removed = dt.drop_cancelled(orders)
        print(f"Đã bỏ {removed} đơn hủy. Còn {len(orders)} đơn.")
    elif choice == "2":
        removed = dt.merge_duplicates(orders)
        print(f"Đã gộp {removed} đơn trùng. Còn {len(orders)} đơn.")
    elif choice == "3":
        dt.reverse_in_place(orders)
        print("Đã đảo thứ tự danh sách.")
    else:
        print("Thao tác không hợp lệ. Vui lòng chọn từ 1 đến 3.")


def print_menu():
    print("===== PHARMACITY - ĐƠN ONLINE TRONG NGÀY =====")
    print("1. Xem danh sách đơn")
    print("2. Nhận đơn")
    print("3. Hủy đơn")
    print("4. Dọn danh sách")
    print("5. Thoát")


def main():
    orders = dt.make_orders()
    first = True
    while True:
        if not first:
            print()
        first = False
        print_menu()
        choice = read_line("Chọn chức năng (1-5): ")
        if choice is None:
            return
        choice = choice.strip()
        if choice == "1":
            show_orders(orders)
        elif choice == "2":
            receive_order(orders)
        elif choice == "3":
            cancel_order(orders)
        elif choice == "4":
            cleanup(orders)
        elif choice == "5":
            print("Tạm biệt!")
            return
        else:
            print("Lựa chọn không hợp lệ. Vui lòng chọn từ 1 đến 5.")


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    main()