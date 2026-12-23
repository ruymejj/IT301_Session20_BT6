"""Danh sách chờ nâng hạng ghế của Vietnam Airlines: xếp ưu tiên theo nhiều tiêu chí bằng một khóa tuple."""
import re
import unicodedata

TIERS = ("Bạch kim", "Vàng", "Titan", "Bạc", "Thường")  # thứ tự ưu tiên giảm dần
TIER_RANK = {name: k for k, name in enumerate(TIERS)}    # Bạch kim -> 0, ..., Thường -> 4

MAX_POINTS = 10_000_000  # điểm tích lũy lớn nhất được nhận


def make_waitlist():
    """Có sẵn. Dữ liệu mẫu: list (mã, tên, hạng thẻ, điểm tích lũy, giờ check-in) theo thứ tự đăng ký chờ."""
    return [("VN1001", "An", "Bạc", 52000, "06:40"), ("VN1002", "Bình", "Vàng", 88000, "06:55"),
            ("VN1003", "Chi", "Bạch kim", 150000, "07:20"), ("VN1004", "Dũng", "Vàng", 88000, "06:30"),
            ("VN1005", "Giang", "Titan", 61000, "06:10"), ("VN1006", "Hà", "Thường", 0, "06:05"),
            ("VN1007", "Khánh", "Vàng", 120000, "07:05")]


def check_tier(text):
    """Chuẩn hóa hạng thẻ (không phân biệt hoa thường, bỏ khoảng trắng thừa); trả tên đúng trong TIERS."""
    # NFC: chữ có dấu gõ dạng tổ hợp và dạng dựng sẵn được coi là một
    wanted = " ".join(unicodedata.normalize("NFC", text).split()).casefold()
    for tier in TIERS:
        if tier.casefold() == wanted:
            return tier
    raise ValueError("Hạng thẻ phải là một trong: " + ", ".join(TIERS))


def add_passenger(waitlist, code, name, tier_text, points_text, time_text):
    """Thêm hành khách vào cuối danh sách chờ; trả mã. Kiểm tra theo thứ tự: mã, trùng mã, tên, hạng, điểm, giờ."""
    code = code.strip().upper()
    if not re.fullmatch(r"VN[0-9]{4}", code):
        raise ValueError("Mã hành khách phải có dạng VN và 4 chữ số")
    if any(row[0] == code for row in waitlist):
        raise ValueError("Hành khách đã trong danh sách chờ: " + code)

    name = name.strip()
    if not name:
        raise ValueError("Tên hành khách không được để trống")

    tier = check_tier(tier_text)

    # bỏ số 0 ở đầu rồi mới giới hạn độ dài, tránh đổi một chuỗi quá dài sang int
    points_text = points_text.strip()
    digits = points_text.lstrip("0") or "0"
    if not re.fullmatch(r"[0-9]+", points_text) or len(digits) > 8 or int(digits) > MAX_POINTS:
        raise ValueError("Điểm tích lũy phải là số nguyên từ 0 đến 10000000")

    time_text = time_text.strip()
    if not re.fullmatch(r"([01][0-9]|2[0-3]):[0-5][0-9]", time_text):
        raise ValueError("Giờ check-in phải có dạng HH:MM")

    waitlist.append((code, name, tier, int(digits), time_text))
    return code


def priority_list(waitlist):
    """List MỚI theo thứ tự ưu tiên: hạng thẻ cao trước, điểm cao trước, check-in sớm trước, mã nhỏ trước.

    Một lần sorted với khóa tuple; hạng thẻ so bằng TIER_RANK, không so chuỗi tên hạng; không sửa waitlist.
    """
    # row = (mã, tên, hạng, điểm, giờ); chỉ đổi dấu điểm để điểm cao đứng trước
    return sorted(waitlist, key=lambda row: (TIER_RANK[row[2]], -row[3], row[4], row[0]))


def upgrade(waitlist, seats_text):
    """Cấp k ghế hạng Thương gia cho k người đầu danh sách ưu tiên: xóa họ khỏi waitlist, trả list người được cấp."""
    if not waitlist:
        raise ValueError("Danh sách chờ đang trống")

    total = len(waitlist)
    seats_text = seats_text.strip()
    digits = seats_text.lstrip("0")
    if (not re.fullmatch(r"[0-9]+", seats_text) or not digits
            or len(digits) > len(str(total)) or int(digits) > total):
        raise ValueError(f"Số ghế phải từ 1 đến {total}")

    chosen = priority_list(waitlist)[:int(digits)]
    chosen_codes = {row[0] for row in chosen}  # set để tra mã trong O(1)
    # gán vào waitlist[:] để sửa đúng list của người gọi, người còn lại giữ thứ tự đăng ký
    waitlist[:] = [row for row in waitlist if row[0] not in chosen_codes]
    return chosen
