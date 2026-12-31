"""Tìm kỳ k ngày liên tiếp có dòng tiền ròng thấp nhất trong tài khoản Techcombank: hai giải pháp cùng kết quả."""
import random
import timeit


def make_flows():
    """Có sẵn. Dòng tiền ròng mỗi ngày (thu trừ chi, triệu đồng; số âm là chi nhiều hơn thu), ngày 1 là phần tử đầu."""
    return [12, -5, -8, 20, -3, -15, -9, -17, 30, -2, -6, -11, -4, 25, -20]


def check_days(text, days):
    """Có sẵn. Số ngày của kỳ là số nguyên từ 1 đến days; trả int."""
    t = text.strip()
    if not t.isdigit() or not 1 <= int(t) <= days:
        raise ValueError("Số ngày phải là số nguyên từ 1 đến %d" % days)
    return int(t)


def worst_period_v1(flows, k):
    """Giải pháp 1: với mỗi ngày bắt đầu, cộng lại k ngày. Trả (ngày bắt đầu từ 1, tổng) của kỳ có tổng NHỎ nhất; bằng nhau chọn kỳ sớm nhất; k không hợp lệ trả None."""
    n = len(flows)
    if k <= 0 or k > n:
        return None
    best_day = 1
    best_sum = sum(flows[:k])
    for start_idx in range(1, n - k + 1):
        current = sum(flows[start_idx:start_idx + k])
        # Dùng < nghiêm ngặt để khi tổng bằng nhau thì giữ kỳ sớm nhất
        if current < best_sum:
            best_sum = current
            best_day = start_idx + 1
    return (best_day, best_sum)

def worst_period_v2(flows, k):
    """Giải pháp 2: cửa sổ trượt, mỗi bước thêm một ngày và bỏ một ngày; kết quả phải bằng giải pháp 1."""
    n = len(flows)
    if k <= 0 or k > n:
        return None
    # Kỷ lục ban đầu là tổng kỳ đầu tiên (không dùng 0 để đúng cả khi mọi kỳ đều dương)
    current = sum(flows[:k])
    best_sum = current
    best_day = 1
    for right in range(k, n):
        current += flows[right] - flows[right - k]
        if current < best_sum:
            best_sum = current
            best_day = right - k + 2  # Đổi chỉ số kết thúc (từ 0) sang ngày bắt đầu (từ 1)
    return (best_day, best_sum)


def choose(which):
    """Trả hàm tìm kỳ theo lựa chọn "1" hoặc "2" (cho phép khoảng trắng); khác thì báo lỗi."""
    choice = str(which).strip()
    if choice == "1":
        return worst_period_v1
    if choice == "2":
        return worst_period_v2
    raise ValueError("Giải pháp phải là 1 hoặc 2")


def scan_many(find, flows, text):
    """text dạng "3; 5; 7" là các số ngày của kỳ: trả list (k, ngày bắt đầu, tổng) theo thứ tự nhập, dùng hàm find được truyền vào. Rỗng thì báo lỗi; số thứ m sai thì báo kèm số thứ tự."""
    parts = [part.strip() for part in text.split(";") if part.strip()]
    if not parts:
        raise ValueError("Chưa nhập số ngày nào")

    days_list = []
    for idx, part in enumerate(parts, 1):
        try:
            k = check_days(part, len(flows))
        except ValueError as error:
            raise ValueError(f"Số thứ {idx}: {error}")
        days_list.append(k)

    results = []
    for k in days_list:
        start, total = find(flows, k)
        results.append((k, start, total))
    return results


def benchmark(sizes=(2000, 4000, 8000)):
    """Có sẵn. Mỗi n một dòng (n, ms giải pháp 1, ms giải pháp 2): n ngày ngẫu nhiên từ -50 đến 50, kỳ n // 4 ngày; hạt giống 22."""
    rows = []
    for size in sizes:
        rng = random.Random(22)
        flows = [rng.randint(-50, 50) for _ in range(size)]
        rows.append((size, timeit.timeit(lambda: worst_period_v1(flows, size // 4), number=1) * 1000,
                     timeit.timeit(lambda: worst_period_v2(flows, size // 4), number=1) * 1000))
    return rows
