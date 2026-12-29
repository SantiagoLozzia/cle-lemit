"""Armado de los PDF emitidos: marca de agua, media firma en el margen y firmas completas al final.

- Las firmas se ubican siempre en la franja inferior de la última hoja (el margen inferior del Word
  institucional se amplió para dejarles lugar). Si el contenido llega a invadir esa franja, se agrega
  una hoja de firmas con el mismo encabezado y pie. La posición se guarda en los metadatos del PDF.
- Las firmas van solo en la última hoja, en el pie (sobre la numeración), cada firmante en su casilla
  (izquierda, centro o derecha).
"""
import logging
import re

import fitz

logger = logging.getLogger(__name__)

ZONA_PIE = 84          # pt reservados abajo (numeración de hojas, nota y pie institucional)
ZONA_ENCABEZADO = 118  # pt reservados arriba (logos, leyenda y línea EXPEDIENTE)
ALTO_FIRMA = 92        # alto del bloque de firma completa (imagen + leyenda)
ANCHO_FIRMA = 170
SEPARACION = 16        # espacio entre el último contenido y la firma


def _bloques(page):
    """Rectángulos ocupados en la página (texto, imágenes y dibujos)."""
    rects = []
    for b in page.get_text('blocks'):
        rects.append(fitz.Rect(b[:4]))
    try:
        for d in page.get_drawings():
            r = d.get('rect')
            if r is not None and (r.width > 0.5 or r.height > 0.5):
                rects.append(fitz.Rect(r))
    except Exception:
        pass
    return rects


def _fin_contenido(page):
    """Altura donde termina el contenido de la hoja, sin contar encabezado y pie institucionales."""
    ph = page.rect.height
    base = ZONA_ENCABEZADO
    for r in _bloques(page):
        if r.y1 > ph - ZONA_PIE:      # pie
            continue
        if r.height > ph * 0.8:       # fondos o marcos de página completa
            continue
        base = max(base, r.y1)
    return base


def _agregar_hoja_de_firmas(doc):
    """Hoja nueva con el mismo encabezado y pie que las demás (copiados de la primera hoja)."""
    pw, ph = doc[0].rect.width, doc[0].rect.height
    fuente = fitz.open(stream=doc.tobytes(), filetype='pdf')
    hoja = doc.new_page(width=pw, height=ph)
    pie_top = ph - ZONA_PIE + 6 if len(fuente) > 1 else ph - 62  # con una sola hoja se evita copiar la nota final
    hoja.show_pdf_page(fitz.Rect(0, 0, pw, ZONA_ENCABEZADO), fuente, 0, clip=fitz.Rect(0, 0, pw, ZONA_ENCABEZADO))
    hoja.show_pdf_page(fitz.Rect(0, pie_top, pw, ph), fuente, 0, clip=fitz.Rect(0, pie_top, pw, ph))
    fuente.close()


def _numerar_hojas(doc):
    """Pisa la numeración "Hoja X de Y hojas" de cada hoja con la correcta (si no está, la agrega).
    Devuelve la altura (línea base) a la que quedó la numeración en cada hoja."""
    total = len(doc)
    lineas_base = []
    for i, pg in enumerate(doc, start=1):
        pw, ph = pg.rect.width, pg.rect.height
        palabras = pg.get_text('words')
        rect = None
        for k in range(len(palabras) - 4):
            w = [x[4] for x in palabras[k:k + 5]]
            if w[0] == 'Hoja' and w[1].isdigit() and w[2] == 'de' and w[3].isdigit() and w[4].startswith('hoja'):
                rect = fitz.Rect(palabras[k][:4])
                for x in palabras[k + 1:k + 5]:
                    rect |= fitz.Rect(x[:4])
                break
        if rect is None:
            rect = fitz.Rect(pw - 62 - 140, ph - 79, pw - 62, ph - 66)
        borrar = fitz.Rect(rect.x0 - 3, rect.y0 - 1, rect.x1 + 2, rect.y1 + 1)
        try:
            pg.add_redact_annot(borrar, fill=(1, 1, 1))
            pg.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE)
        except Exception:
            logger.warning('No se pudo borrar la numeración original de la hoja %s', i)
        texto = f'Hoja {i} de {total} hojas'
        tam = max(8.0, min(10.5, rect.height / 1.35))
        largo = fitz.get_text_length(texto, fontname='Helvetica', fontsize=tam)
        base = rect.y1 - rect.height * 0.22
        pg.insert_text(
            fitz.Point(rect.x1 - largo, base), texto,
            fontsize=tam, fontname='Helvetica', color=(0, 0, 0),
        )
        lineas_base.append(base)
    return lineas_base


def preparar_pdf_emitido(pdf_bytes, texto_marca='LEMIT', codigo=None):
    """Hoja de firmas si hace falta, numeración correcta, marca de agua en todas las hojas y
    posición de las firmas en los metadatos. Devuelve los bytes del PDF; ante un error, el original."""
    try:
        doc = fitz.open(stream=pdf_bytes, filetype='pdf')
        ultima = doc[-1]
        pw, ph = ultima.rect.width, ultima.rect.height
        y_firmas = ph - ZONA_PIE - ALTO_FIRMA   # franja de firmas, en el pie de la última hoja
        if _fin_contenido(ultima) + SEPARACION > y_firmas:
            _agregar_hoja_de_firmas(doc)
        bases = _numerar_hojas(doc)
        if codigo:
            for pg, base in zip(doc, bases):
                pg.insert_text(
                    fitz.Point(86, base), f'Informe {codigo}', fontsize=8, fontname='Helvetica', color=(0.25, 0.25, 0.25),
                )
        for pg in doc:
            w, h = pg.rect.width, pg.rect.height
            centro = fitz.Point(w / 2, h / 2)
            ancho = fitz.get_text_length(texto_marca, fontname='Helvetica', fontsize=120)
            pg.insert_text(
                fitz.Point(w / 2 - ancho / 2, h / 2 + 120 * 0.35), texto_marca, fontsize=120, fontname='Helvetica',
                color=(0.6, 0.6, 0.6), fill_opacity=0.12, morph=(centro, fitz.Matrix(40)), overlay=False,
            )
        meta = dict(doc.metadata or {})
        meta['keywords'] = f'lemit_firma_y={y_firmas:.1f}'
        doc.set_metadata(meta)
        salida = doc.tobytes()
        doc.close()
        return salida
    except Exception:
        logger.exception('No se pudo preparar el PDF emitido (hojas, marca de agua y posición de firmas)')
        return pdf_bytes


def _y_firmas(doc):
    m = re.search(r'lemit_firma_y=([\d.]+)', (doc.metadata or {}).get('keywords') or '')
    if m:
        return float(m.group(1))
    return doc[-1].rect.height - ZONA_PIE - ALTO_FIRMA


def estampar_firma_final(doc, png_bytes, leyenda, casilla='izq'):
    """Firma completa y leyenda al final del informe (casilla izq, centro o der)."""
    page = doc[-1]
    pw = page.rect.width
    y = _y_firmas(doc)
    if casilla == 'der':
        x0 = pw - 40 - ANCHO_FIRMA
    elif casilla == 'centro':
        x0 = (pw - ANCHO_FIRMA) / 2
    else:
        x0 = 40
    x1 = x0 + ANCHO_FIRMA
    if png_bytes:
        try:
            page.insert_image(fitz.Rect(x0, y, x1, y + 50), stream=png_bytes)
        except Exception:
            logger.warning('No se pudo insertar la firma completa')
    page.insert_textbox(
        fitz.Rect(x0, y + 52, x1, y + ALTO_FIRMA - 4), leyenda, fontsize=7.5, fontname='Helvetica', align=fitz.TEXT_ALIGN_CENTER,
    )
