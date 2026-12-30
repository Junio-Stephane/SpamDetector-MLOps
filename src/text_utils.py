"""Traitement du texte partagé par l'entraînement, l'API et le monitoring."""
import re

URL = re.compile(r"(https?://|www\.)\S+")
MONTANT = re.compile(r"[£$€]\s?\d[\d.,]*|\d[\d.,]*\s?(?:[£$€]|euros?\b|pounds?\b)")
TELEPHONE = re.compile(r"\+?\d(?:[\s.-]?\d){7,}")
NOMBRE = re.compile(r"\d+")


def nettoyer_texte(texte):
    """Normalise un SMS en gardant la trace des liens, montants et numéros."""
    texte = texte.lower()
    texte = URL.sub(" tokurl ", texte)
    texte = MONTANT.sub(" tokargent ", texte)
    texte = TELEPHONE.sub(" toktel ", texte)
    texte = NOMBRE.sub(" toknombre ", texte)
    texte = re.sub(r"[^\w\s!?]|_", " ", texte)
    return re.sub(r"\s+", " ", texte).strip()


def contient_du_texte(texte):
    return any(c.isalnum() for c in texte)


def extraire_caracteristiques(message):
    """Statistiques surveillées. Ne contient jamais le texte du SMS."""
    return {
        "message_length": len(message),
        "word_count": len(message.split()),
        "digit_count": sum(c.isdigit() for c in message),
        "uppercase_count": sum(c.isupper() for c in message),
        "punctuation_count": sum(
            not c.isalnum() and not c.isspace() for c in message
        ),
    }
