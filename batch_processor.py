import csv
from datetime import datetime
from contextlib import ExitStack


class BatchProcessor:
    """
    Gestionnaire de contexte qui lit un fichier CSV d'opérations,
    exécute chaque opération et trace le cycle complet dans journal.log.
    """
    def __init__(self, csv_path: str, log_path: str = "journal.log", delimiter: str = ";"):
        self.csv_path = csv_path
        self.log_path = log_path
        self.delimiter = delimiter
        self._stack = ExitStack()
        self._csv_file = None
        self._log_file = None
        self._reader = None

    def _ecrire_log(self, niveau: str, message: str):
        if self._log_file and not self._log_file.closed:
            horodatage = datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
            try:
                self._log_file.write(f"[{horodatage}] [{niveau}] {message}\n")
                self._log_file.flush()
            except OSError as e:
                print(f"Erreur critique d'écriture dans le journal : {e}")

    def __enter__(self) -> "BatchProcessor":
        try:
            # Ouverture sécurisée du fichier journal en premier
            self._log_file = self._stack.enter_context(
                open(self.log_path, mode="a", encoding="utf-8")
            )
            self._ecrire_log("INFO", f"=== Début du batch : ouverture de '{self.csv_path}' ===")

            # Ouverture sécurisée du fichier CSV en lecture
            self._csv_file = self._stack.enter_context(
                open(self.csv_path, mode="r", encoding="utf-8", newline="")
            )
            self._reader = csv.reader(self._csv_file, delimiter=self.delimiter)
            return self

        except OSError as e:
            self._ecrire_log("ERROR", f"Impossible d'ouvrir le fichier '{self.csv_path}' : {e}")
            # Ferme proprement les ressources déjà ouvertes avant de propager l'erreur
            self._stack.close()
            raise RuntimeError(f"Échec d'initialisation du BatchProcessor : {e}") from e

    def executer_operations(self):
        """Lit et traite chaque ligne du CSV en journalisant le début et la fin."""
        if not self._reader:
            raise RuntimeError("Le BatchProcessor doit être utilisé dans un bloc 'with'.")

        try:
            for num_ligne, ligne in enumerate(self._reader, start=1):
                if not ligne or all(not col.strip() for col in ligne):
                    continue

                if len(ligne) < 2:
                    raise ValueError(f"Format CSV invalide à la ligne {num_ligne} : {ligne}")

                operation, valeur = ligne[0].strip(), ligne[1].strip()
                self._ecrire_log("INFO", f"Ligne {num_ligne} - Début : {operation} ({valeur})")

                # Simulation du traitement métier
                if operation.upper() == "ERREUR_SIMULEE":
                    raise RuntimeError(f"Échec volontaire sur l'opération '{valeur}' à la ligne {num_ligne}")

                resultat = f"{operation.upper()} -> {valeur.upper()}"
                print(f"[OK] Ligne {num_ligne} traitée : {resultat}")
                self._ecrire_log("INFO", f"Ligne {num_ligne} - Fin : {resultat}")

        except csv.Error as e:
            self._ecrire_log("ERROR", f"Erreur de lecture CSV : {e}")
            raise
        except OSError as e:
            self._ecrire_log("ERROR", f"Erreur d'entrée/sortie pendant le traitement : {e}")
            raise

    def __exit__(self, exc_type, exc_val, exc_tb) -> bool:
        if exc_type is not None:
            self._ecrire_log(
                "ERROR",
                f"Interruption du batch suite à une exception ({exc_type.__name__}) : {exc_val}"
            )
        else:
            self._ecrire_log("INFO", "Batch terminé avec succès.")

        self._ecrire_log("INFO", f"=== Fermeture des fichiers '{self.csv_path}' et '{self.log_path}' ===")
        # ExitStack garantit la fermeture de tous les fichiers ouverts
        self._stack.close()
        # Ne masque pas l'exception pour que l'appelant en soit informé
        return False


if __name__ == "__main__":
    # 1. Création d'un fichier CSV valide pour le test nominal
    fichier_valide = "operations_valides.csv"
    with open(fichier_valide, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, delimiter=";")
        writer.writerow(["CONVERTIR", "bonjour le monde"])
        writer.writerow(["ARCHIVER", "facture_2026.pdf"])
        writer.writerow(["NOTIFIER", "yasmine@example.com"])

    print("--- Test 1 : Traitement nominal ---")
    with BatchProcessor(fichier_valide) as processor:
        processor.executer_operations()

    # 2. Création d'un CSV contenant une opération qui déclenche une exception
    fichier_erreur = "operations_erreur.csv"
    with open(fichier_erreur, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, delimiter=";")
        writer.writerow(["CONVERTIR", "donnee_1"])
        writer.writerow(["ERREUR_SIMULEE", "donnee_corrompue"])
        writer.writerow(["ARCHIVER", "donnee_3"])

    print("\n--- Test 2 : Traitement avec exception (vérification de fermeture) ---")
    try:
        with BatchProcessor(fichier_erreur) as processor:
            processor.executer_operations()
    except RuntimeError as err:
        print(f"Exception capturée proprement : {err}")