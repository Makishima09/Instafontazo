# Font Installer 🔤

Instala fuentes `.otf` y `.ttf` de forma masiva y automática.

## Captura de la UI

![Captura de la interfaz de Instafontazo](./UI-InstaFontazo.JPG)

## Requisitos

Solo Python 3 (ya viene instalado en Mac y Linux).

```bash
# Instalar dependencias
pip install tkinterdnd2
```

> Si no instalas `tkinterdnd2`, la app funciona igual pero **sin drag & drop** (seleccionas con botón).

## Uso

```bash
python font_installer.py
```

1. **Arrastra** tus `.otf` / `.ttf` a la ventana (o pulsa la zona para seleccionar)
2. Se añaden a la cola
3. Pulsa **▶ Instalar todo**
4. ¡Listo! Las fuentes ya están disponibles en el sistema

## Dónde se instalan

| SO      | Directorio                                             |
|---------|--------------------------------------------------------|
| Windows | `%LOCALAPPDATA%\Microsoft\Windows\Fonts`               |
| macOS   | `~/Library/Fonts`                                      |
| Linux   | `~/.local/share/fonts` (+ refresca fc-cache)           |

> En **Windows** también se registra la fuente en el Registro automáticamente.

## Colores en la lista

- 🟢 Verde → instalada correctamente
- 🟡 Amarillo → ya estaba instalada
- 🔴 Rojo → error (permisos, etc.)