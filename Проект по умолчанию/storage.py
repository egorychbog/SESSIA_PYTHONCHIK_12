import random
from pathlib import Path

DATA_DIR = Path("data")


def get_client_file(client_ip, client_name):
    """Создаёт папку клиента и файл ipclients.txt."""
    safe_name = "".join(c if c.isalnum() or c in "-_." else "_" for c in client_name)
    client_dir = DATA_DIR / "clients" / f"{client_ip}_{safe_name}"
    client_dir.mkdir(parents=True, exist_ok=True)
    file_path = client_dir / "ipclients.txt"
    file_path.touch(exist_ok=True)
    return file_path


def load_records(file_path):
    """Читает корректные строки, повреждённые строки пропускает."""
    try:
        lines = file_path.read_text(encoding="utf-8", errors="replace").splitlines()
    except FileNotFoundError:
        return []
    records = []
    for line in lines:
        parts = line.split()
        if len(parts) >= 4 and parts[0].isdigit() and line.rsplit(", ", 1)[-1].isdigit():
            records.append(line)
    return records


def save_record(file_path, full_name, age):
    """Добавляет запись и сам подбирает уникальный id."""
    existing_ids = {line.split()[0] for line in load_records(file_path)}
    record_id = random.randint(100000, 999999)
    while str(record_id) in existing_ids:
        record_id = random.randint(100000, 999999)
    line = f"{record_id} {full_name}, {age}"
    with file_path.open("a", encoding="utf-8") as file:
        file.write(line + "\n")
    return line
