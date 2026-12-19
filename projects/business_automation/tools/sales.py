import json


def forward_to_sales(email: str):
    result = {
        "department": "sales",
        "email": email,
        "status": "forwarded"
    }

    print("\n[TOOL EXECUTION]")
    print("Email forwarded to Sales!")

    return json.dumps(result, ensure_ascii=False)