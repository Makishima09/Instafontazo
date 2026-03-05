# Planning Maestro

## Visión del proyecto

`Instafontazo` no debe quedarse en una simple interfaz para hacer clic sobre "instalar fuente", porque ese flujo ya existe de forma nativa en el sistema operativo. La oportunidad real del producto está en resolver problemas que el instalador nativo no resuelve bien:

- instalación masiva sin fricción
- validación previa antes de tocar el sistema
- detección de duplicados y conflictos
- organización por colecciones o packs
- visibilidad clara del resultado de cada acción
- flujo más rápido para diseñadores, creadores de contenido y usuarios que manejan muchas fuentes

La visión debe evolucionar de "instalador de fuentes" a "herramienta de gestión rápida de fuentes".

## Problema que resuelve

El método nativo sirve para instalar una fuente aislada, pero se vuelve pobre cuando el usuario necesita trabajar con lotes, revisar varias familias, evitar duplicados, entender qué pasó tras la instalación o preparar paquetes de trabajo.

`Instafontazo` debe destacar precisamente ahí:

1. reducir tiempo operativo
2. evitar errores repetitivos
3. dar contexto antes de instalar
4. facilitar flujos por lotes
5. ofrecer una experiencia más clara que la del sistema

## Posicionamiento diferencial

### Lo que hace el sistema operativo

- instalar una fuente individual
- mostrar un flujo básico de confirmación
- dejar la organización y verificación en manos del usuario

### Lo que debe hacer `Instafontazo`

- manejar varias fuentes a la vez
- revisar conflictos antes de instalar
- mostrar información útil de cada archivo
- agrupar fuentes por colección o proyecto
- registrar resultados con trazabilidad
- permitir repetir flujos comunes sin fricción

## Estado actual

### Lo que ya existe

- detección del sistema operativo
- instalación en directorios de usuario para Windows, macOS y Linux
- refresco de caché en Linux
- registro de fuente en Windows
- interfaz clara con cola, botones y log
- soporte opcional para drag & drop

### Lo que todavía no diferencia al producto

- la propuesta sigue muy centrada en "agregar fuentes"
- no hay previsualización real del contenido tipográfico
- no hay análisis previo del lote
- no hay detección avanzada de duplicados o familias relacionadas
- no hay organización por packs, proyectos o sesiones
- no hay historial de acciones ni trazabilidad útil

### Limitaciones técnicas actuales

- lógica y UI acopladas en un solo archivo
- arranque frágil con `TkinterDnD`
- ausencia de tests automatizados
- sin empaquetado para distribución
- validación de duplicados basada solo en nombre de archivo
- documentación todavía orientada al MVP

## Objetivo general

Transformar el proyecto en una utilidad diferenciada de gestión de fuentes, donde la instalación sea solo una parte del flujo, no el producto completo.

## Principios de producto

### 1. Instalar no es suficiente

Cada mejora debe responder a la pregunta: "¿Qué hace esto mejor que el flujo nativo del sistema?"

### 2. Priorizar trabajo por lotes

El foco debe estar en usuarios que manejan varias fuentes a la vez, no en el caso trivial de una sola fuente.

### 3. Dar contexto antes de ejecutar

La app debe ayudar a decidir antes de instalar, no solo informar después.

### 4. Reducir incertidumbre

El usuario debe saber qué fuentes son nuevas, cuáles ya existen, cuáles pueden entrar en conflicto y qué resultado tuvo cada acción.

### 5. Mantener simplicidad visual

Aunque el producto gane capacidades, la interfaz debe seguir siendo rápida, clara y con baja fricción.

## Prioridades estratégicas

1. Definir una propuesta de valor distinta al instalador nativo.
2. Añadir funciones de análisis y gestión previa a la instalación.
3. Estabilizar la base técnica para soportar esas funciones.
4. Mejorar la experiencia de lotes y colecciones.
5. Añadir testing y distribución.

## Roadmap por fases

## Fase 1: Redefinir el producto

### Objetivo

Convertir el proyecto de un instalador visual a una herramienta de flujo de trabajo para fuentes.

### Tareas

- Definir claramente el perfil principal de usuario.
- Decidir cuáles son las funciones diferenciales mínimas.
- Replantear la narrativa del producto en `README.md`.
- Alinear nombre, mensajes y roadmap con la idea de gestión, no solo instalación.

### Resultado esperado

Una dirección de producto clara, con valor reconocible frente al método nativo del sistema.

## Fase 2: Análisis previo de fuentes

### Objetivo

Hacer que la app ayude antes de instalar, no solo durante la instalación.

### Tareas

- Mostrar metadatos básicos de la fuente.
- Detectar archivos repetidos, nombres equivalentes y conflictos previsibles.
- Identificar familias tipográficas relacionadas dentro de un mismo lote.
- Añadir validaciones previas al proceso de copia.
- Permitir revisar el lote antes de confirmar la instalación.

### Resultado esperado

El usuario entiende qué está a punto de instalar y evita errores antes de tocar el sistema.

## Fase 3: Gestión por lotes y colecciones

### Objetivo

Crear flujos que el sistema operativo no ofrece de forma cómoda.

### Tareas

- Soportar carpetas completas además de archivos sueltos.
- Permitir guardar colecciones o packs.
- Añadir sesiones recientes o historial de importación.
- Facilitar reintentos sobre fallos sin rehacer todo el proceso.
- Preparar una base para futuras acciones por proyecto.

### Resultado esperado

Una herramienta útil para usuarios que trabajan con volúmenes de fuentes o repiten flujos con frecuencia.

## Fase 4: UX diferenciadora

### Objetivo

Hacer visible la ventaja del producto desde la primera interacción.

### Tareas

- Añadir preview visual del texto con la fuente si es técnicamente viable.
- Mejorar el resumen del lote antes y después de instalar.
- Mostrar estados más ricos que "éxito" o "error".
- Permitir filtrar, eliminar o revisar elementos concretos de la cola.
- Diseñar una interfaz más orientada a revisión y control.

### Resultado esperado

Una experiencia claramente más útil y más informativa que la del flujo nativo.

## Fase 5: Estabilización técnica

### Objetivo

Preparar la base del código para soportar nuevas capacidades sin fragilidad.

### Tareas

- Simplificar el bloque `__main__`.
- Revisar la integración con `TkinterDnD`.
- Garantizar fallback limpio cuando `tkinterdnd2` no esté instalado.
- Separar lógica de instalación, utilidades de plataforma y UI.
- Reducir acoplamiento entre widgets y operaciones de sistema.

### Posible estructura futura

```text
project/
  font_installer.py
  installer.py
  platform_utils.py
  font_analyzer.py
  collections.py
  ui.py
  README.md
  planning.md
```

### Resultado esperado

Código mantenible y preparado para crecer más allá del MVP actual.

## Fase 6: Robustez de instalación

### Objetivo

Mantener la instalación como parte sólida del producto, aunque ya no sea su única propuesta de valor.

### Tareas

- Mejorar la detección de fuentes ya instaladas.
- Estandarizar mensajes de error y estados de resultado.
- Revisar el comportamiento del registro en Windows.
- Mejorar el manejo de permisos y errores del sistema.
- Añadir trazabilidad de acciones realizadas sobre cada fuente.

### Resultado esperado

Proceso de instalación confiable, explicable y apto para lotes grandes.

## Fase 7: Testing

### Objetivo

Reducir regresiones y validar el comportamiento técnico y funcional del producto.

### Tareas

- Crear tests para `get_font_dir()`.
- Crear tests para validación de extensiones y análisis previo.
- Mockear filesystem, subprocess y registro de Windows para `install_font()`.
- Añadir pruebas de regresión para lotes, duplicados y estados de UI.

### Resultado esperado

Más confianza al evolucionar el producto sin romper el flujo principal.

## Fase 8: Distribución

### Objetivo

Poner la herramienta en manos de usuarios reales con la menor fricción posible.

### Tareas

- Añadir `requirements.txt` o `pyproject.toml`.
- Preparar empaquetado con `PyInstaller`.
- Generar ejecutable para Windows.
- Evaluar builds para macOS y Linux.

### Resultado esperado

Proyecto listo para ser probado y distribuido fuera del entorno de desarrollo.

## Fase 9: Documentación y narrativa

### Objetivo

Explicar el producto como una herramienta de gestión de fuentes y no solo como un instalador.

### Tareas

- Reescribir `README.md` con una propuesta de valor clara.
- Añadir casos de uso reales.
- Documentar ventajas frente al flujo nativo.
- Añadir guía de desarrollo local y troubleshooting.
- Mantener visible el roadmap estratégico.

### Resultado esperado

Una documentación alineada con el posicionamiento real del producto.

## Funciones diferenciales candidatas

Estas funciones son las que más pueden separar a `Instafontazo` del uso nativo del sistema:

- preview de fuentes
- análisis de metadatos
- detección de duplicados y conflictos
- instalación por carpetas y por lotes
- colecciones o packs guardados
- historial de instalaciones
- filtros por estado
- validación previa antes de instalar
- reintento selectivo de errores
- resumen final exportable

## Riesgos técnicos detectados

### Arranque con `TkinterDnD`

El bloque actual de inicialización merece revisión porque el patrón usado no es el habitual en `tkinter` y puede causar errores o comportamientos inesperados.

### Acoplamiento en un único archivo

Con toda la lógica concentrada en `font_installer.py`, cualquier cambio futuro complica añadir análisis, colecciones y estados más ricos.

### Dependencias del sistema

La instalación de fuentes y el refresco de caché dependen de particularidades del SO, por lo que se debe validar bien cada plataforma antes de considerar estable una release.

### Riesgo de poco valor percibido

Si la app solo instala fuentes con una UI más agradable, el usuario puede no percibir suficiente ventaja frente al método nativo.

## Backlog recomendado

- Soporte para carpetas completas además de archivos sueltos.
- Preview de una frase editable con cada fuente.
- Clasificación por familia, estilo y peso.
- Packs de proyecto o colecciones guardadas.
- Historial de sesiones recientes.
- Opción para instalar en ámbito de usuario o global.
- Internacionalización de la interfaz.
- Icono de aplicación y branding básico.

## Próximo paso recomendado

Trabajar primero la diferenciación mínima del producto: análisis previo del lote, detección de duplicados y una experiencia de revisión más útil que la instalación nativa del sistema.
