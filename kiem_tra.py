import os
import re
import subprocess
import sys
import time

import don_thuoc as dt

HERE = os.path.dirname(os.path.abspath(__file__))
results = []


def check(name, condition):
    results.append(condition)
    print(f"[{'ĐẠT' if condition else 'LỖI'}] {name}")


def codes(orders):
    return [o[0] for o in orders]


sample = dt.make_orders()
check("1. make_orders: 9 đơn, 2 đơn hủy",
      len(sample) == 9 and sum(o[1] == "HUY" for o in sample) == 2)

orders = dt.make_orders()
kept, assigns = dt.compact(orders)
check("2. compact: dồn đơn MOI, giữ thứ tự, đếm lần gán",
      kept == 7 and assigns == 7
      and codes(orders[:kept]) == ["PC1001", "PC1003", "PC1003", "PC1003", "PC1005", "PC1005", "PC1006"])

orders = dt.make_orders()
same = orders
removed = dt.drop_cancelled(orders)
source = open(os.path.join(HERE, "don_thuoc.py"), encoding="utf-8").read()
code_only = re.sub(r'""".*?"""|#.*', "", source, flags=re.S)
check("3. drop_cancelled tại chỗ, không pop/remove/insert",
      removed == 2 and orders is same and len(orders) == 7
      and not re.search(r"\.(pop|remove|insert)\(", code_only))

orders = dt.make_orders()
removed = dt.merge_duplicates(orders)
abab = [["A", "MOI", 1], ["B", "MOI", 1], ["A", "MOI", 1]]
check("4. merge_duplicates: gộp liền nhau, A,B,A không gộp",
      removed == 3 and len(orders) == 6 and dt.merge_duplicates(abab) == 0 and len(abab) == 3
      and dt.merge_duplicates([]) == 0)

cases_ok = True
for n in (0, 1, 2, 5):
    lst = [[f"PC{i:04d}", "MOI", 1] for i in range(n)]
    expected = lst[::-1]
    ident = lst
    dt.reverse_in_place(lst)
    cases_ok = cases_ok and lst == expected and lst is ident
check("5. reverse_in_place: rỗng, 1, chẵn, lẻ", cases_ok)

big = [[f"PC{i % 10000:04d}", "HUY" if i % 2 else "MOI", 1000] for i in range(200000)]
start = time.perf_counter()
removed = dt.drop_cancelled(big)
elapsed = time.perf_counter() - start
check(f"6. 200.000 đơn, bỏ 100.000 đơn hủy ({elapsed:.2f}s < 2s)",
      removed == 100000 and len(big) == 100000 and elapsed < 2)

keys = ["4", "2", "3", "pc1005", "4", "1",
        "2", "ABC", "2", "PC2001", "-5", "2", "PC2001", "1500",
        "3", "PC9999", "3", "pc1002",
        "4", "9", "9", "1", "5"]
run = subprocess.run([sys.executable, os.path.join(HERE, "main.py")],
                     input="\n".join(keys) + "\n", capture_output=True, text=True,
                     encoding="utf-8", timeout=30)
out = run.stdout
expected_lines = [
    "Đã gộp 3 đơn trùng. Còn 6 đơn.",
    "Đã hủy 1 đơn.",
    "Đã bỏ 3 đơn hủy. Còn 3 đơn.",
    "Mã đơn không hợp lệ. Mã gồm PC và 4 chữ số.",
    "Số tiền phải là số nguyên dương.",
    "Đã nhận đơn PC2001.",
    "Không có đơn nào đang MOI với mã này.",
    "Thao tác không hợp lệ. Vui lòng chọn từ 1 đến 3.",
    "Lựa chọn không hợp lệ. Vui lòng chọn từ 1 đến 5.",
]
check("7. main.py: thông báo đúng, không dừng vì lỗi",
      run.returncode == 0 and "Traceback" not in run.stderr
      and all(line in out for line in expected_lines))
if not results[-1]:
    print(out, run.stderr)

print(f"\nKết quả: {sum(results)}/7 mục đạt")
sys.exit(0 if all(results) else 1)