# Planning Maestro

## Resumen del proyecto

`Instafontazo` es una app de escritorio en Python para instalar fuentes `.otf` y `.ttf` de forma masiva. Actualmente usa `tkinter` para la interfaz y `tkinterdnd2` de forma opcional para soporte de drag & drop.

La app ya cubre el flujo base:

1. Seleccionar o arrastrar fuentes.
2. Añadirlas a una cola.
3. Ejecutar la instalación.
4. Mostrar un registro con el resultado.

## Estado actual

### Lo que ya hace bien

- Detecta el sistema operativo actual.
- Instala fuentes en directorios de usuario para Windows, macOS y Linux.
- Refresca la caché de fuentes en Linux.
- Registra la fuente en Windows.
- Tiene interfaz visual clara para cola, botones y log.
- Soporta drag & drop como mejora opcional.

### Limitaciones actuales

- La lógica de negocio y la interfaz están acopladas en un solo archivo.
- El arranque con `TkinterDnD` usa un patrón frágil que debería simplificarse.
- No hay tests automatizados.
- No hay empaquetado para distribución.
- La validación de duplicados es básica y depende del nombre del archivo.
- La documentación es suficiente para uso básico, pero todavía no para mantenimiento o publicación.

## Objetivo general

Convertir el proyecto actual en una herramienta estable, mantenible y publicable, manteniendo la simplicidad del MVP pero mejorando fiabilidad, estructura interna y experiencia de uso.

## Prioridades

1. Estabilizar el arranque de la aplicación.
2. Separar responsabilidades entre UI y lógica de instalación.
3. Mejorar la robustez del proceso de instalación.
4. Mejorar la experiencia de usuario.
5. Añadir pruebas automatizadas.
6. Preparar distribución y publicación.

## Roadmap por fases

## Fase 1: Estabilización técnica

### Objetivo

Eliminar fragilidad en el arranque y dejar la aplicación funcionando de forma predecible con y sin drag & drop.

### Tareas

- Simplificar el bloque `__main__`.
- Revisar la integración con `TkinterDnD`.
- Garantizar un fallback limpio cuando `tkinterdnd2` no esté instalado.
- Verificar que abrir la app, cargar fuentes e instalarlas funcione sin errores.

### Resultado esperado

Una base estable para seguir iterando sin arrastrar problemas estructurales en el arranque.

## Fase 2: Reorganización del código

### Objetivo

Separar responsabilidades para facilitar mantenimiento, pruebas y futuras mejoras.

### Tareas

- Extraer la lógica de instalación a un módulo dedicado.
- Mover utilidades de plataforma y rutas a un módulo independiente.
- Mantener la UI aislada de la lógica de sistema.
- Reducir dependencias cruzadas dentro del archivo principal.

### Posible estructura futura

```text
project/
  font_installer.py
  installer.py
  platform_utils.py
  ui.py
  README.md
  planning.md
```

### Resultado esperado

Código más claro, más fácil de probar y menos propenso a regresiones.

## Fase 3: Robustez de instalación

### Objetivo

Hacer que la instalación sea más fiable en distintos escenarios y sistemas operativos.

### Tareas

- Mejorar la detección de fuentes ya instaladas.
- Estandarizar mensajes de error y estados de resultado.
- Revisar el comportamiento del registro en Windows.
- Añadir validaciones previas a la copia de archivos.
- Mejorar el manejo de permisos y errores del sistema.

### Resultado esperado

Menos fallos inesperados y mensajes más útiles para el usuario.

## Fase 4: Mejora de UX

### Objetivo

Hacer la interfaz más cómoda y más clara durante el uso real.

### Tareas

- Permitir eliminar una sola fuente de la cola.
- Añadir indicador visual de progreso.
- Mejorar estados de botones según contexto.
- Mostrar resúmenes finales más claros.
- Revisar textos y feedback visual para casos de éxito, duplicado y error.

### Resultado esperado

Una experiencia más pulida y más intuitiva sin complicar la app.

## Fase 5: Testing

### Objetivo

Reducir regresiones y validar comportamiento multiplataforma mediante pruebas automatizadas.

### Tareas

- Crear tests para `get_font_dir()`.
- Crear tests para validación de extensiones soportadas.
- Mockear filesystem, subprocess y registro de Windows para `install_font()`.
- Añadir pruebas de regresión para los flujos principales.

### Resultado esperado

Más confianza al refactorizar y mejorar soporte entre sistemas.

## Fase 6: Distribución

### Objetivo

Preparar el proyecto para compartirlo y distribuirlo fácilmente.

### Tareas

- Añadir `requirements.txt` o `pyproject.toml`.
- Preparar empaquetado con `PyInstaller`.
- Generar ejecutable para Windows.
- Evaluar builds para macOS y Linux.

### Resultado esperado

Proyecto listo para publicación como app utilizable por terceros.

## Fase 7: Documentación

### Objetivo

Mejorar la documentación para usuarios y para mantenimiento del proyecto.

### Tareas

- Ampliar el `README.md`.
- Añadir guía de desarrollo local.
- Documentar dependencias opcionales.
- Añadir troubleshooting por sistema operativo.
- Explicar limitaciones conocidas.

### Resultado esperado

Documentación suficiente tanto para uso final como para futuras contribuciones.

## Riesgos técnicos detectados

### Arranque con `TkinterDnD`

El bloque actual de inicialización merece revisión porque el patrón usado no es el habitual en `tkinter` y puede ser fuente de errores o comportamientos inesperados.

### Acoplamiento en un único archivo

Con toda la lógica concentrada en `font_installer.py`, cualquier cambio futuro aumenta el riesgo de romper otra parte del flujo.

### Dependencias del sistema

La instalación de fuentes y el refresco de caché dependen de particularidades del SO, por lo que se debe validar bien cada plataforma antes de considerar estable una release.

## Backlog recomendado

- Soporte para carpetas completas además de archivos sueltos.
- Vista previa de nombres de fuentes.
- Historial de instalaciones recientes.
- Opción para instalar en ámbito de usuario o global.
- Internacionalización de la interfaz.
- Icono de aplicación y branding básico.

## Próximo paso recomendado

Empezar por la `Fase 1`, corrigiendo el arranque de la aplicación y dejando una base estable para el primer commit y posteriores mejoras.
