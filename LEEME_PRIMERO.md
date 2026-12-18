# ComparaHN — actualización mensual

Este paquete está preparado para **añadirse encima del repositorio actual** `henrrydrl/comparahn`.
No reemplaces los archivos existentes `index.html`, `app.js`, `style.css`, `ofertas.html`, `ofertas.js`,
`deals.json`, `catalog.json` ni las fotografías.

## Archivos que debes copiar a la raíz del repositorio

- `.github/workflows/actualizar-precios.yml`
- `scripts/actualizar_precios.py`
- `requirements.txt`
- `data/price-history.json`

La estructura quedará así:

```text
comparahn/
├── index.html                 (conservar el actual)
├── app.js                     (conservar el actual)
├── style.css                  (conservar el actual)
├── catalog.json               (conservar el actual)
├── ofertas.html               (conservar el actual)
├── ofertas.js                 (conservar el actual)
├── deals.json                 (conservar el actual)
├── requirements.txt           (añadir)
├── scripts/
│   └── actualizar_precios.py  (añadir)
├── data/
│   └── price-history.json     (añadir)
└── .github/
    └── workflows/
        └── actualizar-precios.yml (añadir)
```

## Cómo se comporta

- Corre automáticamente el día 1 de cada mes a las 06:15 hora de Honduras.
- También se puede ejecutar manualmente desde GitHub → Actions → Actualizar precios ComparaHN → Run workflow.
- Lee las URL que ya están en `catalog.json`; no necesitas crear otra lista de productos.
- Busca precios públicos en datos JSON-LD, metadatos y algunos atributos HTML.
- Si encuentra un precio distinto, actualiza `price` y guarda el anterior en `previousPrice`.
- Guarda una sola captura mensual por producto, tienda y URL. Si se ejecuta más de una vez en el mismo mes, reemplaza la captura de ese mes en lugar de duplicarla.
- Si no puede leer una página, conserva el último precio conocido y marca la oferta como `priceIsStale: true`; no inventa ni borra el precio.
- No modifica `deals.json` ni las ofertas de Superdescuentos.

## Activar

1. Abre `https://github.com/henrrydrl/comparahn`.
2. Copia los cuatro archivos/carpetas de este paquete a las mismas rutas del repositorio. Si GitHub pregunta, conserva y combina las carpetas.
3. Confirma el cambio en la rama `main`.
4. En GitHub, abre **Settings → Actions → General** y verifica que los workflows tengan permiso de escritura del contenido del repositorio (**Read and write permissions**).
5. Abre **Actions** y ejecuta una vez **Actualizar precios ComparaHN** con **Run workflow**.
6. Revisa el resumen del workflow y el archivo `data/price-history.json`.

## Importante sobre las tiendas

El proceso automático no puede garantizar que todas las tiendas permitan lectura automática. Algunas bloquean bots, cargan el precio con JavaScript o no publican metadatos. Esas ofertas quedarán marcadas como no verificadas y conservarán el último precio conocido. La automatización no debe interpretarse como confirmación de disponibilidad; el comprador debe confirmar precio y existencias en la tienda.

El catálogo actual permanece intacto. Este paquete no reemplaza el diseño, las fotos ni la funcionalidad existente de ComparaHN.
