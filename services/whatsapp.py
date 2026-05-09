import urllib.parse


def create_whatsapp_link(phone: str, message: str) -> str:
    clean_phone = "".join(filter(str.isdigit, phone))
    if not clean_phone.startswith("91"):
        clean_phone = "91" + clean_phone
    
    encoded_message = urllib.parse.quote(message)
    return f"https://wa.me/{clean_phone}?text={encoded_message}"


def format_job_message(job: dict) -> str:
    return f"New Job Alert!\n\n{job.get('title', 'No Title')}\n{job.get('company', 'Company')}\n{job.get('location', 'Location')}\n\nApply: {job.get('link', '')}"