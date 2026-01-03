import fitz  # PyMuPDF
from PIL import Image, ImageDraw
import io
import re
from datetime import datetime

# Configurações Constantes
MM_TO_PT = 2.83465
A4_WIDTH, A4_HEIGHT = fitz.paper_size("a4")
LINK_ANCHOR = "https://www.correios.com.br/enviar/proibicoes-erestricoes/proibicoes-e-restricoes."
ASSINATURA_ANCHOR = "Assinatura do Declarante/Remetent"

# ===========================================================
# FUNÇÕES DE APOIO (SCRIPT 1 - LIMPEZA)
# ===========================================================

def extract_spans(page):
    spans = []
    data = page.get_text("dict")
    for block in data.get("blocks", []):
        if "lines" not in block: continue
        for line in block["lines"]:
            for span in line["spans"]:
                spans.append({
                    "text": span["text"],
                    "x": span["bbox"][0],
                    "y": span["bbox"][1],
                    "size": span["size"],
                    "bbox": span["bbox"]
                })
    return spans

def clean_image_logic(page, page_w, page_h, correios_y, assinatura_y):
    # Renderiza a página para imagem em memória
    mat = fitz.Matrix(150/72, 150/72)
    pix = page.get_pixmap(matrix=mat, alpha=False)
    img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
    draw = ImageDraw.Draw(img)

    px_mm_y = img.height / (page_h / 72 * 25.4)
    px_mm_x = img.width / (page_w / 72 * 25.4)

    # Limpeza de Cabeçalho, Meio e Rodapé
    draw.rectangle([int(img.width*0.02), int((page_h*0.02)*img.height/page_h - 2*px_mm_y), 
                    int(img.width*0.98), int((page_h*0.12)*img.height/page_h - 1*px_mm_y)], fill=(255, 255, 255))
    
    y_start = int((correios_y*img.height/page_h) + 4*px_mm_y) if correios_y else int(img.height*0.70)
    draw.rectangle([int(img.width*0.25 - 43*px_mm_x), y_start, 
                    int(img.width*0.25 - 43*px_mm_x + img.width*0.5 + 32*px_mm_x), y_start + int(8*px_mm_y)], fill=(255, 255, 255))

    y_top = int((assinatura_y*img.height/page_h) + 7.3*px_mm_y) if assinatura_y else int(img.height*0.85)
    draw.rectangle([int(img.width*0.02), y_top, int(img.width*0.98), img.height], fill=(255, 255, 255))

    img_byte_arr = io.BytesIO()
    img.save(img_byte_arr, format='JPEG')
    return img_byte_arr.getvalue()

def processar_uma_declaracao(page_bytes):
    doc_in = fitz.open("pdf", page_bytes)
    page = doc_in[0]
    page_w, page_h = page.rect.width, page.rect.height
    spans = extract_spans(page)
    
    # Busca âncoras
    correios_y = next((s["y"] for s in spans if LINK_ANCHOR.lower() in s["text"].lower()), None)
    assinatura_y = next((s["y"] for s in spans if ASSINATURA_ANCHOR.lower() in s["text"].lower()), None)
    
    # Filtra spans e reconstrói
    clean_img = clean_image_logic(page, page_w, page_h, correios_y, assinatura_y)
    
    new_doc = fitz.open()
    new_page = new_doc.new_page(width=page_w, height=page_h)
    
    image_offset_pt = (25 / 25.4 * 72)
    new_page.insert_image(fitz.Rect(0, -image_offset_pt, page_w, page_h - image_offset_pt), stream=clean_img)
    
    # Insere textos com deslocamento
    text_offset_pt = (22 / 25.4 * 72)
    for s in spans:
        if "amevest" in s["text"].lower() or "shopname" in s["text"].lower(): continue
        y_pos = s["y"] if "declaração" in s["text"].lower() else s["y"] - text_offset_pt
        new_page.insert_text((s["x"], y_pos), s["text"], fontsize=s["size"], fontname="helv")

    # Data Atual
    data_atual = datetime.now().strftime("%d/%m/%Y")
    y_date = (correios_y - image_offset_pt + (11 / 25.4 * 72)) if correios_y else page_h/2
    new_page.insert_text(((page_w - 100)/2, y_date), data_atual, fontsize=15, fontname="helv")
    
    res = new_doc.tobytes()
    new_doc.close()
    return res

# ===========================================================
# FUNÇÕES DE MONTAGEM (SCRIPT 2 - 4 POR FOLHA)
# ===========================================================

def get_labels_and_decls(doc):
    labels = []
    decls = []
    is_decl_phase = False
    
    for i in range(doc.page_count):
        page = doc[i]
        text = page.get_text().lower()
        if "declaração" in text or "assinatura do declarante" in text:
            is_decl_phase = True
        
        if is_decl_phase:
            # É uma declaração (já limpa)
            d = fitz.open()
            d.new_page(width=page.rect.width, height=page.rect.height).show_pdf_page(page.rect, doc, i)
            decls.append(d)
        else:
            # Extrai etiquetas por quadrantes
            w2, h2 = page.rect.width / 2, page.rect.height / 2
            for qrect in [fitz.Rect(0,0,w2,h2), fitz.Rect(0,h2,w2,page.rect.height), 
                          fitz.Rect(w2,0,page.rect.width,h2), fitz.Rect(w2,h2,page.rect.width,page.rect.height)]:
                if len(page.get_text("blocks", clip=qrect)) > 1:
                    d = fitz.open()
                    d.new_page(width=qrect.width, height=qrect.height).show_pdf_page(fitz.Rect(0,0,qrect.width,qrect.height), doc, i, clip=qrect)
                    labels.append(d)
    return labels, decls

def gerar_pdf_final(file_bytes):
    # 1. Limpeza Inicial (Equivalente ao primeiro script)
    doc_orig = fitz.open("pdf", file_bytes)
    doc_limpo = fitz.open()
    
    for i in range(doc_orig.page_count):
        page = doc_orig[i]
        if "declaração" in page.get_text().lower():
            # FORMA CORRIGIDA: Criamos um doc temporário com a página atual
            temp_decl_doc = fitz.open()
            temp_decl_doc.insert_pdf(doc_orig, from_page=i, to_page=i)
            
            # Passamos os bytes desse doc temporário para processar
            clean_decl_bytes = processar_uma_declaracao(temp_decl_doc.tobytes())
            
            # Inserimos no documento limpo
            doc_limpo.insert_pdf(fitz.open("pdf", clean_decl_bytes))
            temp_decl_doc.close()
        else:
            doc_limpo.insert_pdf(doc_orig, from_page=i, to_page=i)
    
    # 2. Montagem 4 por folha (Equivalente ao segundo script)
    labels, decls = get_labels_and_decls(doc_limpo)
    final_doc = fitz.open()
    
    positions = [
        ((7.62, 8.64, 96.01, 64.69), (7.62, 79.25, 95.84, 64.69)),
        ((106.51, 8.64, 96.01, 65.53), (106.68, 79.25, 95.67, 64.52)),
        ((7.62, 149.35, 96.18, 65.53), (7.79, 220.13, 96.01, 64.18)),
        ((106.51, 149.52, 96.18, 65.36), (106.34, 220.3, 96.18, 64.52)),
    ]

    for i in range(0, min(len(labels), len(decls)), 4):
        page = final_doc.new_page(width=A4_WIDTH, height=A4_HEIGHT)
        for j in range(4):
            idx = i + j
            if idx < min(len(labels), len(decls)):
                pos_label, pos_decl = positions[j]
                # Label
                l_rect = fitz.Rect([v * MM_TO_PT for v in pos_label][:2], [v * MM_TO_PT for v in pos_label][0]+pos_label[2]*MM_TO_PT, [v * MM_TO_PT for v in pos_label][1]+pos_label[3]*MM_TO_PT)
                page.show_pdf_page(l_rect, labels[idx], 0, rotate=90)
                # Decl (Aumentada e Movida)
                d_rect = fitz.Rect((pos_decl[0]-50)*MM_TO_PT, (pos_decl[1]-5)*MM_TO_PT, (pos_decl[0]-50+pos_decl[2]*2)*MM_TO_PT, (pos_decl[1]-5+pos_decl[3]*2)*MM_TO_PT)
                page.show_pdf_page(d_rect, decls[idx], 0)

    output = final_doc.tobytes()
    final_doc.close()
    return output