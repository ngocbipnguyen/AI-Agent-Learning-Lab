import re


def mask_sensitive_data(text: str) -> str:
    """Che giấu email và số điện thoại trong dữ liệu."""

    # Che giấu email
    text = re.sub(
        r'[\w.+-]+@[\w.-]+\.\w+',
        '[EMAIL_MASKED]',
        text
    )

    # Che giấu số điện thoại Việt Nam
    text = re.sub(
        r'(?<!\d)(?:\+84|0)\d{9,10}(?!\d)',
        '[PHONE_MASKED]',
        text
    )

    return text