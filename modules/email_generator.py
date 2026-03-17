def generate_emails(name, domain):

    parts = name.lower().split()

    if len(parts) < 2:
        return []

    first = parts[0]
    last = parts[-1]

    emails = [
        f"{first}@{domain}",
        f"{first}.{last}@{domain}",
        f"{first[0]}{last}@{domain}"
    ]

    return emails