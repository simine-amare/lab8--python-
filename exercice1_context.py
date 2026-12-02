from pathlib import Path
from contextlib import contextmanager, ExitStack
from datetime import datetime


# Partie 1 — Gestion manuelle avec __enter__ et __exit__ + logs automatiques
class TempFileWriter:
    def __init__(self, filename: str = "temp.txt"):
        self.filepath = Path(filename)
        self.f = None

    def __enter__(self):
        print(f"[{datetime.now()}] Ouverture du fichier temporaire : {self.filepath}")
        self.f = self.filepath.open("w", encoding="utf-8")
        return self.f

    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.f:
            self.f.close()
        if self.filepath.exists():
            self.filepath.unlink()
        print(f"[{datetime.now()}] Fermeture et suppression de : {self.filepath}")
        # Retourner False laisse l'exception se propager normalement si elle existe
        return False


# Partie 2 — Utilisation de contextlib.contextmanager
@contextmanager
def temp_file(filename: str = "temp_gen.txt"):
    path = Path(filename)
    print(f"[{datetime.now()}] [Generator] Création de : {path}")
    f = path.open("w", encoding="utf-8")
    try:
        yield f
    finally:
        f.close()
        if path.exists():
            path.unlink()
        print(f"[{datetime.now()}] [Generator] Nettoyage de : {path}")


if __name__ == "__main__":
    # Test Partie 1
    with TempFileWriter() as f:
        f.write("Contenu temporaire\n")

    # Test Partie 2
    with temp_file() as f:
        f.write("Autre test\n")

    # Partie 3 — Multiples ressources avec ExitStack
    paths = ["a.txt", "b.txt", "c.txt"]
    with ExitStack() as stack:
        files = [stack.enter_context(open(p, "w", encoding="utf-8")) for p in paths]
        for idx, f in enumerate(files, start=1):
            f.write(f"Test dans le fichier {idx}\n")
    print(f"[{datetime.now()}] Tous les fichiers ({', '.join(paths)}) ont été fermés proprement.")