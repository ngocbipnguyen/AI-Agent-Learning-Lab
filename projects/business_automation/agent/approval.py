def request_human_approval(tool_name, arguments):
    print("\n=== HUMAN APPROVAL REQUIRED ===")
    print(f"Tool: {tool_name}")
    print(f"Arguments: {arguments}")

    approval = input(
        "Bạn có đồng ý thực hiện hành động này? (yes/no): "
    )

    return approval.lower().strip() == "yes"