# Fuentes del borrador del 26 de noviembre de 2026

Los puntos de entrada son [en/main.tex](en/main.tex) y [es/main.tex](es/main.tex). Cada versión contiene resumen, Introducción, Datos y métodos, Resultados, Discusión, Conclusiones, declaraciones y tablas suplementarias. Ambas comparten [la bibliografía](refs.bib) y los cinco archivos vectoriales de [figuras](figures/).

## Compilación

Se necesita una distribución TeX con pdfLaTeX, BibTeX, latexmk y la clase elsarticle. Para español se necesita el paquete babel-spanish y se recomiendan los patrones de separación silábica de español. Ejecutar desde esta carpeta:

    (cd en && latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex)
    (cd es && latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex)

Cada comando genera el PDF dentro de su carpeta de idioma. Los PDF de lectura archivados permanecen en la carpeta superior.

## Procedencia y comprobación

El árbol original que sirvió de base a los PDF del día 25 no estaba disponible en su ruta anterior. Los PDF del 26 se habían obtenido al editar el párrafo de ARPA Lazio directamente sobre los PDF de lectura. Esta carpeta reconstruye un proyecto editable con los registros de edición de LaTeX, la Discusión del día 26 y una copia archivada de la bibliografía y de la tabla S2. Se cotejaron las entradas bibliográficas que diferían con el PDF. Las cinco figuras se extrajeron de los objetos PDF vectoriales del borrador inglés y conservan la paleta publicada.

Se compiló cada idioma y se cotejó el texto completo extraído con los PDF archivados, normalizando los saltos de línea, la separación silábica y el espaciado de la notación matemática. Coinciden el texto y el número de páginas, 26 en inglés y 27 en español. Los PDF recompilados son nuevas compilaciones y sus bytes pueden diferir de los PDF archivados.

## Revisión de contenido

- La edición inglesa de preenvío del 7 de diciembre recoge el resultado de la calibración en España. La validación preespecificada de Chipre quedó sin ejecutar al no alcanzarse el mínimo de concordancia de la fila 61. La versión española se conserva como borrador anterior y aún no incorpora este desenlace.
- Métodos ya recoge las diferencias entre la implementación evaluada y el procedimiento oficial: la longitud y posición de la ventana, el redondeo del fondo a entero y el recorte a cero de cargas netas negativas.
