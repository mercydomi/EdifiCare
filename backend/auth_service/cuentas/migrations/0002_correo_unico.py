from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [('cuentas', '0001_initial'), ('auth', '0012_alter_user_first_name_max_length')]
    operations = [
        migrations.RunSQL(
            "CREATE UNIQUE INDEX cuentas_correo_unico_ci ON auth_user (LOWER(email)) WHERE email <> ''",
            "DROP INDEX cuentas_correo_unico_ci",
        ),
    ]
