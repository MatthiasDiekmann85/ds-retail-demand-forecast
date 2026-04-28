from __future__ import annotations

from model.run_mlflow_experiments import main


if __name__ == "__main__":
    print(
        "Dieses Skript ist nur noch ein Kompatibilitaets-Wrapper. "
        "Der alte Zielvariantenvergleich wurde entfernt; "
        "es werden die aktuellen Modellkandidaten auf unit_sales ausgefuehrt."
    )
    main()
