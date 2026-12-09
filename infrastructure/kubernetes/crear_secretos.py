"""Carga secretos locales en el namespace aislado sin escribir ni imprimir sus valores."""
import base64
import json
import subprocess
from pathlib import Path

from dotenv import dotenv_values

root = Path(__file__).resolve().parents[2]
env = dotenv_values(root / '.env.kubernetes')
demo = dotenv_values(root / '.env.kubernetes.demo')
keys = root / 'infrastructure' / 'kubernetes' / 'keys-integracion'


def entry(name, values):
    if any(not value for value in values.values()):
        raise SystemExit(f'Falta un valor local necesario para {name}.')
    return {'apiVersion': 'v1', 'kind': 'Secret', 'metadata': {'name': name, 'namespace': 'edificare-integracion'},
            'type': 'Opaque', 'data': {k: base64.b64encode(v.encode()).decode() for k, v in values.items()}}


def select(source, *names):
    return {name: source.get(name) for name in names}


public = (keys / 'auth_public.pem').read_text(encoding='utf-8')
private = (keys / 'auth_private.pem').read_text(encoding='utf-8')
resources = [
    entry('postgres-env', select(env, 'POSTGRES_PASSWORD', 'AUTH_DB_PASSWORD', 'FINANCE_DB_PASSWORD', 'COMMUNITY_DB_PASSWORD')),
    entry('auth-env', select(env, 'AUTH_SECRET_KEY', 'AUTH_DB_PASSWORD', 'FINANCE_INTERNAL_TOKEN')),
    entry('finance-env', select(env, 'FINANCE_SECRET_KEY', 'FINANCE_DB_PASSWORD', 'FINANCE_INTERNAL_TOKEN')),
    entry('community-env', select(env, 'COMMUNITY_SECRET_KEY', 'COMMUNITY_DB_PASSWORD')),
    entry('auth-keys', {'auth_private.pem': private, 'auth_public.pem': public}),
    entry('auth-public', {'auth_public.pem': public}),
    entry('demo-passwords', select(demo, 'DEMO_ADMIN_PASSWORD', 'DEMO_RESIDENTE1_PASSWORD', 'DEMO_RESIDENTE2_PASSWORD', 'DEMO_OTRO_PASSWORD')),
]
payload = json.dumps({'apiVersion': 'v1', 'kind': 'List', 'items': resources}).encode()
subprocess.run(['kubectl', '--context', 'edificare-integracion', 'apply', '-f', '-'], input=payload, check=True)
