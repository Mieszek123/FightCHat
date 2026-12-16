# FightCHat

Aplikacja do czatowania z modelami AI na własnym kluczu API. Użytkownik zakłada konto, dodaje swój klucz i rozmawia z modelem, a odpowiedź pojawia się na bieżąco. Klucze są zapisywane w bazie w postaci zaszyfrowanej.

Obecnie dostępne są modele Gemini.

**Technologie:** FastAPI, SQLAlchemy, PostgreSQL, Docker, HTML i JavaScript.

## Uruchomienie

Potrzebujesz Dockera.

1. Skopiuj plik ze zmiennymi:

   ```bash
   cp .env.example .env.docker
   ```

2. W `.env.docker` uzupełnij `SECRET` i `ENCRYPTION_KEY`. Dla każdej zmiennej wygeneruj osobną wartość:

   ```bash
   python3 -c "import base64, os; print(base64.urlsafe_b64encode(os.urandom(32)).decode())"
   ```

3. Uruchom aplikację:

   ```bash
   docker compose up --build
   ```

4. Otwórz http://localhost:8000. Dokumentacja API jest pod adresem http://localhost:8000/docs.

## Zmienne środowiskowe

| Zmienna | Opis |
|---|---|
| `DATABASE_URL` | Adres bazy danych |
| `SECRET` | Podpisuje tokeny logowania |
| `ENCRYPTION_KEY` | Szyfruje klucze API użytkowników. Po jego zmianie zapisanych kluczy nie da się odczytać |

Klucz API modelu dodaje się w aplikacji po zalogowaniu, nie w pliku.
