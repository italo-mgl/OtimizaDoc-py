import fitz  # PyMuPDF
from PIL import Image, ImageDraw
import os
from datetime import datetime

# ===========================================================
# CONFIGURAÇÕES
# ===========================================================
INPUT_PDF = "entrada.pdf"
OUTPUT_PDF = "resultado_final.pdf"

TEMP_IMAGE_RAW = "temp_raw.jpg"
TEMP_IMAGE_CLEAN = "temp_clean.jpg"
TEMP_IN = "temp_declaracao_in.pdf"
TEMP_OUT = "temp_declaracao_out.pdf"

MM_TO_POINTS = 3 / 25.4 * 72  # mm → pontos PDF

LINK_ANCHOR = (
    "https://www.correios.com.br/enviar/"
    "proibicoes-erestricoes/proibicoes-e-restricoes."
)
ASSINATURA_ANCHOR = "Assinatura do Declarante/Remetent"

# ===========================================================
# FUNÇÕES DE EXTRAÇÃO E EDIÇÃO DE DECLARAÇÃO
# ===========================================================

def extract_spans(page):
    spans = []
    data = page.get_text("dict")
    for block in data.get("blocks", []):
        if "lines" not in block:
            continue
        for line in block["lines"]:
            for span in line["spans"]:
                spans.append({
                    "text": span["text"],
                    "x": span["bbox"][0],
                    "y": span["bbox"][1],
                    "size": span["size"]
                })
    return spans

def find_top_amevest_index(spans):
    candidates = []
    for i, s in enumerate(spans):
        t = s["text"].lower().replace(" ", "").replace("\u00a0", "")
        if "amevest" in t:
            candidates.append((i, s["y"]))
    return min(candidates, key=lambda x: x[1])[0] if candidates else None

def find_anchor_y(spans, anchor_text):
    for s in spans:
        if anchor_text.lower() in s["text"].lower():
            return s["y"]
    return None

def find_lei_y(spans, start_y):
    if start_y is None:
        return None
    for s in spans:
        t = s["text"].lower().replace(" ", "").replace("\u00a0", "")
        if s["y"] > start_y and "constitui" in t and "crime" in t and "tribut" in t:
            return s["y"]
    return None

def filter_declaration_spans(spans, top_amevest_index, correios_y, lei_y):
    filtered = []
    for i, s in enumerate(spans):
        t = s["text"].lower().replace(" ", "").replace("\u00a0", "")
        if "shopname" in t:
            continue
        if "amevest" in t and i == top_amevest_index:
            continue
        if correios_y and s["y"] > correios_y:
            if t == "de" or t.startswith("observação"):
                continue
            if lei_y and abs(s["y"] - lei_y) < 25:
                continue
        filtered.append(s)
    return filtered

def render_clean_page(page, output_image):
    data = page.get_text("dict")
    for block in data.get("blocks", []):
        if "lines" not in block:
            continue
        for line in block["lines"]:
            for span in line["spans"]:
                page.add_redact_annot(fitz.Rect(span["bbox"]), fill=(1, 1, 1))
    page.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE)

    mat = fitz.Matrix(150/72, 150/72)  # Mantendo DPI principal
    pix = page.get_pixmap(matrix=mat, alpha=False)
    img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    img.save(output_image, format="JPEG", dpi=(150, 150))
    img.close()

def clean_image_regions(img_path, page_w, page_h, correios_y, assinatura_y, output_clean_image):
    img = Image.open(img_path).convert("RGB")
    draw = ImageDraw.Draw(img)

    px_mm_y = img.height / (page_h / 72 * 25.4)
    px_mm_x = img.width / (page_w / 72 * 25.4)

    # Cabeçalho
    header_rect = [
        int(img.width*0.02),
        int((page_h*0.02)*img.height/page_h - 2*px_mm_y),
        int(img.width*0.98),
        int((page_h*0.12)*img.height/page_h - 1*px_mm_y)
    ]
    draw.rectangle(header_rect, fill=(255, 255, 255))

    # Bloco intermediário
    if correios_y:
        y_start = int((correios_y*img.height/page_h) + 4*px_mm_y)
    else:
        y_start = int(img.height*0.70)
    third_height = int(8*px_mm_y)
    middle_rect = [
        int(img.width*0.25 - 43*px_mm_x),
        y_start,
        int(img.width*0.25 - 43*px_mm_x + img.width*0.5 + 32*px_mm_x),
        y_start + third_height
    ]
    draw.rectangle(middle_rect, fill=(255, 255, 255))

    # Rodapé / assinatura
    if assinatura_y:
        y_top = int((assinatura_y*img.height/page_h) + 7.3*px_mm_y)
    else:
        y_top = int(img.height*0.85)
    half_height = int((img.height - y_top)/2)
    footer_rect = [
        int(img.width*0.02),
        y_top,
        int(img.width*0.98),
        y_top + half_height
    ]
    draw.rectangle(footer_rect, fill=(255, 255, 255))

    img.save(output_clean_image, format="JPEG", dpi=(150, 150))
    img.close()

def rebuild_pdf(image_path, page_w, page_h, spans):
    image_offset_mm = 25
    text_offset_mm = 22

    image_offset_points = image_offset_mm / 25.4 * 72
    text_offset_points = text_offset_mm / 25.4 * 72

    doc = fitz.open()
    page = doc.new_page(width=page_w, height=page_h)

    # Insere imagem com deslocamento vertical
    rect = fitz.Rect(0, -image_offset_points, page_w, page_h - image_offset_points)
    page.insert_image(rect, filename=image_path)

    declaracao_y = None
    codigo_rast_y = None
    for s in spans:
        text_lower = s["text"].lower()
        if "declaração de conteúdo" in text_lower:
            declaracao_y = s["y"]
        if "código de rastreamento:" in text_lower:
            codigo_rast_y = s["y"]

    if declaracao_y is not None and codigo_rast_y is not None:
        codigo_novo_y = declaracao_y + 12
    else:
        codigo_novo_y = codigo_rast_y

    # Insere textos filtrados com ajuste
    for s in spans:
        text_lower = s["text"].lower()
        if "declaração de conteúdo" in text_lower:
            y_pos = s["y"]
        elif "código de rastreamento:" in text_lower:
            y_pos = codigo_novo_y
        elif codigo_rast_y is not None and abs(s["y"] - codigo_rast_y) < 1:
            y_pos = codigo_novo_y
        else:
            y_pos = s["y"] - text_offset_points

        page.insert_text((s["x"], y_pos), s["text"], fontsize=s["size"], fontname="helv")

    return doc

def editar_declaracao(input_pdf: str, output_pdf: str) -> None:
    try:
        doc = fitz.open(input_pdf)
        page = doc[0]
        page_w, page_h = page.rect.width, page.rect.height

        spans = extract_spans(page)
        top_amevest = find_top_amevest_index(spans)
        correios_y = find_anchor_y(spans, LINK_ANCHOR)
        assinatura_y = find_anchor_y(spans, ASSINATURA_ANCHOR)
        lei_y = find_lei_y(spans, correios_y)
        filtered_spans = filter_declaration_spans(spans, top_amevest, correios_y, lei_y)

        render_clean_page(page, TEMP_IMAGE_RAW)
        clean_image_regions(TEMP_IMAGE_RAW, page_w, page_h, correios_y, assinatura_y, TEMP_IMAGE_CLEAN)

        final_doc = rebuild_pdf(TEMP_IMAGE_CLEAN, page_w, page_h, filtered_spans)

        # Insere a data 2 mm abaixo da âncora + 9 mm extras (total 11 mm)
        data_atual = datetime.now().strftime("%d/%m/%Y")
        data_offset_points = 2 / 25.4 * 72
        extra_offset_points = 9 / 25.4 * 72
        image_offset_points = 25 / 25.4 * 72

        if correios_y is not None:
            y_pos = correios_y - image_offset_points + data_offset_points + extra_offset_points
        else:
            y_pos = page_h / 2

        for page in final_doc:
            font_size = 15
            text_length = fitz.get_text_length(data_atual, fontname="helv", fontsize=font_size)
            x_pos = (page_w - text_length) / 2 - (80 / 25.4 * 72)  # 80 mm à esquerda
            page.insert_text((x_pos, y_pos), data_atual, fontsize=font_size, fontname="helv", fill=(0,0,0))

        final_doc.save(output_pdf)
        final_doc.close()

    finally:
        for f in [TEMP_IMAGE_RAW, TEMP_IMAGE_CLEAN]:
            if os.path.exists(f):
                os.remove(f)
        doc.close()

# ===========================================================
# FUNÇÕES DE DETECÇÃO DE PÁGINAS
# ===========================================================

def is_declaracao(page: fitz.Page) -> bool:
    text = page.get_text().lower()
    return (
        "declaração" in text
        or "assinatura do declarante" in text
        or "constitui crime" in text
    )

def identificar_paginas(doc: fitz.Document):
    etiquetas = []
    declaracoes = []
    encontrou_declaracao = False
    for i, page in enumerate(doc):
        if not encontrou_declaracao and is_declaracao(page):
            encontrou_declaracao = True
        if encontrou_declaracao:
            declaracoes.append(i)
        else:
            etiquetas.append(i)
    return etiquetas, declaracoes

# ===========================================================
# PIPELINE PRINCIPAL
# ===========================================================

def processar_pdf():
    original = fitz.open(INPUT_PDF)
    novo_pdf = fitz.open()

    etiquetas, declaracoes = identificar_paginas(original)

    print(f"📄 Etiquetas detectadas: {etiquetas}")
    print(f"📄 Declarações detectadas: {declaracoes}")

    # Copia etiquetas inalteradas
    for idx in etiquetas:
        novo_pdf.insert_pdf(original, from_page=idx, to_page=idx)

    # Processa declarações
    for ordem, idx in enumerate(declaracoes, start=1):
        print(f"➡ Processando declaração {ordem} (página {idx})")

        temp_doc = fitz.open()
        temp_doc.insert_pdf(original, from_page=idx, to_page=idx)
        temp_doc.save(TEMP_IN)
        temp_doc.close()

        editar_declaracao(TEMP_IN, TEMP_OUT)

        novo_pdf.insert_pdf(fitz.open(TEMP_OUT))

        os.remove(TEMP_IN)
        os.remove(TEMP_OUT)

    novo_pdf.save(OUTPUT_PDF)
    novo_pdf.close()
    original.close()

    print("✔ PDF final criado com sucesso")

# ===========================================================
# EXECUÇÃO
# ===========================================================

if __name__ == "__main__":
    processar_pdf()
