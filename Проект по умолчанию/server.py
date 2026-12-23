import socket
import threading

from storage import get_client_file, load_records, save_record

PROJECT_NAME = "Кузьминых_12"
HOST = "127.0.0.1"
PORT = 5555
MAX_CLIENTS = 4
clients = {}
clients_lock = threading.RLock()


def send_line(connection, text):
    """Отправляет одну строку клиенту."""
    try:
        with clients_lock:
            connection.sendall((text + "\n").encode("utf-8"))
    except OSError:
        pass


def handle_client(connection, address):
    """Обслуживает одного клиента в отдельном потоке."""
    client_ip = address[0]
    client_name = ""
    reader = None
    try:
        connection.settimeout(10)
        reader = connection.makefile("r", encoding="utf-8", errors="replace")
        client_name = reader.readline().strip()
        if not client_name or len(client_name) > 32 or ":" in client_name:
            send_line(connection, "ОШИБКА: пустое или некорректное имя.")
            return
        connection.settimeout(None)
        data_file = get_client_file(client_ip, client_name)
        with clients_lock:
            clients[connection] = client_name
        print(f"[+] {client_name} ({client_ip}) подключился. Активно: {len(clients)}/{MAX_CLIENTS}")
        for raw_line in reader:
            command = raw_line.strip()
            if command == "EXIT":
                break
            if command == "READ":
                records = load_records(data_file)
                if records:
                    send_line(connection, "Данные из ipclients.txt:\n" + "\n".join(records))
                else:
                    send_line(connection, "Файл ipclients.txt пока пуст.")
            elif command.startswith("WRITE|"):
                full_name, separator, age_text = command[6:].rpartition(",")
                full_name = " ".join(full_name.split())
                age_text = age_text.strip()
                name_ok = len(full_name.split()) == 3
                age_ok = age_text.isdigit() and 1 <= int(age_text) <= 120
                if not separator or not name_ok or not age_ok:
                    send_line(connection, "ОШИБКА: формат «Фамилия Имя Отчество, Возраст» (1–120).")
                    continue
                line = save_record(data_file, full_name, int(age_text))
                send_line(connection, "Сохранено: " + line)
            elif command:
                send_line(connection, "ОШИБКА: неизвестная команда.")
    except (OSError, TimeoutError) as error:
        print(f"[!] {client_name or client_ip}: обрыв соединения ({error})")
        send_line(connection, f"ОШИБКА: {error}")
    finally:
        if reader:
            reader.close()
        with clients_lock:
            clients.pop(connection, None)
        connection.close()
        print(f"[-] {client_name or client_ip} отключён. Активно: {len(clients)}/{MAX_CLIENTS}")


def main():
    """Запускает сервер и принимает подключения."""
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    try:
        server.bind((HOST, PORT))
        server.listen(MAX_CLIENTS)
    except OSError as error:
        print(f"Не удалось запустить сервер {HOST}:{PORT}: {error}")
        return
    print(f"Сервер «{PROJECT_NAME}» запущен на {HOST}:{PORT}. Клиентов: до {MAX_CLIENTS}.")
    try:
        while True:
            connection, address = server.accept()
            with clients_lock:
                if len(clients) >= MAX_CLIENTS:
                    send_line(connection, "ОШИБКА: сервер занят, лимит подключений достигнут.")
                    # Дочитываем имя, чтобы клиент успел получить ответ до закрытия.
                    connection.settimeout(0.2)
                    try:
                        connection.recv(1024)
                    except OSError:
                        pass
                    connection.close()
                    continue
                clients[connection] = ""
            thread = threading.Thread(target=handle_client, args=(connection, address), daemon=True)
            thread.start()
    except (KeyboardInterrupt, OSError):
        print("\nСервер остановлен.")
    finally:
        with clients_lock:
            connections = list(clients)
        for connection in connections:
            connection.close()
        server.close()


if __name__ == "__main__":
    main()
