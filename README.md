# ComparaHN

Comparador de modelos y precios de tiendas de Honduras. Sitio estático independiente de ChatGPT Sites.

Los archivos de la página están en la raíz: index.html, app.js, style.css, catalog.json y fotografías locales. GitHub Pages publica main / (root). No necesita compilación ni claves API.

## Editar
Edita estos archivos directamente y guarda los cambios en main. GitHub Pages publicará los cambios. El catálogo contiene una captura del 28 de noviembre de 2026: 211 modelos, 544 ofertas, 8 tiendas. Los precios NO se actualizan solos. Antes de cambiar un precio verifica modelo, variante, existencia y fecha en la tienda.

## Código y herramientas de mantenimiento
ComparaHN_codigo_y_herramientas.zip contiene el proyecto completo editable, los colectores Python, evidencias, imágenes y documentación. Descárgalo y extrae codigo/. El paquete conserva su estructura dist/, data/ y scripts/. En esta publicación las fotografías se colocaron en la raíz y sus referencias en catalog.json se adaptaron. Al regenerar un catálogo conserva esas referencias o publica la estructura dist/ completa con las imágenes.

Para probar localmente: python -m http.server 8000 y abrir http://localhost:8000 . No abrir index.html con doble clic porque el catálogo usa fetch.

Los favoritos y reportes se guardan solo en el navegador. No hay cuentas de clientes ni datos privados. Fotografías, marcas y fichas pertenecen a sus titulares.
