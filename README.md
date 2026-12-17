<p align="center"><img src="packaging/Cartivolt.png" width="136" alt="Cartivolt"></p>

# Cartivolt · Eclipse

Launcher portátil para Windows x64 basado en [Carthage 0.4.1](https://github.com/lopiksaa/carthage/tree/v0.4.1). Reúne tus juegos en una biblioteca de cartuchos con portadas personalizables.

**[Descargar Cartivolt.exe](https://github.com/rytoner/Cartivolt/releases/latest/download/Cartivolt.exe)** · [Todas las versiones](https://github.com/rytoner/Cartivolt/releases)

Cierra Carthage antes de abrir Cartivolt. Ejecuta el archivo sin instalar Python. El primer inicio puede tardar unos segundos. El ejecutable no tiene firma digital.

## Plataformas

- Steam y Riot conservan la detección del proyecto original.
- Epic Games admite los manifiestos clásicos y la caché local de Epic v2. Abre Epic y deja que sincronice tu biblioteca. Para mostrar títulos sin instalar, Cartivolt necesita una única caché de cuenta y el catálogo local. La instalación se completa en Epic.
- EA app detecta juegos instalados con una entrada compatible de EAInstaller y un ejecutable registrado. Algunos requieren iniciar EA app.

## Portadas y rendimiento

Cartivolt busca las imágenes de Epic en su catálogo oficial. También puede consultar SteamGridDB y Steam. Usa el botón derecho y **Change Art** para elegir una portada cuadrada o vertical. Eclipse utiliza un fondo fijo, menos efectos y una caché de imágenes de 12 MiB. El consumo total depende de la biblioteca y la pantalla.

## Privacidad y compatibilidad

Comparte la configuración, las portadas y las claves guardadas con Carthage. Las consultas de metadatos y portadas pueden enviar títulos o identificadores de juegos a servicios externos. Las claves son opcionales. No las incluyas en informes públicos. Las actualizaciones automáticas del proyecto original están desactivadas.

## Compilar en Windows

Con Python 3.13 x64, desde PowerShell en la raíz del repositorio

~~~powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-windows.txt
.\.venv\Scripts\python.exe -m pytest -q
.\packaging\portable.ps1 -Python .\.venv\Scripts\python.exe
~~~

El resultado es `dist/Cartivolt.exe`.

## Créditos

Edición independiente de [Carthage](https://github.com/lopiksaa/carthage), creado por lopiksaa y sus colaboradores. Cambios del 17 de diciembre de 2026 en la interfaz, el consumo de memoria, la detección de Epic y EA, las portadas y el empaquetado. [GNU GPL v3 o posterior](LICENSE). Consulta también los [avisos de terceros](THIRD_PARTY_NOTICES.md). Las marcas pertenecen a sus titulares.
