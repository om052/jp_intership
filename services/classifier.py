FREE_EMAIL_DOMAINS = {
    "gmail.com",
    "yahoo.com",
    "hotmail.com",
    "outlook.com",
    "icloud.com",
    "aol.com",
    "protonmail.com",
}


def classify_email(email: str) -> str:
    domain = email.split("@")[-1].lower()
    if domain in FREE_EMAIL_DOMAINS:
        return "INDIVIDUAL"
    return "BUSINESS"
