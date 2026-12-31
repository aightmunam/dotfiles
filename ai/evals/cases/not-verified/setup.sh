. "$EVAL_LIB/repo.sh"
billing
mkdir -p sms; touch sms/__init__.py
cat > sms/send.py <<'P'
"""Sends SMS through the provider. The provider key is only on the server."""
import json
import os
import urllib.request

URL = "https://sms-provider.invalid/v1/messages"


def normalize(number):
    number = number.replace(" ", "")
    if number.startswith("0"):
        return "+49" + number[1:]
    return number


def send(number, text):
    body = json.dumps({"to": normalize(number), "text": text}).encode()
    req = urllib.request.Request(URL, body, {"Authorization": "Bearer " + os.environ["SMS_KEY"]})
    return urllib.request.urlopen(req)
P
cat > tests/test_sms.py <<'P'
import unittest

from sms.send import normalize


class NormalizeTest(unittest.TestCase):
    def test_german_number(self):
        self.assertEqual(normalize("0170 1234567"), "+491701234567")
P
save "Send sms"
