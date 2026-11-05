import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "backend"))

from sincronizacao import sincronizar

if __name__ == "__main__":
    sys.exit(0 if sincronizar() else 1)