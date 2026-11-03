# src/config/numbers.py

PHONE_NUMBER_MAPPING = {
    "+46766865874": {
        "industry": "bilhandlare",
        "business_name": "Mimer Bil AB",
        "sip_uri": "sip:mimer-bilhandlare@mimer-engine-kt6pfi8k.sip.livekit.cloud"
    }
}

def get_business_by_phone(phone_number: str) -> dict:
    """Hämtar företag och bransch baserat på det inringda numret."""
    return PHONE_NUMBER_MAPPING.get(phone_number, {
        "industry": "default",
        "business_name": "Mimer Technologies",
        "sip_uri": "sip:mimer-default@mimer-engine-kt6pfi8k.sip.livekit.cloud"
    })