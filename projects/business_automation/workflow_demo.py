def receive_email(email):
    print(f"Nhận email: {email}")

    if "đơn hàng" in email.lower():
        return "sales"

    elif "khiếu nại" in email.lower():
        return "support"

    return "general"


def execute_workflow(email):
    department = receive_email(email)

    if department == "sales":
        print("Chuyển email đến bộ phận bán hàng.")

    elif department == "support":
        print("Chuyển email đến bộ phận hỗ trợ.")

    else:
        print("Chuyển email đến bộ phận tổng hợp.")


execute_workflow(
    "Tôi không hài lòng với chất lượng sản phẩm và muốn khiếu nại."
)