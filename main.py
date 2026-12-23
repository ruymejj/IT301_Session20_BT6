"""Chương trình menu dòng lệnh danh sách chờ nâng hạng Vietnam Airlines. Chạy: python main.py"""
from nang_hang import make_waitlist, add_passenger, priority_list, upgrade


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== VIETNAM AIRLINES - CHỜ NÂNG HẠNG VN220 =====")
    print("1. Xem danh sách ưu tiên")
    print("2. Thêm hành khách chờ")
    print("3. Cấp ghế Thương gia")
    print("4. Thoát")


def show_rows(rows):
    """Có sẵn. In từng dòng "1. VN1003 Chi | Bạch kim | 150000 điểm | 07:20"."""
    for k, (code, name, tier, points, time) in enumerate(rows, 1):
        print("%d. %s %s | %s | %d điểm | %s" % (k, code, name, tier, points, time))


def view_waitlist(waitlist):
    """Chức năng 1: in danh sách theo thứ tự ưu tiên."""
    if not waitlist:
        print("Danh sách chờ đang trống")
        return
    show_rows(priority_list(waitlist))


def add_from_input(waitlist):
    """Chức năng 2: đọc đủ 5 trường rồi mới kiểm tra và thêm."""
    code = input("Mã hành khách: ")
    name = input("Tên: ")
    tier_text = input("Hạng thẻ: ")
    points_text = input("Điểm tích lũy: ")
    time_text = input("Giờ check-in (HH:MM): ")
    new_code = add_passenger(waitlist, code, name, tier_text, points_text, time_text)
    print("Đã thêm " + new_code)


def upgrade_from_input(waitlist):
    """Chức năng 3: cấp ghế; danh sách trống thì không hỏi số ghế, upgrade tự báo lỗi."""
    seats_text = input("Số ghế trống: ") if waitlist else ""
    chosen = upgrade(waitlist, seats_text)
    print("Được nâng hạng:")
    show_rows(chosen)
    print(f"Còn {len(waitlist)} hành khách chờ")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-4; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    waitlist = make_waitlist()
    actions = {"1": view_waitlist, "2": add_from_input, "3": upgrade_from_input}
    try:
        while True:
            show_menu()
            choice = input("Chọn chức năng (1-4): ").strip()
            if choice == "4":
                break
            if choice not in actions:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.")
                continue
            try:
                actions[choice](waitlist)
            except ValueError as error:
                print(f"Lỗi: {error}")
    except (EOFError, KeyboardInterrupt):  # Ctrl+D / Ctrl+C: thoát êm, không in Traceback
        print()
    print("Tạm biệt!")


if __name__ == "__main__":
    main()
