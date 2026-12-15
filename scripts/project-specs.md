# Especificación Normalizada del Proyecto

## 1. Rol y Objetivo General

* **Rol:** Arquitecto de Soluciones experto en software moderno de desarrollo móvil.
* **Propósito de la aplicación:** Aplicación móvil personal para el registro, seguimiento, gestión y análisis estadístico de hábitos de lectura.
* **Distribución y dispositivos objetivo:** Uso estrictamente personal (sin publicación en App Store ni Google Play). Instalación directa en dos dispositivos Android:
1. **Motorola G8 Power Lite** con Android 10 (API 29) — entorno de pruebas.
2. **Samsung Galaxy A17 / S17 (Galaxy 17)** con Android 16 (API 36) — dispositivo principal/final.


* **Alcance de la fase actual:** Planificación y documentación arquitectónica completa antes de escribir código.

---

## 2. Reglas de Negocio y Modelo de Datos

### 2.1 Estructura de un Registro de Lectura

Cada lectura es un registro independiente (incluyendo relecturas, que se almacenan como registros distintos con su propio identificador y fechas).

* **Campos base del histórico JSON:**
* `id`: Identificador único.
* `nombre`: Título del libro.
* `autor`: Nombre del autor.
* `formato`: `1` = Físico (libros, revistas), `2` = Digital (Kindle, Google Play Books).
* `idioma`: `"es"` = Español, `"en"` = Inglés.
* `comenzado`: Fecha de inicio de lectura.
* `terminado`: Fecha de finalización de lectura; `"0000-00-00"` o `null` cuando la lectura sigue abierta/no terminada.
* `creado`: Marca de tiempo de creación.
* `modificado`: Marca de tiempo de última modificación.
* `owner`: Siempre `"1"` (usuario único).



### 2.2 Reglas de Fechas y Zona Horaria (UTC-6)

* **Fechas de lectura (`comenzado` y `terminado`):** Se tratan como **fechas calendario puras (`YYYY-MM-DD`)** sin desplazamiento por zona horaria. Esto evita que un libro iniciado o terminado cerca del fin de mes o año cambie de día, mes o año en estadísticas al convertirse a UTC.
* **Marcas de control y sincronización (`creado` y `modificado`):** Se normalizan a formato **ISO/UTC (`Z`)** asumiendo **UTC-6** (Ciudad de México) cuando el valor de origen no incluya zona horaria explícita (por ejemplo, `"2024-05-13 19:37:27"` en `UTC-6` → `"2024-05-14T01:37:27.000Z"`).
* **Simplicidad en la conversión:** Se acepta el desplazamiento natural de `UTC-6` sin ajustes especiales históricos por cambios de horario (como diferencias antes y después de 2022), manteniendo la normalización simple y determinista para la sincronización *Last-Write-Wins*.

### 2.3 Prevención de Duplicados y Normalización en Importación

* **En importación de JSON histórico:** El proceso de importación limpia y normaliza títulos y autores antes de persistirlos en base de datos (eliminando variaciones como `"Philip K, Dick"` vs `"Philip Dick"`, `"Kurt Vonnegut Jr."` vs `"Kurt Vonnegut"`, o `"2 B R 0 2 B"` vs `"2br02b"`), de modo que las consultas y métricas lean datos ya unificados.
* **En captura manual (CRUD):**
1. Mientras el usuario escribe autor y título, se consulta en tiempo real (con *debounce* corto en SQLite local) las lecturas ya registradas de ese autor (normalizando acentos, mayúsculas, puntuación y espacios).
2. Se muestra una lista compacta de coincidencias debajo del campo con la acción **"Usar este título / Registrar nueva lectura de este libro"** para reutilizar el nombre canónico y registrar la relectura sin crear variantes inconsistentes.



### 2.4 Ciclo de Vida de Lecturas Abiertas y Abandonadas

El cálculo de antigüedad de una lectura abierta (`terminado` vacío, `"0000-00-00"` o `null`) se mide en días transcurridos desde `comenzado` (como fecha calendario `YYYY-MM-DD`):

* **Más de 2 meses (> 60 días) sin cerrar:** Se activa un *badge* o aviso en la interfaz invitando a:
1. Cerrar la lectura con fecha de término.
2. Marcarla explícitamente como abandonada (`status = 'abandoned'`).
3. Mantenerla en curso/pausada.


* **Más de 3 meses (> 90 días) sin cerrar:** Se clasifica automáticamente en las gráficas como lectura abandonada, salvo que el usuario la haya marcado explícitamente como activa o pausada.

---

## 3. Funcionalidades Requeridas

1. **CRUD Completo de Lecturas:** Crear, consultar, editar y eliminar registros de lectura en almacenamiento local.
2. **Importación y Exportación JSON:**
* Importar archivo `.json` histórico o respaldos externos con mapeo de esquema, validación y normalización automática hacia la base de datos local (aplicando `YYYY-MM-DD` a `comenzado`/`terminado` e ISO/UTC con `UTC-6` a `creado`/`modificado`).
* Exportar toda la base de datos local a un archivo `.json`.
* Uso del selector nativo de archivos del sistema (*Document Picker / Storage Access Framework* vía Expo) para garantizar compatibilidad sin fricciones entre Android 10 (API 29) y Android 16 (API 36).


3. **Dashboard Analítico y Gráficas:**
* Total de libros leídos por mes, por año e histórico acumulado.
* Distribución de lecturas por idioma (`es` vs `en`).
* Porcentaje de lecturas por formato (físico vs digital).
* Ranking de libros más releídos.
* Autor favorito (calculado por mayor cantidad de libros leídos del autor).
* Año más productivo y año menos productivo.
* Gráficas dedicadas de lecturas abandonadas y tasa de finalización.


4. **Sincronización Manual con la Nube:**
* Operación **100% Local-First** en SQLite para todas las operaciones cotidianas.
* Botón explícito de sincronización manual contra el backend remoto cuando el usuario decida sincronizar.


5. **Portadas Placeholder Aleatorias:**
* Sin subida ni almacenamiento de portadas personalizadas en base de datos.
* Conjunto fijo de 5 imágenes *placeholder* genéricas predefinidas incluidas en los assets de la app; en cada renderizado se asigna una de ellas de forma aleatoria sin persistir dicha asociación.


6. **Internacionalización y Apariencia:**
* Soporte multi-idioma: **Inglés (por defecto)** y **Español**.
* Soporte de **Modo Claro** y **Modo Oscuro**.



---

## 4. Arquitectura Técnica y Stack Tecnológico

### 4.1 Frontend Móvil

* **Framework:** React Native + Expo SDK usando **TypeScript**.
* **Política de versiones:** Utilizar la última versión estable oficial de Expo SDK y su versión de React Native totalmente compatible (verificando la compatibilidad real sin forzar versiones experimentales o inestables).
* **Arquitectura de software:** Arquitectura Limpia (*Clean Architecture*) con separación clara de capas (dominio, datos/persistencia, casos de uso, presentación) y estructura de carpetas estándar para React Native + Expo.
* **Base de datos local:** SQLite en el dispositivo.

### 4.2 Backend y Sincronización Remota

* **Backend API:** Python + FastAPI exponiendo endpoints REST para sincronización.
* **Base de datos en la nube:** PostgreSQL alojado en **Neon** (plan gratuito).
* **Seguridad (sin sistema de cuentas):** Al ser un único usuario (`owner = "1"`), no hay login de usuarios; la comunicación con FastAPI se protege mediante HTTPS y un secreto de API (`X-API-Key` o `Bearer Token`) almacenado en el dispositivo con `expo-secure-store`.
* **Resolución de conflictos (Last-Write-Wins):** Al ejecutar la sincronización manual, se compara el campo `modificado` normalizado en ISO/UTC (asumiendo `UTC-6` cuando aplique); prevalece el registro con la marca de tiempo más reciente, aplicando una regla determinista en caso de empate exacto y registrando el resultado.

---

## 5. Diseño UX/UI

* Sin diseño previo en Figma.
* Estilo visual sobrio, minimalista y basado en líneas rectas.
* Uso consistente de iconografía en botones, acciones y secciones para facilitar la navegación y usabilidad.
* Prioridad absoluta a la simplicidad funcional y estabilidad sobre adornos complejos.

---

## 6. Documentación y Diagramación del Proyecto

* Incorporar una carpeta dedicada a documentación dentro del propio repositorio de React Native + Expo.
* Todos los flujos de datos y arquitectura se documentarán en formato **Mermaid Chart** (texto plano compatible con `mermaid.live`), sirviendo como fuente única de verdad para el desarrollo.
* Cada diagrama y especificación de módulo debe detallar con precisión:
* Entradas y salidas.
* Estados de interfaz y datos (`cargando`, `vacío`, `error`, `éxito`).
* Contratos de datos por módulo.