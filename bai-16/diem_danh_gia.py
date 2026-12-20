"""Điểm đánh giá trung bình của tài xế Xanh SM và cảnh báo tài xế cần nhắc nhở."""


def normalize(code):
    """Có sẵn. Mã tài xế chuẩn: bỏ khoảng trắng hai đầu, chữ in hoa."""
    return code.strip().upper()


def is_valid_stars(stars):
    """Có sẵn. Số sao hợp lệ: số nguyên từ 1 đến 5."""
    return isinstance(stars, int) and 1 <= stars <= 5


def averages_v1(ratings, drivers):
    """Giải pháp 1: dict tài xế -> (trung bình làm tròn 2 chữ số, số đánh giá hợp lệ); chưa có đánh giá thì (None, 0)."""
    # Ý tưởng: vét cạn, với MỖI tài xế duyệt lại toàn bộ đánh giá.
    # Thời gian O(n*k), bộ nhớ phụ O(k) cho dict kết quả.
    result = {}
    for driver in drivers:
        wanted = normalize(driver)
        if wanted in result:
            continue
        total = 0
        count = 0
        for rated_driver, stars in ratings:  # duyệt cả danh sách cho từng tài xế
            if is_valid_stars(stars) and normalize(rated_driver) == wanted:
                total += stars
                count += 1
        result[wanted] = (round(total / count, 2), count) if count else (None, 0)
    return result


def averages_v2(ratings, drivers):
    """Giải pháp 2: cùng kết quả với giải pháp 1."""
    # Ý tưởng: một lượt, dict mã -> [tổng, đếm]; mỗi đánh giá tra dict O(1).
    # Thời gian O(n + k), bộ nhớ phụ O(k).
    totals = {}
    for driver in drivers:  # dict giữ thứ tự của `drivers`
        totals.setdefault(normalize(driver), [0, 0])
    for rated_driver, stars in ratings:
        if not is_valid_stars(stars):
            continue
        entry = totals.get(normalize(rated_driver))  # None nếu tài xế không được xét
        if entry is not None:
            entry[0] += stars
            entry[1] += 1
    return {driver: (round(total / count, 2), count) if count else (None, 0)
            for driver, (total, count) in totals.items()}


def warning_lines(ratings, drivers, threshold):
    """Dòng cảnh báo cho tài xế có ít nhất 3 đánh giá hợp lệ và trung bình dưới threshold."""
    # Dùng averages_v2 vì O(n + k); v1 là O(n*k), không kịp 2 giây với 200.000 đánh giá.
    lines = []
    for driver, (average, count) in averages_v2(ratings, drivers).items():
        if count >= 3 and average < threshold:
            lines.append(f"{driver}: {average:.2f} sao ({count} đánh giá) - cần nhắc nhở")
    return lines or ["Không có tài xế cần nhắc nhở"]


if __name__ == "__main__":
    ratings = [("TX1001", 5), ("TX1002", 3), ("tx1001 ", 4), ("TX1003", 4), ("TX1002", 4), ("TX1002", 3),
               ("TX1003", 6), ("TX1003", 3), ("TX1002", 0), ("TX1009", 5), ("TX1003", 4), ("TX1001", 5)]
    drivers = ["TX1001", "TX1002", "TX1003", "TX1004"]
    print(averages_v2(ratings, drivers))
    for line in warning_lines(ratings, drivers, 3.8):
        print(line)
    print(averages_v1(ratings, drivers) == averages_v2(ratings, drivers))
