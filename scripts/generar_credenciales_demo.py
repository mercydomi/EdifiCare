"""Crea credenciales de ejemplo locales sin sobrescribir archivos existentes."""
from pathlib import Path
import secrets

path = Path(__file__).resolve().parents[1] / '.env.demo'
names = ['DEMO_ADMIN_PASSWORD', 'DEMO_RESIDENTE1_PASSWORD', 'DEMO_RESIDENTE2_PASSWORD', 'DEMO_OTRO_PASSWORD']
with path.open('x', encoding='utf-8') as output:
    for name in names:
        output.write(f'{name}={secrets.token_urlsafe(24)}\n')
print('Credenciales locales creadas en .env.demo; manténgalas privadas.')
