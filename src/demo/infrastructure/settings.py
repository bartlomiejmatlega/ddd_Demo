from pydantic_settings import BaseSettings
from pathlib import Path


class DatabaseSettings(BaseSettings):
    """
    Klasa do zarządzania ustawieniami bazy danych SQLite.
    
    Pydantic Settings to narzędzie, które:
    - Pozwala definiować konfigurację w jednym miejscu
    - Automatycznie ładuje wartości ze zmiennych środowiskowych
    - Waliduje ustawienia (np. sprawdza typy)
    
    Przykład użycia zmiennych środowiskowych:
        export DATABASE_URL="sqlite:///custom.db"
        python -c "from demo.infrastructure.settings import settings; print(settings.database_url)"
    """
    
    # Ścieżka do bazy danych SQLite
    # Domyślnie tworzymy demo.db w katalogu projektu
    # Format: "sqlite:///ścieżka" - trzy ukośniki (/// = localhost)
    database_url: str = "sqlite:///./demo.db"
    
    # Ścieżka do katalogu z migracjami Alembica
    # Migracje to skrypty które aktualizują strukturę bazy danych
    migrations_path: Path = Path("./migrations")
    
    # Echo SQL - wypisuje wszystkie SQL queries w konsoli
    # Przydatne do debugowania - możesz zobaczyć co się wysyła do bazy
    sql_echo: bool = True
    
    # Liczba rekordów ładowanych na raz
    # Używane do optimizacji zapytań - unikamy problemu N+1
    # (patrz user rules - "unikaj problemów n+1 z bazą")
    batch_size: int = 100
    
    class Config:
        """
        Konfiguracja Pydantica.
        
        env_file: ścieżka do pliku .env z zmiennymi środowiskowymi
        env_file_encoding: kodowanie pliku .env
        case_sensitive: czy nazwy zmiennych są case-sensitive
        """
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


# Tworzymy globalną instancję settings
# Dzięki temu importujemy ją wszędzie w projekcie
# Zamiast: DATABASE_URL = "sqlite:///./demo.db"
# Robimy:   settings.database_url
settings = DatabaseSettings()
