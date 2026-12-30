"""
Constantes globales de la aplicación.
Incluye diccionarios y listas de dominio como códigos ISO de idiomas soportados.
"""

SUPPORTED_LANGUAGES = [
    "en",
    "es",
    "zh",
    "hi",
    "ar",
    "fr",
    "bn",
    "pt",
    "id",
    "ur",
    "de",
    "ru",
    "ja",
    "it",
]

LANGUAGE_LABELS = {
    "en": "inglés",
    "es": "español",
    "zh": "chino",
    "hi": "hindi",
    "ar": "árabe",
    "fr": "francés",
    "bn": "bengalí",
    "pt": "portugués",
    "id": "indonesio",
    "ur": "urdu",
    "de": "alemán",
    "ru": "ruso",
    "ja": "japonés",
    "it": "italiano",
}

# Descripción generada automáticamente para Pydantic fields
LANGUAGE_DESCRIPTION = ", ".join([f"'{code}'={name}" for code, name in LANGUAGE_LABELS.items()])
