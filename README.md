<p align="center"><img src="packaging/Cartivolt.png" width="136" alt="Cartivolt"></p>

# Cartivolt 2.1 · Fusion

Launcher portátil para Windows x64 basado en [Carthage 0.4.1](https://github.com/lopiksaa/carthage/tree/v0.4.1). Reúne tus juegos en una biblioteca de cartuchos con portadas personalizables.

**[Descargar Cartivolt2.exe](https://github.com/rytoner/Cartivolt/releases/latest/download/Cartivolt2.exe)** · [Todas las versiones](https://github.com/rytoner/Cartivolt/releases)

Cierra la versión anterior y abre el ejecutable. No necesitas instalar Python. El primer inicio puede tardar unos segundos. El ejecutable no tiene firma digital.

## Biblioteca y tiendas

- Los juegos instalados aparecen primero, independientemente de la plataforma. Puedes cambiarlo desde el menú de ordenación.
- Steam incluye las demos y betas registradas en tu biblioteca. Para sincronizar los títulos sin instalar, configura la clave Steam Web API y la visibilidad de los juegos en Steam.
- Epic Games admite los manifiestos clásicos y la caché local de Epic v2. Abre Epic y deja que sincronice tu biblioteca. Para importar juegos sin instalar se necesita una única caché de cuenta y el catálogo local.
- Detección local de juegos compatibles de Riot, EA app, Ubisoft Connect y Battle.net.
- **Store → Browse by Store** permite explorar Steam y Epic dentro de Cartivolt. EA, Ubisoft, GOG, Battle.net y Xbox se abren en el navegador.
- Usa el botón derecho y **Change Art** para elegir una portada cuadrada o vertical.

## Settings → Fusion

Consulta el uso de CPU y RAM, revisa los clientes abiertos y administra perfiles locales. El modo de juego puede minimizar Cartivolt y el cliente asociado. Guarda tus partidas antes de cambiar de cuenta de Steam. Steam puede solicitar verificación.

## Datos y actualizaciones

Cartivolt 2.1 comparte perfiles con 2.0 en `%LOCALAPPDATA%\Cartivolt2`. El primer inicio del perfil principal copia los ajustes y portadas de Eclipse si están disponibles. Las claves API deben configurarse de nuevo. Los perfiles locales comparten las sesiones de Windows y de las plataformas de juegos.

Las consultas de metadatos y portadas pueden enviar títulos o identificadores de juegos a servicios externos. No incluyas claves en informes públicos. Puedes activar la descarga de versiones nuevas en Fusion. Cartivolt verifica el SHA-256 de GitHub y deja el archivo aparte para que lo abras manualmente.

## Compilar en Windows

Con Python 3.13 x64, desde PowerShell en la raíz del repositorio

~~~powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-windows.txt
.\.venv\Scripts\python.exe -m pytest -q
.\packaging\portable.ps1 -Python .\.venv\Scripts\python.exe
~~~

El resultado es `dist/Cartivolt21.exe`.

## Créditos

Edición independiente con funciones adaptadas de Vortex 1.0.3. Basada en [Carthage](https://github.com/lopiksaa/carthage), creado por lopiksaa y sus colaboradores. Cambios del 17 de diciembre de 2026 en la interfaz, el consumo de memoria, la detección de Epic y EA, las portadas y el empaquetado. [GNU GPL v3 o posterior](LICENSE). Consulta también los [avisos de terceros](THIRD_PARTY_NOTICES.md). Las marcas pertenecen a sus titulares.

