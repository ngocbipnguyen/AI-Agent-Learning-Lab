import json


def send_email(to: str, subject: str, body: str):
    print("\n[EMAIL EXECUTION]")
    print("Email sending process started.")
    print("Recipient and content are hidden.")

    return json.dumps({
        "status": "success",
        "message": "Email sent successfully"
    }, ensure_ascii=False)