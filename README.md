# login-nest 🪺

Registro, login y dashboard en **un solo archivo `app.py`** para que sea
fácil de seguir. Flask + PyMySQL, contraseñas con bcrypt.

## Archivos

```
login-nest/
├── app.py               # TODO el código (config + rutas)
├── mysqlconnection.py   # conector PyMySQL
├── schema.sql           # crea la base de datos
├── Pipfile
├── templates/
│   ├── index.html       # login + registro
│   └── dashboard.html
└── static/
    └── estilos.css
```

## Instalación

```bash
cd login-nest
pipenv install

# Crear la base de datos
mysql -u root -p < schema.sql

# Correr
pipenv shell
python app.py
```

Abre **http://localhost:5000**

> Si tu MySQL usa otro usuario/contraseña, edítalo en `mysqlconnection.py`.

## Rutas

| URL | Qué hace |
|---|---|
| `/` | Muestra los formularios de registro y login |
| `/registro` (POST) | Valida y crea el usuario |
| `/iniciar_sesion` (POST) | Valida email + contraseña |
| `/dashboard` | Página protegida (solo con sesión) |
| `/cerrar_sesion` | Cierra la sesión |

## Para la defensa

- Todo está en `app.py`, ordenado en 3 partes: configuración, rutas y arranque.
- Las contraseñas se guardan **hasheadas con bcrypt**, nunca en texto plano.
- El dashboard revisa `session['id_usuario']`; si no existe, redirige a `/`.
- En el login, si el email no existe o la contraseña está mal, se muestra
  el **mismo mensaje** ("Email o contraseña incorrectos") por seguridad.
