"""Phát hiện nhiều tài khoản khách hàng Xanh SM dùng chung một thiết bị (dấu hiệu lạm dụng khuyến mãi)."""


def normalize(code):
    """Hàm phụ: bỏ khoảng trắng hai đầu, chữ in hoa."""
    return code.strip().upper()


def shared_devices(logins, limit):
    """Dict thiết bị -> list tài khoản khác nhau (thứ tự gặp lần đầu), chỉ gồm thiết bị có ít nhất limit tài khoản."""
    # Ý tưởng: duyệt nhật ký một lần. Set `seen` chứa các cặp (tài khoản, thiết bị) (tuple hashable)
    # để biết "đã tính chưa" với chi phí trung bình O(1). Dict `accounts_of` nhớ thứ tự chèn.
    # Thời gian O(n), bộ nhớ phụ O(n).
    # Kiểm tra ngưỡng ở đầu hàm để nhật ký rỗng cũng không lọt ngưỡng sai.
    if limit < 2:
        raise ValueError("Ngưỡng phải từ 2 trở lên")

    seen = set()
    accounts_of = {}
    for account, device in logins:
        pair = (normalize(account), normalize(device))
        if pair in seen:  # O(1) trung bình: đăng nhập lại, bỏ qua
            continue
        seen.add(pair)
        accounts_of.setdefault(pair[1], []).append(pair[0])

    return {device: accounts for device, accounts in accounts_of.items() if len(accounts) >= limit}


def suspicious_accounts(logins, limit):
    """List tài khoản (không trùng, thứ tự gặp lần đầu trong kết quả shared_devices) cần khóa khuyến mãi."""
    # Thời gian O(n), bộ nhớ phụ O(n); set `listed` kiểm tra trùng O(1).
    listed = set()
    result = []
    for accounts in shared_devices(logins, limit).values():
        for account in accounts:
            if account not in listed:
                listed.add(account)
                result.append(account)
    return result


def alert_lines(logins, limit):
    """Các dòng cảnh báo gửi nhóm chống gian lận."""
    shared = shared_devices(logins, limit)
    if not shared:
        return ["Không có thiết bị đáng ngờ"]
    return [f"Thiết bị {device}: {len(accounts)} tài khoản ({', '.join(accounts)})"
            for device, accounts in shared.items()]


if __name__ == "__main__":
    logins = [("KH001", "dev-a1"), ("KH002", "DEV-B7"), ("KH003", "DEV-A1"), ("KH001", "DEV-A1"),
              ("KH004", "DEV-A1 "), ("KH005", "DEV-C3"), ("KH002", "DEV-C3"), ("kh006", "DEV-B7"), ("KH005", "DEV-B7")]
    for line in alert_lines(logins, 3):
        print(line)
    print("Khóa khuyến mãi (ngưỡng 2):", suspicious_accounts(logins, 2))
    try:
        shared_devices(logins, 1)
    except ValueError as error:
        print("Ngưỡng 1:", error)
