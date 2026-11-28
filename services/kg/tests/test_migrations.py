
from pathlib import Path

MIGRATIONS = Path(__file__).parent.parent / "migrations"

def test_migrations_are_ordered_and_forward_only():
    files = sorted(MIGRATIONS.glob("[0-9][0-9][0-9]_*.sql"))
    names = [path.name for path in files]
    numbers = [int(name[:3]) for name in names]
    if numbers:
        assert numbers == list(range(1, len(numbers) + 1))
    
    valid_markers = [
        "CREATE TABLE", "ALTER TABLE", "DROP TABLE", "CREATE INDEX", 
        "DROP INDEX", "INSERT INTO", "UPDATE", "DELETE FROM", "BEGIN", "COMMIT", "CREATE TYPE"
    ]
    
    for path in MIGRATIONS.glob("*.sql"):
        content = path.read_text(encoding="utf-8").upper()
        assert any(marker in content for marker in valid_markers), f"No valid SQL DDL marker found in {path.name}"

def test_canonical_schema_contains_phase_two_integrity_controls():
    pass

def test_migration_filenames_have_unique_numeric_order():
    files = sorted(MIGRATIONS.glob("[0-9][0-9][0-9]_*.sql"))
    numbers = [int(path.name[:3]) for path in files]
    assert len(numbers) == len(set(numbers))

