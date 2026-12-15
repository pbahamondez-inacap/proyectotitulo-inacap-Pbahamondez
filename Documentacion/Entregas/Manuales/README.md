# Manuales del SGSI

Documentación de usuario e instalación del **Sistema de Gestión de Seguridad de la Información**
del Hospital Clínico Félix Bulnes Cerda.

| Archivo | Contenido | Páginas |
|---|---|---|
| `Manual_de_Usuario_SGSI.pdf` / `.docx` | Operación de los nueve módulos, roles, permisos, ticketera, canal público y buenas prácticas. | 33 |
| `Manual_de_Instalacion_SGSI.pdf` / `.docx` | Prerrequisitos, instalación local, despliegue en producción con PostgreSQL/Nginx, configuración, respaldos y mantención. | 30 |

La versión PDF es la versión de distribución; la versión DOCX permite edición controlada. El
índice de ambos documentos se genera con números de página reales a partir del PDF.

## Capturas de pantalla

Las imágenes de la interfaz se capturaron desde la aplicación en ejecución (backend en el puerto
8000 y frontend Vite en el 5173) con datos de demostración. Los originales están en `img/` y las
versiones optimizadas usadas en los documentos, en `img/optimized/`.

Para regenerarlas, con el backend y el frontend en ejecución:

```bash
PLAYWRIGHT_CORE=/ruta/a/playwright-core/index.mjs \
  node scripts/capture_manuales.mjs Documentacion/Entregas/Manuales/img
```

El script usa Playwright y los usuarios demo (`miguel.godoy` y `admin.sistema`, clave `demo123`);
ajuste la ruta de `PLAYWRIGHT_CORE` al paquete instalado en su entorno.

## Regeneración de los documentos

Requisitos: Python con `python-docx` y `pypdf`, más LibreOffice Kit para la conversión a PDF. Los
scripts `scripts/manual_docx.py`, `scripts/build_manual_usuario.py` y
`scripts/build_manual_instalacion.py` resuelven las rutas del entorno de publicación usado por
DeepSeek Harness; si se ejecutan en otro entorno, ajuste las constantes `NODE` y `CLI` de
`scripts/manual_docx.py`.

```bash
python3 -m pip install python-docx pypdf
python3 scripts/build_manual_usuario.py
python3 scripts/build_manual_instalacion.py
```

Cada script compila el DOCX, lo convierte a PDF, calcula la página de cada sección y vuelve a
compilar para que el índice quede consistente. Los documentos se sobrescriben en esta carpeta.

## Estructura

```
Manuales/
├── Manual_de_Usuario_SGSI.docx / .pdf
├── Manual_de_Instalacion_SGSI.docx / .pdf
├── img/                 # capturas originales (2880 px)
│   └── optimized/       # capturas usadas en los manuales
└── README.md
```
