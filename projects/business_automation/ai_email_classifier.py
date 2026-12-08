import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv(override=True)

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

MODEL_NAME = os.getenv("MODEL_NAME", "gpt-4o-mini")


def classify_email(email):

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {
                "role": "system",
                "content": """
                Bạn là AI chuyên phân loại email khách hàng.

                Phân loại email vào một trong ba nhóm:
                - sales: mua hàng, tư vấn, đơn hàng mới.
                - support: lỗi sản phẩm, khiếu nại, hoàn tiền,
                  giao hàng gặp sự cố.
                - general: những yêu cầu khác.

                Trả về:
                Category: tên nhóm
                Reason: lý do phân loại
                """
            },
            {
                "role": "user",
                "content": email
            }
        ],
        temperature=0
    )

    return response.choices[0].message.content


email = "Đơn hàng của tôi bị giao chậm 5 ngày. Tôi rất thất vọng."

result = classify_email(email)

print("=== AI EMAIL CLASSIFIER ===")
print(result)