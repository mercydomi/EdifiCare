"""Genera claves de desarrollo sin sobrescribir claves existentes."""
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives import serialization

directory = Path(__file__).resolve().parents[1] / "backend" / "auth_service" / "keys"
directory.mkdir(parents=True, exist_ok=True)
private_path = directory / "auth_private.pem"
public_path = directory / "auth_public.pem"
if private_path.exists() or public_path.exists():
    raise SystemExit("Ya existe una clave; no se sobrescribió ninguna.")
key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
with private_path.open("xb") as file:
    file.write(key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()))
with public_path.open("xb") as file:
    file.write(key.public_key().public_bytes(serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo))
print("Claves locales generadas.")
