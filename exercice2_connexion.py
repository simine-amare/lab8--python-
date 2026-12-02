from datetime import datetime
from contextlib import ExitStack


class TimestampLogger:
    """Gestionnaire de contexte pour écrire des logs horodatés automatiquement."""
    def __init__(self, filepath: str = "log.txt"):
        self.filepath = filepath
        self.file = None

    def __enter__(self):
        self.file = open(self.filepath, "a", encoding="utf-8")
        return self

    def write(self, message: str):
        if self.file:
            self.file.write(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {message}\n")

    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type:
            self.write(f"ERREUR interceptée : {exc_type.__name__} — {exc_val}")
        if self.file:
            self.file.close()
        return False


class ConnectionManager:
    def __init__(self, service_name: str):
        self.service_name = service_name

    def __enter__(self):
        print(f"[{datetime.now()}] Connexion à {self.service_name} établie.")
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        print(f"[{datetime.now()}] Déconnexion de {self.service_name}.")
        if exc_type:
            print(f"Erreur détectée sur {self.service_name} : {exc_type.__name__} — {exc_value}")
        return False


if __name__ == "__main__":
    # Partie 1 & 2 — Double ouverture nominale (Log + Connexions multiples)
    with ExitStack() as stack:
        log = stack.enter_context(TimestampLogger("log.txt"))
        conn_x = stack.enter_context(ConnectionManager("Serveur X"))
        conn_z = stack.enter_context(ConnectionManager("API Z"))

        log.write(f"Tâche effectuée sur {conn_x.service_name} et {conn_z.service_name}")

    print("-" * 50)

    # Partie 3 — Simulation d'erreur et vérification de la fermeture propre
    try:
        with ExitStack() as stack:
            log = stack.enter_context(TimestampLogger("log.txt"))
            conn = stack.enter_context(ConnectionManager("Base Y"))
            log.write(f"Début du traitement sur {conn.service_name}")
            raise RuntimeError("Erreur de traitement")
    except RuntimeError as e:
        print(f"Exception capturée dans le programme principal : {e}")