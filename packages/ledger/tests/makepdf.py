"""A tiny PDF writer for tests: text placed at given positions, Helvetica, one or more pages. Enough for pdfplumber."""


def _esc(s):
    return s.replace('\\', '\\\\').replace('(', '\\(').replace(')', '\\)')


def make_pdf(path, pages):
    """pages: list of [(x, y, text)] (points from the bottom-left of a US Letter page)."""
    objs = []
    n_pages = len(pages)
    font_id = 3 + 2 * n_pages
    kids = ' '.join(f'{3 + 2 * i} 0 R' for i in range(n_pages))
    objs.append('<< /Type /Catalog /Pages 2 0 R >>')
    objs.append(f'<< /Type /Pages /Kids [{kids}] /Count {n_pages} >>')
    for i, items in enumerate(pages):
        stream = 'BT /F1 9 Tf ' + ' '.join(f'1 0 0 1 {x} {y} Tm ({_esc(t)}) Tj' for x, y, t in items) + ' ET'
        objs.append(f'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 {font_id} 0 R >> >> /Contents {4 + 2 * i} 0 R >>')
        objs.append(f'<< /Length {len(stream)} >>\nstream\n{stream}\nendstream')
    objs.append('<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>')
    out = bytearray(b'%PDF-1.4\n')
    offsets = []
    for i, o in enumerate(objs, 1):
        offsets.append(len(out))
        out += f'{i} 0 obj\n{o}\nendobj\n'.encode('latin-1')
    xref = len(out)
    out += f'xref\n0 {len(objs) + 1}\n0000000000 65535 f \n'.encode()
    out += ''.join(f'{o:010d} 00000 n \n' for o in offsets).encode()
    out += f'trailer\n<< /Size {len(objs) + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n'.encode()
    open(path, 'wb').write(bytes(out))


def lines_pdf(path, lines, x=50, top=740, step=14):
    make_pdf(path, [[(x, top - i * step, t) for i, t in enumerate(lines)]])
