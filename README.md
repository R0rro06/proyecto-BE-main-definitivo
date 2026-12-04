# TEAcompañamos

Aplicación educativa hecha con Django y MySQL/MariaDB para aprender sobre trastorno del espectro autista. Presenta módulos y lecciones con ejercicios de verdadero o falso, guarda el avance por usuario y diferencia los permisos de estudiantes y del administrador.

## Estructura de la aplicación

Los archivos principales de `Teacompañamos/APP/` están agrupados por función:

| Ubicación | Responsabilidad |
| --- | --- |
| `models.py` | Tablas y relaciones del proyecto. |
| `views.py` | Páginas y acciones HTTP. |
| `forms.py` | Formularios del sitio y de Django Admin. |
| `admin.py` | Usuarios, roles y perfiles en Django Admin. |
| `accounts.py` | Vínculo entre cuentas de Django y perfiles de aprendizaje. |
| `login_bloq.py` | Límite de intentos de inicio de sesión. |
| `middleware.py` | Tamaño máximo de formularios y consentimiento de cookies. |
| `templates/` y `static/` | HTML, CSS y JavaScript. |
| `migrations/` | Historial de cambios de la base de datos. |

`apps.py` y `__init__.py` son archivos convencionales de Django y Python. La reorganización no cambia las rutas, las tablas ni las funciones visibles del sitio.

## Requisitos

- Python 3.12
- MySQL o MariaDB disponible en `localhost:3306`
- Base de datos `bd` creada previamente
- Dependencias fijadas en `requirements.txt`

El repositorio incluye `.venv` en este equipo. Para preparar un entorno virtual nuevo en PowerShell:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Compatibilidad pendiente

La instalación funcional verificada utiliza Django 4.2.30 y MariaDB 10.4.32. Django 4.2 ya no recibe actualizaciones de seguridad; Django 5.2 requiere MariaDB 10.5 o posterior, por lo que la actualización está bloqueada hasta elevar primero la versión del servidor de base de datos. Antes de exponer el sitio fuera del entorno local, planifica esa actualización y vuelve a ejecutar las comprobaciones de compatibilidad.

La auditoría de código detectó además que el registro puede revelar si un nombre o correo ya existe. La configuración actual usa valores fijos para desarrollo local y no es apta para producción. El proyecto ya no incluye pruebas automatizadas; los cambios futuros requieren comprobación manual de los flujos de acceso, permisos y aprendizaje.

## Configuración

`Teacompañamos/Teacompañamos/settings.py` contiene valores fijos para desarrollo local: base de datos `bd`, usuario MySQL `root`, contraseña vacía y servidor `localhost:3306`. Si tu instalación usa otros datos, edita allí la sección `DATABASES`. Esta configuración deja `DEBUG=True` y usa una clave de desarrollo; no publiques el sitio así ni la uses en producción.

## Ejecutar el proyecto

Desde la raíz:

```powershell
cd Teacompañamos
..\.venv\Scripts\python.exe manage.py migrate
..\.venv\Scripts\python.exe manage.py runserver
```

Abre `http://127.0.0.1:8000/`. La página inicial conduce a ingreso o registro. Los usuarios se clasifican como estudiante, familiar, profesor u otro al registrarse; el rol se obtiene de su perfil después de iniciar sesión. El dashboard, módulos y lecciones requieren una sesión autenticada. El panel de gestión de contenido está en `/panel_administracion/` y solo permite el acceso al superusuario principal `admin` con los permisos correspondientes.

Para dar de alta esa cuenta en una instalación nueva, usa una contraseña segura elegida por el equipo:

```powershell
..\.venv\Scripts\python.exe manage.py createsuperuser --username admin
```

Para cambiar la contraseña de una cuenta `admin` existente, ejecuta:

```powershell
..\.venv\Scripts\python.exe manage.py changepassword admin
```

Ingresa la contraseña en la terminal cuando Django la solicite; no la guardes en este README ni en el repositorio.

El acceso a `/admin/` también está restringido a la cuenta principal `admin`. Ese apartado muestra únicamente **Usuarios, Roles y Perfiles**. Permite crear, consultar, modificar y borrar usuarios y perfiles; al borrar un perfil, también se borran sus avances asociados. El usuario de un perfil existente no se puede cambiar para evitar reasignar el progreso a otra cuenta. El perfil de la cuenta principal no se puede modificar directamente, pero se elimina junto con la cuenta si esta se borra. Los roles asignados o con código reservado no se pueden borrar. Los módulos y las lecciones se administran desde `/panel_administracion/`. El acceso administrativo existente en la base del proyecto debe conservarse al instalar una copia; no se documentan contraseñas aquí.

Tras cinco accesos fallidos se bloquean los nuevos intentos durante un minuto. El acceso normal cuenta fallos por usuario e IP; los dos formularios de acceso del administrador comparten el mismo contador por IP. Los contadores se guardan en `login_attempt` dentro de MySQL y se limpian al iniciar sesión correctamente.

## Datos y autenticación

Las cuentas usan la autenticación nativa de Django. La tabla `auth_user` conserva el hash de contraseña y los indicadores de permisos; cada cuenta de aprendizaje queda enlazada a un registro `APP.Usuario`, cuyo identificador y relaciones de perfil/progreso se conservan. Si una cuenta ordinaria de Django aún no tiene usuario de aprendizaje, el primer inicio de sesión correcto la vincula y crea un perfil de estudiante. La migración `0005_unify_user_auth` enlaza las cuentas anteriores y vuelve inutilizable el hash legado en `usuario.password` para evitar dos credenciales activas.

Los perfiles enlazan usuarios con roles. Los intentos y las fechas de finalización se almacenan en `progreso` asociados al perfil y a la lección. Las migraciones del proyecto están en `Teacompañamos/APP/migrations/`.

## Sesiones y cookies

Django guarda la sesión autenticada en `django_session` (duración máxima de dos horas) y envía al navegador el identificador en una cookie `HttpOnly` y `SameSite=Lax`. El cierre de sesión elimina la sesión. El avance del dashboard se calcula para el usuario conectado.

La aplicación utiliza una cookie de consentimiento durante 180 días. El aviso aparece como una tarjeta pequeña en la esquina inferior derecha y se cierra después de aceptar o rechazar; el botón «Cookies» permite volver a abrirlo y cambiar la decisión. Si el navegador borra las cookies o vence el plazo de 180 días, el aviso se muestra de nuevo. El control de modo claro/oscuro reemplaza la antigua lectura ampliada; al aceptar las cookies opcionales, el tema elegido se guarda durante 180 días. Si se rechazan, el cambio de tema solo dura mientras se permanece en la página. En conexiones HTTPS, las cookies configuradas por las vistas se marcan `Secure`.

## Guía de la API REST

La API REST está implementada con Django REST Framework. Se usa para consultar y administrar módulos, roles, usuarios, perfiles y lecciones. Las rutas se declaran en `Teacompañamos/APP/api_urls.py`; las operaciones están en `views.py` y los campos de entrada y salida se describen en `serializers.py`.

### Acceso y permisos

Con el servidor en ejecución, la raíz de la API está en:

```text
http://127.0.0.1:8000/api/
```

La página raíz presenta enlaces a los recursos disponibles. Las respuestas de los recursos se pueden solicitar como JSON. Todas las rutas de recursos están restringidas a la cuenta principal activa `admin`, que debe ser superusuario y tener permisos de staff. No basta con tener un perfil de estudiante ni con ser otro administrador. La API admite JWT y sesión de Django; si se utiliza una sesión para las solicitudes que modifican datos, también se debe enviar un token CSRF válido. Tener un JWT autentica la cuenta, pero `PrimaryAdminOnly` sigue exigiendo la cuenta `admin` para acceder a los recursos.

### Obtener y usar JWT

Solicita el par de tokens con las credenciales de una cuenta Django:

```http
POST /api/token/
Content-Type: application/json

{"username": "admin", "password": "tu-contraseña"}
```

La respuesta contiene `access` y `refresh`. Envía el token de acceso en las llamadas a la API:

```http
GET /api/modulos/
Authorization: Bearer <access>
```

El token de acceso dura 5 minutos. Cuando expire, solicita uno nuevo usando el token `refresh`:

```http
POST /api/token/refresh/
Content-Type: application/json

{"refresh": "<refresh>"}
```

La ruta de renovación devuelve un nuevo `access`. El token `refresh` dura 1 día. Si otra cuenta válida obtiene un token, la autorización `PrimaryAdminOnly` igualmente le impedirá acceder a los recursos administrativos.

### Rutas y operaciones

| Recurso | Colección | Registro individual |
| --- | --- | --- |
| Módulos | `/api/modulos/` | `/api/modulos/{id}/` |
| Roles | `/api/roles/` | `/api/roles/{id}/` |
| Usuarios | `/api/usuarios/` | `/api/usuarios/{id}/` |
| Perfiles | `/api/perfiles/` | `/api/perfiles/{id}/` |
| Lecciones | `/api/lecciones/` | `/api/lecciones/{id}/` |

`{id}` se reemplaza por el identificador numérico del registro. Las rutas de colección aceptan `GET` para listar y `POST` para crear. Las rutas individuales aceptan `GET` para consultar, `PUT` para reemplazar los campos editables, `PATCH` para cambiar solo algunos campos y `DELETE` para eliminar.

### Campos de cada recurso

Los nombres de campos de las solicitudes y respuestas son los nombres de los modelos:

| Recurso | Campos expuestos |
| --- | --- |
| Módulo | `id`, `titulo`, `descripcion`, `orden` |
| Rol | `id`, `nombre`, `descripcion`, `codigo` |
| Usuario | `id`, `username`, `email`, `password` |
| Perfil | `id`, `usuario`, `rol` |
| Lección | `id`, `pregunta`, `es_verdad`, `explicacion`, `completada`, `modulo`, `palabra_pictograma` |

Las referencias `usuario`, `rol` y `modulo` se envían como IDs existentes. `id` siempre es de solo lectura. `codigo` del rol también es de solo lectura. La contraseña del usuario es obligatoria al crearlo, opcional al actualizarlo y nunca se devuelve en las respuestas. Se guarda mediante la autenticación de Django, no como una contraseña legible.

### Cómo trabajan las views y los serializers

Las rutas de `Teacompañamos/APP/api_urls.py` conectan cada URL con una view. Por ejemplo, `/api/modulos/` está conectada con `api_modulo_lista`. Las funciones de la API están decoradas con `@api_view` para aceptar métodos HTTP específicos y con `@permission_classes([PrimaryAdminOnly])` para restringir el acceso.

El serializer define qué campos se pueden convertir y valida los datos. Por ejemplo, el serializer de módulos declara su modelo y los campos públicos:

```python
class ModuloSerializer(serializers.ModelSerializer):
    class Meta:
        model = Modulo
        fields = ['id', 'titulo', 'descripcion', 'orden']
        read_only_fields = ['id']
```

La view usa ese serializer de dos maneras. Al leer, convierte los objetos del modelo a datos que DRF puede devolver como JSON:

```python
modulos = Modulo.objects.all().order_by('orden')
serializer = ModuloSerializer(modulos, many=True)
return Response(serializer.data)
```

`many=True` indica que se está serializando una lista. Al crear, el serializer recibe los datos JSON del cliente, valida y guarda el objeto:

```python
serializer = ModuloSerializer(data=request.data)
if serializer.is_valid():
    serializer.save()
    return Response(serializer.data, status=status.HTTP_201_CREATED)
return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
```

Para una ruta individual, la view primero obtiene el objeto o devuelve `404`. Después entrega el objeto y los datos recibidos al serializer. En `PATCH` se usa `partial=True`, que permite omitir campos que no se quieren cambiar; en `PUT` se validan todos los campos editables. Una vez válido, `save()` actualiza el objeto.

El mismo patrón se usa para roles, usuarios, perfiles y lecciones, aunque algunas views añaden reglas propias. Por ejemplo, la contraseña del usuario se procesa con las funciones de cuentas de Django, y las views impiden eliminar ciertos registros si tienen relaciones asociadas.

### Ejemplos de solicitudes

Los ejemplos siguientes muestran los cuerpos JSON. En una petición real, hay que estar autenticado como `admin`, indicar `Content-Type: application/json` y, cuando se use sesión, enviar el token CSRF.

Crear un módulo (`POST /api/modulos/`):

```json
{
  "titulo": "Comunicación",
  "descripcion": "Un módulo de ejemplo",
  "orden": 1
}
```

Crear un usuario (`POST /api/usuarios/`):

```json
{
  "username": "estudiante01",
  "email": "estudiante01@example.com",
  "password": "una-contraseña-segura"
}
```

Crear un perfil (`POST /api/perfiles/`) requiere IDs existentes:

```json
{
  "usuario": 1,
  "rol": 2
}
```

Crear una lección (`POST /api/lecciones/`):

```json
{
  "pregunta": "¿El gato es un animal?",
  "es_verdad": 1,
  "explicacion": "Sí, el gato es un animal.",
  "completada": 0,
  "modulo": 1,
  "palabra_pictograma": "gato"
}
```

Actualizar parcialmente el orden de un módulo (`PATCH /api/modulos/1/`):

```json
{
  "orden": 2
}
```

`es_verdad` conserva los valores numéricos del modelo: `1` representa verdadero y `0` falso. `palabra_pictograma` es el término que la página de aprendizaje enviará a ARASAAC; puede cambiarse desde la API al actualizar la lección.

### Respuestas y restricciones

- `200 OK`: consulta o actualización correcta.
- `201 Created`: creación correcta.
- `204 No Content`: eliminación correcta; no hay cuerpo de respuesta.
- `400 Bad Request`: datos inválidos, usuario/correo duplicado o eliminación restringida.
- `401 Unauthorized`: no se envió JWT/sesión válida o el token es inválido o expiró.
- `403 Forbidden`: la cuenta autenticada no es la administradora principal; también puede indicar que una escritura con sesión no pasó la verificación CSRF.
- `404 Not Found`: el ID solicitado no existe.

La API impide eliminar un módulo que aún tenga lecciones, un rol reservado o asignado a perfiles, y una lección que tenga progreso asociado. Eliminar un usuario utiliza las operaciones de cuenta de Django para mantener sincronizada su cuenta de autenticación. Los errores de validación suelen devolver un JSON con el campo que causó el problema.

La API expone los recursos indicados arriba; no incluye rutas CRUD para consultar o editar directamente `Progreso`. El avance de aprendizaje se gestiona desde los flujos de la aplicación.

## Integración con la API externa de ARASAAC

ARASAAC proporciona pictogramas como apoyo visual en la página de cada lección. No es una API del servidor Django: el navegador del usuario consulta el servicio de ARASAAC directamente. La integración está en `Teacompañamos/APP/static/APP/arasaac.js` y la marca de la palabra está en `Teacompañamos/APP/templates/APP/learning/leccion.html`.

### Flujo de búsqueda

1. Al abrir una lección, la página comprueba si `palabra_pictograma` tiene contenido. Si no tiene, no carga el JavaScript de ARASAAC ni muestra el espacio del pictograma.
2. Si hay palabra, el navegador busca en español con una petición `GET` a:

   ```text
   https://api.arasaac.org/v1/pictograms/es/search/{palabra}
   ```

   La palabra se codifica para que los espacios y caracteres especiales formen parte de la URL correctamente.
3. La API devuelve una lista de resultados. La aplicación selecciona el primer elemento que contenga un `_id` numérico.
4. El navegador carga la imagen correspondiente desde:

   ```text
   https://static.arasaac.org/pictograms/{id}/{id}_500.png
   ```

5. Cuando la imagen termina de cargar, se muestra junto con un texto alternativo. Si no hay resultados o la búsqueda o imagen falla, se informa que el apoyo visual no está disponible; la pregunta y la respuesta de la lección siguen funcionando.

### Cómo se consume desde JavaScript

La plantilla entrega la palabra en el atributo `data-arasaac-word`. El JavaScript la lee y consulta directamente el endpoint de búsqueda:

```javascript
const pictogramContainer = document.querySelector('[data-arasaac-word]');
const word = pictogramContainer.dataset.arasaacWord.trim();

const searchUrl =
    `https://api.arasaac.org/v1/pictograms/es/search/${encodeURIComponent(word)}`;
const response = await fetch(searchUrl);
if (!response.ok) throw new Error('La búsqueda de pictogramas no respondió correctamente.');

const pictograms = await response.json();
const pictogram = Array.isArray(pictograms)
    ? pictograms.find((item) => Number.isInteger(item._id))
    : null;
```

Si encuentra un resultado, el código asigna a la imagen la URL de `static.arasaac.org` usando el `_id`. Cuando la imagen carga, oculta el mensaje de espera y muestra el pictograma. Si no encuentra resultado o falla la petición, presenta un mensaje de apoyo visual no disponible.

Esta llamada externa **no pasa por las views ni los serializers de Django**: `fetch` recibe el JSON de ARASAAC directamente en el navegador y el JavaScript usa los datos que necesita. Los serializers descritos en la sección anterior se aplican a la API REST propia del proyecto.

### Requisitos y atribución

- La lección debe tener una palabra en `palabra_pictograma`; ese campo se puede definir al administrar la lección o por medio de la API REST.
- El navegador necesita conexión a internet y acceso a los dominios `api.arasaac.org` y `static.arasaac.org`. La búsqueda se hace desde el navegador, así que el servidor local no descarga ni almacena el pictograma.
- La interfaz muestra la atribución indicada por ARASAAC: pictogramas de Sergio Palao, propiedad del Gobierno de Aragón, procedencia ARASAAC y licencia CC BY-NC-SA.
- Si el servicio está inaccesible, se puede comprobar que la lección sigue funcionando y revisar la consola de red del navegador para distinguir un fallo de búsqueda de uno al descargar la imagen.

## Verificación

Desde `Teacompañamos/` puedes ejecutar:

```powershell
..\.venv\Scripts\python.exe manage.py check
..\.venv\Scripts\python.exe manage.py makemigrations --check --dry-run
```

Comprueba manualmente el registro, inicio y cierre de sesión, permisos del administrador, cookies y avance de lecciones después de cada cambio. Ejecuta `migrate` sobre una copia de producción solo después de tener un respaldo verificado. El respaldo previo de este desarrollo se creó fuera del repositorio y no debe compartirse públicamente.
