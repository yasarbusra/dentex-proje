"""Drive kök klasörü (S0). Yol kodda sabit yazılmaz; PROJE_DRIVE_KOK ile değiştirilebilir."""
import os
import pathlib


def drive_kok() -> pathlib.Path:
    return pathlib.Path(os.environ.get("PROJE_DRIVE_KOK", "/content/drive/MyDrive/dentex_proje"))
