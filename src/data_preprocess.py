import re
import unicodedata
from bs4 import BeautifulSoup


def clean_email_text(text):
    # remove invisible unicode
    text = ''.join(
        c for c in text
        if unicodedata.category(c) != 'Cf'
    )

    # remove URLs
    text = re.sub(r'https?://\S+', '', text)

    text = re.sub(r'www.\S+', '', text)
    text = re.sub(r'-\S+', '', text)
    text = ''.join(char for char in text if char.isalnum() or char.isspace())


    # remove email addresses
    text = re.sub(r'\S+@\S+', '', text)

    # collapse whitespace
    text = re.sub(r'\s+', ' ', text)

    return text.strip()


def decoded_html(html):
    text = BeautifulSoup(html, "html.parser").get_text(" ")
    text = clean_email_text(text)
    return text


