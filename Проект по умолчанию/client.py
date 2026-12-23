import socket
import threading
from contextlib import suppress

PROJECT_NAME = "Кузьминых_12"
HOST = "127.0.0.1"
PORT = 5555


def receive_messages(sock):
    """Печатает ответы сервера в фоне."""
    try:
        with sock.makefile("r", encoding="utf-8", errors="replace") as stream:
            for line in stream:
                print("\n" + line.rstrip(), flush=True)
    except OSError:
        pass


def show_menu():
    print("\n1 — записать данные")
    print("2 — прочитать данные")
    print("3 — выход (/exit)")


def main():
    client_name = input("Введите имя: ").strip()
    if not client_name:
        print("Ошибка: имя не может быть пустым.")
        return
    try:
        sock = socket.create_connection((HOST, PORT), timeout=5)
        sock.sendall((client_name + "\n").encode("utf-8"))
    except OSError as error:
        print(f"Не удалось подключиться к {HOST}:{PORT}: {error}")
        return
    print(f"Клиент «{PROJECT_NAME}» подключён к {HOST}:{PORT}")
    sock.settimeout(None)  # фоновой поток ждёт ответ без таймаута
    threading.Thread(target=receive_messages, args=(sock,), daemon=True).start()
    try:
        while True:
            show_menu()
            choice = input("Выберите действие: ").strip()
            if choice in ("3", "/exit"):
                break
            if choice == "1":
                data = input("Фамилия Имя Отчество, Возраст: ").strip()
                if data == "/exit":
                    break
                sock.sendall(("WRITE|" + data + "\n").encode("utf-8"))
            elif choice == "2":
                sock.sendall(b"READ\n")
            else:
                print("Ошибка: выберите пункт 1–3.")
    except (OSError, EOFError, KeyboardInterrupt):
        print("\nСоединение завершено.")
    finally:
        with suppress(OSError):
            sock.sendall(b"EXIT\n")
        sock.close()
        print("Вы отключены от сервера.")


if __name__ == "__main__":
    main()
