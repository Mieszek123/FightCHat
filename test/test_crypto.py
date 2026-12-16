from app.crypto import decrypt, encrypt


def test_encrypt_roundtrip():
    token = encrypt("sekretny-klucz")
    assert "sekretny-klucz" not in token
    assert decrypt(token) == "sekretny-klucz"
