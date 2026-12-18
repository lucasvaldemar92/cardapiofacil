import base64
import io
import json
import math
import os
import re
from PIL import Image, ImageDraw, ImageFont


def hex_to_rgb(hex_str, default=(6, 13, 24)):
    if not hex_str:
        return default
    h = hex_str.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    try:
        return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
    except Exception:
        return default


def blend(c1, c2, alpha):
    return tuple(int(c1[i] * (1 - alpha) + c2[i] * alpha) for i in range(3))


def load_font(font_name, size_px):
    size_px = max(8, int(round(size_px)))
    paths = {
        "black": ["C:/Windows/Fonts/seguibl.ttf", "C:/Windows/Fonts/arialbd.ttf"],
        "bold": ["C:/Windows/Fonts/segoeuib.ttf", "C:/Windows/Fonts/arialbd.ttf"],
        "semibold": ["C:/Windows/Fonts/seguisb.ttf", "C:/Windows/Fonts/segoeuib.ttf"],
        "regular": ["C:/Windows/Fonts/segoeui.ttf", "C:/Windows/Fonts/arial.ttf"],
    }
    for p in paths.get(font_name, paths["regular"]):
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size_px)
            except Exception:
                pass
    return ImageFont.load_default()


def decode_data_uri(uri, fallback_path=None):
    if uri and uri.startswith("data:image"):
        try:
            raw = base64.b64decode(uri.split(",", 1)[1])
            return Image.open(io.BytesIO(raw)).convert("RGBA")
        except Exception:
            pass
    if fallback_path and os.path.exists(fallback_path):
        return Image.open(fallback_path).convert("RGBA")
    return None


def wrap_text(draw, text, font, max_w):
    if not text:
        return []
    words = text.upper().split()
    lines = []
    cur = ""
    for w in words:
        test = (cur + " " + w).strip()
        bbox = draw.textbbox((0, 0), test, font=font)
        if bbox[2] - bbox[0] <= max_w or not cur:
            cur = test
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_crop_marks(draw, total_w_px, total_h_px, bleed_px):
    if bleed_px <= 4:
        return
    mark_color = (180, 195, 215)
    gap = max(3, int(bleed_px * 0.25))
    line_len = max(4, bleed_px - gap)
    lw = max(1, int(bleed_px * 0.08))

    # Top-Left
    draw.line([(0, bleed_px), (line_len, bleed_px)], fill=mark_color, width=lw)
    draw.line([(bleed_px, 0), (bleed_px, line_len)], fill=mark_color, width=lw)
    # Top-Right
    draw.line([(total_w_px - line_len, bleed_px), (total_w_px, bleed_px)], fill=mark_color, width=lw)
    draw.line([(total_w_px - bleed_px, 0), (total_w_px - bleed_px, line_len)], fill=mark_color, width=lw)
    # Bottom-Left
    draw.line([(0, total_h_px - bleed_px), (line_len, total_h_px - bleed_px)], fill=mark_color, width=lw)
    draw.line([(bleed_px, total_h_px - line_len), (bleed_px, total_h_px)], fill=mark_color, width=lw)
    # Bottom-Right
    draw.line([(total_w_px - line_len, total_h_px - bleed_px), (total_w_px, total_h_px - bleed_px)], fill=mark_color, width=lw)
    draw.line([(total_w_px - bleed_px, total_h_px - line_len), (total_w_px - bleed_px, total_h_px)], fill=mark_color, width=lw)


def draw_section_card_shell(img, draw, x0, y0, x1, y1, bg_card, border_col, accent_col, s):
    # Layout editorial limpo (sem caixas pesadas em volta das colunas;
    # a hierarquia visual vem da barra de título de cada seção).
    return


def draw_dotted_leader(draw, x_start, x_end, y, color, s):
    if x_end - x_start < int(16 * s):
        return
    step = max(4, int(9 * s))
    r = max(1, int(1.4 * s))
    for x in range(int(x_start), int(x_end), step):
        draw.ellipse([x - r, y - r, x + r, y + r], fill=color)


def _split_price_parts(price_str: str) -> tuple[str, str]:
    s_txt = str(price_str or "").strip().upper()
    m_re = re.match(r"^([^0-9\s]+\$?)\s*(.+)$", s_txt)
    if m_re:
        return m_re.group(1), m_re.group(2)
    return "", s_txt


def _measure_price_col_width(draw, items, f_price, s) -> int:
    max_cur_w = 0
    max_val_w = 0
    max_full_w = 0
    for it in items or []:
        cur, val = _split_price_parts(it.get("price", ""))
        if cur:
            cb = draw.textbbox((0, 0), cur, font=f_price)
            vb = draw.textbbox((0, 0), val, font=f_price)
            max_cur_w = max(max_cur_w, cb[2] - cb[0])
            max_val_w = max(max_val_w, vb[2] - vb[0])
        elif val:
            fb = draw.textbbox((0, 0), val, font=f_price)
            max_full_w = max(max_full_w, fb[2] - fb[0])
    if max_cur_w > 0:
        return max(max_full_w, max_cur_w + int(12 * s) + max_val_w)
    return max_full_w


def draw_item_row(draw, x0, x1, y_center, item, fonts, colors, s, has_num=True, price_col_w=None):
    f_num = fonts["item_num"]
    f_name = fonts["item_name"]
    f_price = fonts["item_price"]

    cur_x = x0
    num_str = str(item.get("num", "")).strip()
    if has_num and num_str:
        num_label = f"{num_str} -"
        nb = draw.textbbox((0, 0), num_label, font=f_num)
        nw = nb[2] - nb[0]
        nh = nb[3] - nb[1]
        num_y = int(y_center - nh / 2 - nb[1])
        draw.text((cur_x, num_y), num_label, font=f_num, fill=colors["accent"])
        cur_x += nw + int(12 * s)

    name_str = str(item.get("name", "")).upper()
    price_str = str(item.get("price", "")).upper()
    p_cur, p_val = _split_price_parts(price_str)

    if p_cur:
        cb = draw.textbbox((0, 0), p_cur, font=f_price)
        vb = draw.textbbox((0, 0), p_val, font=f_price)
        cw = cb[2] - cb[0]
        vw = vb[2] - vb[0]
        min_pw = cw + int(12 * s) + vw
        pw = max(int(price_col_w or 0), min_pw)
        ph = max(cb[3] - cb[1], vb[3] - vb[1])
        price_ref_y = min(cb[1], vb[1])
    else:
        pb = draw.textbbox((0, 0), price_str, font=f_price)
        pw = max(int(price_col_w or 0), pb[2] - pb[0])
        ph = pb[3] - pb[1]
        price_ref_y = pb[1]

    max_name_w = (x1 - pw - int(20 * s)) - cur_x
    chosen_font = f_name
    nb = draw.textbbox((0, 0), name_str, font=chosen_font)
    nw = nb[2] - nb[0]
    nh = nb[3] - nb[1]

    if max_name_w > 20 and nw > max_name_w and hasattr(f_name, "path") and hasattr(f_name, "size"):
        # Ajusta o tamanho da fonte proporcionalmente para nunca sobrepor o preço
        base_size = f_name.size
        min_size = max(10, int(base_size * 0.68))
        scaled_size = max(min_size, int(base_size * (max_name_w / max(nw, 1))))
        try:
            chosen_font = ImageFont.truetype(f_name.path, scaled_size)
            nb = draw.textbbox((0, 0), name_str, font=chosen_font)
            nw = nb[2] - nb[0]
            nh = nb[3] - nb[1]
        except Exception:
            pass
        # Se ainda ultrapassar o limite máximo, aplica reticências seguras
        while nw > max_name_w and len(name_str) > 8:
            name_str = name_str[:-2].rstrip() + "…"
            nb = draw.textbbox((0, 0), name_str, font=chosen_font)
            nw = nb[2] - nb[0]
            nh = nb[3] - nb[1]

    name_y = int(y_center - nh / 2 - nb[1])
    price_y = int(y_center - ph / 2 - price_ref_y)

    draw.text((cur_x, name_y), name_str, font=chosen_font, fill=colors["white"])
    price_x0 = x1 - pw
    if p_cur:
        draw.text((price_x0, price_y), p_cur, font=f_price, fill=colors["price"])
        draw.text((x1 - vw, price_y), p_val, font=f_price, fill=colors["price"])
    else:
        draw.text((x1 - (draw.textbbox((0, 0), price_str, font=f_price)[2] - draw.textbbox((0, 0), price_str, font=f_price)[0]), price_y), price_str, font=f_price, fill=colors["price"])

    dots_x0 = cur_x + nw + int(16 * s)
    dots_x1 = price_x0 - int(14 * s)
    dots_y = int(y_center + nh * 0.32)
    draw_dotted_leader(draw, dots_x0, dots_x1, dots_y, colors["dots"], s)


def draw_header(img, draw, trim_x0, trim_y0, trim_w, data, fonts, colors, s, logo_im):
    m = data["meta"]
    st = data["settings"]
    header_h = int(124 * s)
    cur_x = trim_x0

    if st.get("show_logo", True) and logo_im is not None:
        logo_sz = int(102 * s)
        resized = logo_im.resize((logo_sz, logo_sz), Image.Resampling.LANCZOS)
        ly = trim_y0 + (header_h - logo_sz) // 2 - int(6 * s)
        ring_pad = max(2, int(4 * s))
        draw.ellipse(
            [cur_x - ring_pad, ly - ring_pad, cur_x + logo_sz + ring_pad, ly + logo_sz + ring_pad],
            fill=colors["bg_card"],
            outline=colors["accent"],
            width=max(2, int(4 * s)),
        )
        img.paste(resized, (cur_x, ly), resized)
        cur_x += logo_sz + int(24 * s)

    # Brand title: ARENA JUVENAL (stacked editorial com tagline dourada abaixo)
    b_main = m.get("brand_main", "ARENA").upper()
    b_acc = m.get("brand_accent", "JUVENAL").upper()
    f_brand = fonts["brand"]
    full_brand = f"{b_main} {b_acc}".strip()
    bb = draw.textbbox((0, 0), full_brand, font=f_brand)
    bh = bb[3] - bb[1]
    by = trim_y0 + int(10 * s) - bb[1]
    draw.text((cur_x, by), full_brand, font=f_brand, fill=colors["white"])

    # Tagline logo abaixo do título em cor de destaque
    tagline = m.get("tagline", "Gastronomia & Esporte").upper()
    f_tag = fonts["tagline"]
    tb = draw.textbbox((0, 0), tagline, font=f_tag)
    ty = trim_y0 + int(10 * s) + bh + int(12 * s) - tb[1]
    draw.text((cur_x, ty), tagline, font=f_tag, fill=colors["accent"])

    # Contatos empilhados e alinhados à direita (sem caixas pesadas)
    contacts = [
        ("DELIVERY:", m.get("delivery", "(00) 9 0000-0000")),
        ("INSTAGRAM:", m.get("instagram", "@seuinstagram")),
    ]
    right_x = trim_x0 + trim_w
    f_clabel = fonts["contact_label"]
    f_cval = fonts["contact_val"]
    row_gap = int(12 * s)
    lbl_val_gap = int(10 * s)
    row_y = trim_y0 + int(18 * s)

    for lbl, val in contacts:
        lb = draw.textbbox((0, 0), lbl, font=f_clabel)
        vb = draw.textbbox((0, 0), val, font=f_cval)
        lw = lb[2] - lb[0]
        vw = vb[2] - vb[0]
        lh = lb[3] - lb[1]
        vh = vb[3] - vb[1]
        rh = max(lh, vh)
        total_rw = lw + lbl_val_gap + vw
        rx0 = right_x - total_rw
        draw.text((rx0 - lb[0], row_y + (rh - lh) // 2 - lb[1]), lbl, font=f_clabel, fill=colors["accent"])
        draw.text((rx0 + lw + lbl_val_gap - vb[0], row_y + (rh - vh) // 2 - vb[1]), val, font=f_cval, fill=colors["white"])
        row_y += rh + row_gap

    # Linha divisória dourada contínua sob o cabeçalho
    line_y = trim_y0 + header_h - int(4 * s)
    draw.line([(trim_x0, line_y), (trim_x0 + trim_w, line_y)], fill=colors["accent"], width=max(2, int(6 * s)))
    return trim_y0 + header_h + int(20 * s)


def draw_footer(draw, trim_x0, trim_y1, trim_w, right_text, fonts, colors, s):
    footer_h = int(42 * s)
    fy0 = trim_y1 - footer_h
    draw.line([(trim_x0, fy0), (trim_x0 + trim_w, fy0)], fill=colors["border"], width=max(1, int(2 * s)))
    f_foot = fonts["footer"]
    left_str = "Arena Juvenal — Gastronomia & Esporte"
    draw.text((trim_x0, fy0 + int(12 * s)), left_str, font=f_foot, fill=colors["muted"])
    rb = draw.textbbox((0, 0), right_text, font=f_foot)
    rw = rb[2] - rb[0]
    draw.text((trim_x0 + trim_w - rw, fy0 + int(12 * s)), right_text, font=f_foot, fill=colors["accent"])
    return fy0 - int(16 * s)


def _meta_text(meta: dict, key: str, fallback: str) -> str:
    if key in meta and meta[key] is not None:
        return str(meta[key])
    return fallback


def _is_duo_combo(item: dict) -> bool:
    grp = str(item.get("group", "")).strip().lower()
    if grp == "duo":
        return True
    if grp == "indiv":
        return False
    return "duo" in str(item.get("name", "")).lower().split()


def draw_card_title_bar(draw, x0, y0, x1, title, subtitle, fonts, colors, s, is_pill_sub=False, inline_tag=""):
    pad_x = int(20 * s)
    bar_h = int(58 * s)
    draw.rounded_rectangle(
        [x0, y0, x1, y0 + bar_h],
        radius=max(3, int(8 * s)),
        fill=colors["bg_card"],
    )
    marker_w = max(3, int(10 * s))
    marker_h = max(8, int(34 * s))
    ty = y0 + (bar_h - marker_h) // 2
    draw.rounded_rectangle(
        [x0 + pad_x, ty, x0 + pad_x + marker_w, ty + marker_h],
        radius=max(2, int(3 * s)),
        fill=colors["accent"],
    )
    f_title = fonts["card_title"]
    tb = draw.textbbox((0, 0), title.upper(), font=f_title)
    tw_txt = tb[2] - tb[0]
    th = tb[3] - tb[1]
    title_x = x0 + pad_x + marker_w + int(14 * s)
    draw.text(
        (title_x, ty + (marker_h - th) // 2 - tb[1]),
        title.upper(),
        font=f_title,
        fill=colors["white"],
    )

    if inline_tag:
        f_sub = fonts["band_sub"]
        tag_str = f"({inline_tag.upper()})"
        ib = draw.textbbox((0, 0), tag_str, font=f_sub)
        ih = ib[3] - ib[1]
        ix0 = title_x + tw_txt + int(14 * s)
        draw.text((ix0 - ib[0], ty + (marker_h - ih) // 2 - ib[1]), tag_str, font=f_sub, fill=colors["muted"])

    if subtitle:
        f_sub = fonts["band_sub"]
        sub_str = str(subtitle).upper()
        sb = draw.textbbox((0, 0), sub_str, font=f_sub)
        sw, sh = sb[2] - sb[0], sb[3] - sb[1]
        draw.text(
            (x1 - pad_x - sw, ty + (marker_h - sh) // 2 - sb[1]),
            sub_str,
            font=f_sub,
            fill=colors["muted_bright"],
        )

    div_y = y0 + bar_h
    draw.line([(x0, div_y), (x1, div_y)], fill=colors["border"], width=max(1, int(2 * s)))
    return div_y + int(14 * s)


def draw_column_items(draw, x0, y0, x1, y1, items, fonts, colors, s, fs, line_gap_px=7):
    pad_x = int(32 * s)
    ix0 = x0 + pad_x
    ix1 = x1 - pad_x
    col_w = ix1 - ix0
    avail_h = y1 - y0 - int(14 * s)
    n = len(items)
    if n == 0:
        return

    f_name = fonts["item_name"]
    f_desc = fonts["item_desc"]
    sample_b = draw.textbbox((0, 0), "ÁÉÍÓÚÇÃÕR$019", font=f_name)
    row_base_h = int((sample_b[3] - sample_b[1]) * 1.26)
    desc_b = draw.textbbox((0, 0), "ÁÉÍÓÚÇÃÕPÃOSALSICHA", font=f_desc)
    desc_line_h = int((desc_b[3] - desc_b[1]) * 1.22)

    # Pre-calculate wrapped descriptions
    item_heights = []
    wrapped_descs = []

    for it in items:
        desc = str(it.get("desc", "")).strip()
        lines = wrap_text(draw, desc, f_desc, col_w - int(6 * s)) if desc else []
        wrapped_descs.append(lines)
        h = row_base_h + (len(lines) * desc_line_h + int(3 * s) if lines else 0)
        item_heights.append(h)

    total_content_h = sum(item_heights)
    active_fonts = fonts
    # Se o conteúdo ultrapassar a altura disponível, reduz proporcionalmente fontes e alturas para nunca cortar itens
    if total_content_h > avail_h and total_content_h > 0:
        fit_ratio = max(0.65, avail_h / float(total_content_h))
        if fit_ratio < 0.98:
            scaled_fonts = dict(fonts)
            for fk in ("item_num", "item_name", "item_price", "item_desc"):
                f_orig = fonts.get(fk)
                if f_orig is not None and hasattr(f_orig, "path") and hasattr(f_orig, "size"):
                    new_sz = max(10, int(f_orig.size * fit_ratio))
                    try:
                        scaled_fonts[fk] = ImageFont.truetype(f_orig.path, new_sz)
                    except Exception:
                        pass
            active_fonts = scaled_fonts
            f_name = active_fonts["item_name"]
            f_desc = active_fonts["item_desc"]
            sample_b = draw.textbbox((0, 0), "ÁÉÍÓÚÇÃÕR$019", font=f_name)
            row_base_h = int((sample_b[3] - sample_b[1]) * 1.22)
            desc_b = draw.textbbox((0, 0), "ÁÉÍÓÚÇÃÕPÃOSALSICHA", font=f_desc)
            desc_line_h = int((desc_b[3] - desc_b[1]) * 1.18)
            wrapped_descs = []
            item_heights = []
            for it in items:
                desc = str(it.get("desc", "")).strip()
                lines = wrap_text(draw, desc, f_desc, col_w - int(6 * s)) if desc else []
                wrapped_descs.append(lines)
                h = row_base_h + (len(lines) * desc_line_h + int(2 * s) if lines else 0)
                item_heights.append(h)
            total_content_h = sum(item_heights)

        if total_content_h > avail_h and total_content_h > 0:
            rem_ratio = avail_h / float(total_content_h)
            row_base_h = int(row_base_h * rem_ratio)
            desc_line_h = int(desc_line_h * rem_ratio)
            item_heights = [
                row_base_h + (len(wrapped_descs[i]) * desc_line_h + int(2 * s) if wrapped_descs[i] else 0)
                for i in range(n)
            ]
            total_content_h = sum(item_heights)

    max_fit_gap = max(0.0, (avail_h - total_content_h) / max(1, n - 1)) if n > 1 else 0.0
    preferred_gap = float(line_gap_px) * 3.125 * s
    gap = min(preferred_gap, max_fit_gap)

    col_price_w = _measure_price_col_width(draw, items, active_fonts["item_price"], s)
    cur_y = float(y0 + int(4 * s))
    for i, it in enumerate(items):
        row_center_y = cur_y + row_base_h * 0.48
        draw_item_row(draw, ix0, ix1, row_center_y, it, active_fonts, colors, s, has_num=True, price_col_w=col_price_w)
        lines = wrapped_descs[i]
        if lines:
            dy = cur_y + row_base_h - int(1 * s)
            for ln in lines:
                draw.text((ix0 + int(4 * s), int(dy)), ln, font=f_desc, fill=colors["muted"])
                dy += desc_line_h
        cur_y += item_heights[i] + gap
    return int(cur_y - gap) if n > 0 else int(y0)


def generate_pdf(data: dict, output_pdf_path: str) -> str:
    st = data.get("settings", {})
    m = data.get("meta", {})

    w_mm = float(st.get("width_mm", 420))
    h_mm = float(st.get("height_mm", 297))
    bleed_mm = float(st.get("bleed_mm", 3))
    show_crop = bool(st.get("show_crop_marks", True))
    font_scale = float(st.get("font_scale", 1.08))
    line_gap = float(st.get("line_gap", 7))

    total_w_mm = w_mm + bleed_mm * 2
    total_h_mm = h_mm + bleed_mm * 2

    # Choose optimal DPI so A3/A4 renders at 300 DPI and giant 179x110cm banner renders fast at 120 DPI
    max_dim_mm = max(total_w_mm, total_h_mm)
    dpi = 300.0 if max_dim_mm <= 600 else (180.0 if max_dim_mm <= 1000 else 110.0)
    mm_to_px = dpi / 25.4

    total_w_px = int(round(total_w_mm * mm_to_px))
    total_h_px = int(round(total_h_mm * mm_to_px))
    bleed_px = int(round(bleed_mm * mm_to_px))

    # Scale relative to reference A3 (420x297mm @ 300 DPI -> 4960x3508 px)
    ref_w_px = 420.0 * (300.0 / 25.4)
    ref_h_px = 297.0 * (300.0 / 25.4)
    trim_w_px = total_w_px - bleed_px * 2
    trim_h_px = total_h_px - bleed_px * 2
    s = min(trim_w_px / ref_w_px, trim_h_px / ref_h_px)
    fs = s * font_scale

    bg_primary = hex_to_rgb(st.get("bg_primary", "#081526"), (8, 21, 38))
    bg_card = hex_to_rgb(st.get("bg_card", "#0e2038"), (14, 32, 56))
    accent = hex_to_rgb(st.get("accent_color", "#ffffff"), (255, 255, 255))
    price_col = hex_to_rgb(st.get("price_color", "#ffffff"), (255, 255, 255))

    colors = {
        "bg_primary": bg_primary,
        "bg_card": bg_card,
        "accent": accent,
        "price": price_col,
        "white": (255, 255, 255),
        "muted": (203, 213, 225),
        "muted_bright": (255, 255, 255),
        "border": blend(bg_card, (120, 165, 230), 0.30),
        "dots": blend(bg_card, (255, 255, 255), 0.35),
        "badge_bg": blend(bg_card, accent, 0.14),
        "badge_border": blend(bg_card, accent, 0.38),
    }

    fonts = {
        "brand": load_font("black", 84 * s),
        "tagline": load_font("bold", 26 * s),
        "contact_label": load_font("bold", 34 * s),
        "contact_val": load_font("black", 40 * s),
        "card_title": load_font("black", 39 * s),
        "band_sub": load_font("bold", 30 * s),
        "item_num": load_font("black", 38 * fs),
        "item_name": load_font("bold", 39 * fs),
        "item_price": load_font("black", 41 * fs),
        "item_desc": load_font("semibold", 30.5 * fs),
        "polpa_title": load_font("black", 32 * fs),
        "polpa_item": load_font("bold", 34 * fs),
        "footer": load_font("semibold", 28 * s),
    }
    adds_fonts = dict(fonts)
    adds_fonts["item_name"] = load_font("bold", 36.5 * fs)
    adds_fonts["item_price"] = load_font("black", 39 * fs)

    logo_im = decode_data_uri(data.get("assets", {}).get("logo"), "assets/logo_arena_juvenal.png")
    qr_im = decode_data_uri(data.get("assets", {}).get("qr_wifi"), "assets/qrcode_wifi.png")

    pad_x = int(140 * s)
    pad_top = int(95 * s)
    pad_bot = int(72 * s)

    tx0 = bleed_px + pad_x
    ty0 = bleed_px + pad_top
    tw = trim_w_px - pad_x * 2
    ty1 = bleed_px + trim_h_px - pad_bot

    # =========================================================================
    # PÁGINA 1: FRENTE
    # =========================================================================
    page1 = Image.new("RGB", (total_w_px, total_h_px), bg_primary)
    draw1 = ImageDraw.Draw(page1)

    if show_crop and bleed_px > 0:
        draw_crop_marks(draw1, total_w_px, total_h_px, bleed_px)

    cur_y = draw_header(page1, draw1, tx0, ty0, tw, data, fonts, colors, s, logo_im)
    bot_limit_y = draw_footer(draw1, tx0, ty1, tw, m.get("footer_front_right", ""), fonts, colors, s)

    # Dimensões das 3 colunas centrais (compartilhadas por Porções, Miolo e Adicionais)
    col_gap = int(30 * s)
    col_w = (tw - col_gap * 2) / 3.0

    # Top Porções card (full-width, 3 subcolunas alinhadas com o miolo)
    porcoes = data.get("porcoes", [])
    if porcoes:
        porcoes_per_col = max(1, math.ceil(len(porcoes) / 3.0))
        porcoes_cols = [
            porcoes[:porcoes_per_col],
            porcoes[porcoes_per_col : porcoes_per_col * 2],
            porcoes[porcoes_per_col * 2 :],
        ]
        max_col_content_h = max(
            (
                sum((82 * fs if str(it.get("desc", "")).strip() else 52 * fs) for it in c_items)
                + max(0, len(c_items) - 1) * (10 * s)
            )
            for c_items in porcoes_cols
            if c_items
        )
        porcoes_h = int((88 * s) + max_col_content_h)
        porcoes_y0 = cur_y
        porcoes_y1 = porcoes_y0 + porcoes_h
        porcoes_range = f"{porcoes[0].get('num', '01')} — {porcoes[-1].get('num', f'{len(porcoes):02d}')}"
        porcoes_title = _meta_text(m, "porcoes_title", "Porções")
        porcoes_sub = _meta_text(m, "porcoes_subtitle", "").strip() or porcoes_range
        draw_section_card_shell(page1, draw1, tx0, porcoes_y0, tx0 + tw, porcoes_y1, bg_card, colors["border"], accent, s)
        cby_in = draw_card_title_bar(
            draw1,
            tx0,
            porcoes_y0,
            tx0 + tw,
            porcoes_title,
            porcoes_sub,
            fonts,
            colors,
            s,
            is_pill_sub=True,
        )
        for c_i, c_items in enumerate(porcoes_cols):
            cx0 = int(tx0 + c_i * (col_w + col_gap))
            cx1 = int(cx0 + col_w)
            draw_column_items(draw1, cx0, cby_in, cx1, porcoes_y1, c_items, fonts, colors, s, fs, line_gap)
        cols_y0 = porcoes_y1 + int(22 * s)
    else:
        cols_y0 = cur_y

    # Bottom Adicionais card (full-width, 4 subcolunas compactas na base da Frente)
    adds = data.get("adicionais", [])
    if adds:
        adds_n_cols = min(4, max(1, len(adds)))
        adds_base, adds_rem = divmod(len(adds), adds_n_cols)
        adds_cols = []
        adds_off = 0
        for c_i in range(adds_n_cols):
            cnt = adds_base + (1 if c_i < adds_rem else 0)
            adds_cols.append(adds[adds_off : adds_off + cnt])
            adds_off += cnt
        adds_rows = max(1, max(len(c) for c in adds_cols))
        adds_h = int((84 + adds_rows * 48) * s)
        adds_y1 = bot_limit_y
        adds_y0 = adds_y1 - adds_h
        ay_inner = draw_card_title_bar(
            draw1,
            tx0,
            adds_y0,
            tx0 + tw,
            _meta_text(m, "adicionais_title", "Adicionais"),
            _meta_text(m, "adicionais_subtitle", "Turbine seu Lanche ou Porção"),
            fonts,
            colors,
            s,
        )
        adds_gap = int(42 * s)
        adds_col_w = (tw - int(32 * s) - adds_gap * (adds_n_cols - 1)) / float(adds_n_cols)
        row_step = (adds_y1 - int(10 * s) - ay_inner) / max(1, adds_rows)
        adds_price_w = _measure_price_col_width(draw1, adds, adds_fonts["item_price"], s)
        for c_i, c_adds in enumerate(adds_cols):
            cx0 = int(tx0 + int(16 * s) + c_i * (adds_col_w + adds_gap))
            cx1 = int(cx0 + adds_col_w)
            for r_idx, ad in enumerate(c_adds):
                rcy = ay_inner + (r_idx + 0.48) * row_step
                draw_item_row(draw1, cx0, cx1, rcy, ad, adds_fonts, colors, s, has_num=False, price_col_w=adds_price_w)
        cols_y1 = adds_y0 - int(18 * s)
    else:
        cols_y1 = bot_limit_y

    # 3 Central Columns (Frente)
    # Coluna 1: Combos da Arena (Individual + divisor Combo Duo)
    combos = data.get("combos", [])
    combos_indiv = [c for c in combos if not _is_duo_combo(c)]
    combos_duo = [c for c in combos if _is_duo_combo(c)]
    c1_x0 = int(tx0)
    c1_x1 = int(tx0 + col_w)
    draw_section_card_shell(page1, draw1, c1_x0, cols_y0, c1_x1, cols_y1, bg_card, colors["border"], accent, s)
    indiv_range = (
        f"{combos_indiv[0].get('num', '')} — {combos_indiv[-1].get('num', '')}"
        if combos_indiv
        else "Combos"
    )
    c1_in_y = draw_card_title_bar(
        draw1,
        c1_x0,
        cols_y0,
        c1_x1,
        _meta_text(m, "combos_title", "Combos da Arena"),
        indiv_range,
        fonts,
        colors,
        s,
        is_pill_sub=False,
        inline_tag=_meta_text(m, "combos_inline_sub", "Batata + Refrigerante Lata").strip(),
    )
    if combos_duo:
        total_combos_n = max(1, len(combos_indiv) + len(combos_duo))
        sep_space = int(112 * s)
        avail_combos_h = max(int(200 * s), (cols_y1 - c1_in_y) - sep_space)
        indiv_h = int(avail_combos_h * (len(combos_indiv) / float(total_combos_n)))
        indiv_end_y = draw_column_items(
            draw1, c1_x0, c1_in_y, c1_x1, c1_in_y + indiv_h, combos_indiv, fonts, colors, s, fs, line_gap
        )
        duo_sep_y = (indiv_end_y or (c1_in_y + indiv_h)) + int(16 * s)
        duo_range = f"{combos_duo[0].get('num', '')} — {combos_duo[-1].get('num', '')}"
        duo_in_y = draw_card_title_bar(
            draw1,
            c1_x0,
            duo_sep_y,
            c1_x1,
            _meta_text(m, "combos_duo_title", "Combo Duo"),
            duo_range,
            fonts,
            colors,
            s,
            is_pill_sub=False,
            inline_tag=_meta_text(m, "combos_duo_inline_sub", "2 Batatas + 1 Refrigerante 600ml").strip(),
        )
        draw_column_items(draw1, c1_x0, duo_in_y, c1_x1, cols_y1, combos_duo, fonts, colors, s, fs, line_gap)
    else:
        draw_column_items(draw1, c1_x0, c1_in_y, c1_x1, cols_y1, combos_indiv, fonts, colors, s, fs, line_gap)

    # Colunas 2 e 3: Dog Salsicha e X Dog Hambúrguer
    front_cols_rest = [
        (
            1,
            _meta_text(m, "dog_salsicha_title", "Dog Salsicha"),
            _meta_text(m, "dog_salsicha_subtitle", "Duplo Salsicha"),
            data.get("dog_salsicha", []),
        ),
        (
            2,
            _meta_text(m, "xdog_hamburguer_title", "X Dog Hambúrguer"),
            _meta_text(m, "xdog_hamburguer_subtitle", "Burger 160g"),
            data.get("xdog_hamburguer", []),
        ),
    ]
    for c_i, c_title, c_sub, c_items in front_cols_rest:
        cx0 = int(tx0 + c_i * (col_w + col_gap))
        cx1 = int(cx0 + col_w)
        c_range = f"{c_items[0].get('num', '')} — {c_items[-1].get('num', '')}" if c_items else ""
        cy_in = draw_card_title_bar(
            draw1,
            cx0,
            cols_y0,
            cx1,
            c_title,
            c_range,
            fonts,
            colors,
            s,
            is_pill_sub=False,
            inline_tag=c_sub.strip(),
        )
        draw_column_items(draw1, cx0, cy_in, cx1, cols_y1, c_items, fonts, colors, s, fs, line_gap)

    # =========================================================================
    # PÁGINA 2: VERSO
    # =========================================================================
    page2 = Image.new("RGB", (total_w_px, total_h_px), bg_primary)
    draw2 = ImageDraw.Draw(page2)

    if show_crop and bleed_px > 0:
        draw_crop_marks(draw2, total_w_px, total_h_px, bleed_px)

    cur_y2 = draw_header(page2, draw2, tx0, ty0, tw, data, fonts, colors, s, logo_im)
    bot_limit_y2 = draw_footer(draw2, tx0, ty1, tw, m.get("footer_back_right", ""), fonts, colors, s)

    # Bottom Conectividade bar (faixa editorial discreta com fundo bg_card e divisórias sutis)
    conn_h = int(76 * s)
    conn_y0 = bot_limit_y2 - conn_h
    draw2.rectangle([tx0, conn_y0, tx0 + tw, bot_limit_y2], fill=bg_card)
    draw2.line([(tx0, conn_y0), (tx0 + tw, conn_y0)], fill=colors["border"], width=max(1, int(2 * s)))
    draw2.line([(tx0, bot_limit_y2), (tx0 + tw, bot_limit_y2)], fill=colors["border"], width=max(1, int(2 * s)))
    conn_pairs = [
        ("WI-FI:", str(m.get("wifi", "Wi-Fi Clientes")).upper()),
        ("INSTAGRAM:", str(m.get("instagram", "@seuinstagram")).upper()),
        ("DELIVERY:", str(m.get("delivery", "(00) 9 0000-0000")).upper()),
        ("PAGAMENTOS:", str(m.get("payments", "Pix / Cartões")).upper()),
    ]
    f_cl = fonts["band_sub"]
    f_cv = fonts["item_name"]
    ref_cl = draw2.textbbox((0, 0), "H0", font=f_cl)
    ref_cv = draw2.textbbox((0, 0), "H0", font=f_cv)
    cap_cl = ref_cl[3] - ref_cl[1]
    cap_cv = ref_cv[3] - ref_cv[1]
    conn_cy = conn_y0 + conn_h / 2.0
    y_cl = int(round(conn_cy - cap_cl / 2.0 - ref_cl[1]))
    y_cv = int(round(conn_cy - cap_cv / 2.0 - ref_cv[1]))

    pair_gap = int(14 * s)
    conn_pad_x = int(34 * s)
    measured = []
    for lbl, val in conn_pairs:
        lb = draw2.textbbox((0, 0), lbl, font=f_cl)
        vb = draw2.textbbox((0, 0), val, font=f_cv)
        lw = lb[2] - lb[0]
        vw = vb[2] - vb[0]
        measured.append((lbl, val, lb[0], lw, vb[0], vw, lw + pair_gap + vw))

    total_w_pairs = sum(item[6] for item in measured)
    avail_conn_w = tw - conn_pad_x * 2
    between_gap = max(int(24 * s), (avail_conn_w - total_w_pairs) / max(1, len(measured) - 1))
    cur_cx = float(tx0 + conn_pad_x)
    for lbl, val, lb0, lw, vb0, vw, pw in measured:
        draw2.text((int(round(cur_cx - lb0)), y_cl), lbl, font=f_cl, fill=colors["accent"])
        draw2.text((int(round(cur_cx + lw + pair_gap - vb0)), y_cv), val, font=f_cv, fill=colors["white"])
        cur_cx += pw + between_gap

    # Almoço em barra horizontal única com borda dourada no Topo do Verso (estilo editorial)
    almoco_items = data.get("almoco", [])
    if almoco_items:
        lunch_h = int(74 * s)
        lunch_y0 = cur_y2
        lunch_y1 = lunch_y0 + lunch_h
        draw2.rounded_rectangle(
            [tx0, lunch_y0, tx0 + tw, lunch_y1],
            radius=max(4, int(10 * s)),
            fill=bg_card,
            outline=accent,
            width=max(2, int(3.5 * s)),
        )
        l_pad_x = int(26 * s)
        l_cy = lunch_y0 + lunch_h / 2.0
        l_title = _meta_text(m, "lunch_title", "Almoço").upper()
        l_sub = _meta_text(m, "lunch_subtitle", "(Segunda a Sábado das 11:00 às 14:00)").upper()
        f_lt = fonts["card_title"]
        f_ls = fonts["band_sub"]
        f_ln = fonts["item_name"]
        f_lp = fonts["item_price"]

        ltb = draw2.textbbox((0, 0), l_title, font=f_lt)
        lth = ltb[3] - ltb[1]
        ltw = ltb[2] - ltb[0]
        cur_lx = tx0 + l_pad_x
        draw2.text((cur_lx - ltb[0], int(round(l_cy - lth / 2.0 - ltb[1]))), l_title, font=f_lt, fill=colors["accent"])
        cur_lx += ltw + int(14 * s)

        if l_sub:
            lsb = draw2.textbbox((0, 0), l_sub, font=f_ls)
            lsh = lsb[3] - lsb[1]
            lsw = lsb[2] - lsb[0]
            draw2.text((cur_lx - lsb[0], int(round(l_cy - lsh / 2.0 - lsb[1]))), l_sub, font=f_ls, fill=colors["muted"])
            cur_lx += lsw + int(34 * s)

        # Distribui os itens do almoço uniformemente no espaço restante da barra
        measured_lunch = []
        name_price_gap = int(12 * s)
        for al in almoco_items:
            an = str(al.get("name", "")).upper()
            ap = str(al.get("price", ""))
            anb = draw2.textbbox((0, 0), an, font=f_ln)
            apb = draw2.textbbox((0, 0), ap, font=f_lp)
            anw, anh = anb[2] - anb[0], anb[3] - anb[1]
            apw, aph = apb[2] - apb[0], apb[3] - apb[1]
            measured_lunch.append((an, ap, anb, apb, anw, anh, apw, aph, anw + name_price_gap + apw))

        total_lw = sum(x[8] for x in measured_lunch)
        avail_lw = (tx0 + tw - l_pad_x) - cur_lx
        item_gap = max(int(18 * s), (avail_lw - total_lw) / max(1, len(measured_lunch) - 1)) if len(measured_lunch) > 1 else 0
        lx = float(cur_lx)
        for an, ap, anb, apb, anw, anh, apw, aph, iw in measured_lunch:
            draw2.text((int(round(lx - anb[0])), int(round(l_cy - anh / 2.0 - anb[1]))), an, font=f_ln, fill=colors["white"])
            draw2.text((int(round(lx + anw + name_price_gap - apb[0])), int(round(l_cy - aph / 2.0 - apb[1]))), ap, font=f_lp, fill=colors["price"])
            lx += iw + item_gap

        vcols_y0 = lunch_y1 + int(20 * s)
    else:
        vcols_y0 = cur_y2

    # 3 Colunas Verticais Paralelas (Verso) — do card de Almoço até a barra de Conectividade
    vcols_y1 = conn_y0 - int(22 * s)

    # Coluna 1 (Verso): Empilhamento Vertical Único — Crepe Suíço + Sucos Naturais + Polpas
    scx0 = tx0
    scx1 = int(tx0 + col_w)
    draw_section_card_shell(page2, draw2, scx0, vcols_y0, scx1, vcols_y1, bg_card, colors["border"], accent, s)

    # Seção 1 (Topo da Coluna 1): Crepe Suíço (35 a 43)
    crepes = data.get("crepes", [])
    crepe_in_y = draw_card_title_bar(
        draw2,
        scx0,
        vcols_y0,
        scx1,
        m.get("crepe_title", "Crepe Suíço"),
        m.get("crepe_subtitle", "Salgados R$ 12,00  |  Doces R$ 14,00"),
        fonts,
        colors,
        s,
        is_pill_sub=False,
    )
    crepes_max_y = vcols_y0 + int((vcols_y1 - vcols_y0) * 0.56)
    crepes_end_y = draw_column_items(draw2, scx0, crepe_in_y, scx1, crepes_max_y, crepes, fonts, colors, s, fs, line_gap)

    # Seção 2 (Meio da Coluna 1, logo abaixo dos crepes): Sucos Naturais
    sucos_hdr_y0 = crepes_end_y + int(34 * s)
    scy_in = draw_card_title_bar(
        draw2,
        scx0,
        sucos_hdr_y0,
        scx1,
        _meta_text(m, "sucos_title", "Sucos Naturais"),
        _meta_text(m, "sucos_subtitle", "Copo & Jarra"),
        fonts,
        colors,
        s,
        is_pill_sub=False,
    )
    sucos = data.get("sucos", [])
    sucos_max_y = vcols_y1 - int(430 * s)
    sucos_end_y = draw_column_items(draw2, scx0, scy_in, scx1, sucos_max_y, sucos, fonts, colors, s, fs, line_gap)

    # Seção 3 (Base da Coluna 1, logo abaixo do item 47): Sabores Disponíveis (Polpas)
    px0 = scx0 + int(32 * s)
    px1 = scx1 - int(32 * s)
    py0 = sucos_end_y + int(26 * s)
    polpas = data.get("polpas", [])
    p_rows = max(1, math.ceil(len(polpas) / 2.0))
    py1 = min(vcols_y1 - int(28 * s), py0 + int((104 + p_rows * 62) * s))
    draw2.rounded_rectangle(
        [px0, py0, px1, py1],
        radius=max(4, int(14 * s)),
        fill=bg_primary,
        outline=colors["border"],
        width=max(1, int(2 * s)),
    )
    draw2.text(
        (px0 + int(28 * s), py0 + int(20 * s)),
        "SABORES DISPONÍVEIS (POLPAS)",
        font=fonts["polpa_title"],
        fill=colors["accent"],
    )
    p_div_y = py0 + int(68 * s)
    draw2.line([(px0 + int(28 * s), p_div_y), (px1 - int(28 * s), p_div_y)], fill=colors["border"], width=max(1, int(1.8 * s)))

    p_col_w = (px1 - px0 - int(56 * s)) / 2.0
    p_row_step = max(int(46 * s), min(int(60 * s), int((py1 - p_div_y - int(24 * s)) / max(1, p_rows))))
    ref_polpa = draw2.textbbox((0, 0), "ABACAXI", font=fonts["polpa_item"])
    polpa_mid_off = (ref_polpa[1] + ref_polpa[3]) // 2
    for idx, polpa in enumerate(polpas):
        pr, pc = divmod(idx, 2)
        ptx = px0 + int(28 * s) + int(pc * p_col_w)
        pty = p_div_y + int(18 * s) + int(pr * p_row_step)
        # Draw crisp circle bullet centered with text cap-height
        br = max(2, int(6 * s))
        bcy = pty + polpa_mid_off
        draw2.ellipse([ptx, bcy - br, ptx + br * 2, bcy + br], fill=colors["accent"])
        draw2.text((ptx + int(26 * s), pty), str(polpa).upper(), font=fonts["polpa_item"], fill=colors["white"])

    # Wi-Fi QR Code Box inside Column 1 if enabled
    if st.get("show_qr_wifi", True) and qr_im is not None and (vcols_y1 - py1) > int(190 * s):
        qy0 = py1 + int(24 * s)
        qy1 = min(vcols_y1 - int(28 * s), qy0 + int(265 * s))
        draw2.rounded_rectangle(
            [px0, qy0, px1, qy1],
            radius=max(4, int(14 * s)),
            fill=bg_primary,
            outline=colors["badge_border"],
            width=max(1, int(2 * s)),
        )
        avail_qh = qy1 - qy0 - int(28 * s)
        qr_sz = min(int(205 * s), avail_qh)
        if qr_sz > 30:
            qr_bg = Image.new("RGBA", (qr_sz, qr_sz), (255, 255, 255, 255))
            qr_resized = qr_im.resize((int(qr_sz * 0.88), int(qr_sz * 0.88)), Image.Resampling.LANCZOS)
            off = (qr_sz - qr_resized.width) // 2
            qr_bg.paste(qr_resized, (off, off), qr_resized)
            qx = px0 + int(26 * s)
            qy = qy0 + (qy1 - qy0 - qr_sz) // 2
            page2.paste(qr_bg.convert("RGB"), (qx, qy))

            tx_qr = qx + qr_sz + int(28 * s)
            ty_qr = qy0 + (qy1 - qy0 - int(115 * s)) // 2
            draw2.text((tx_qr, ty_qr), "WI-FI GRÁTIS P/ CLIENTES", font=fonts["polpa_title"], fill=colors["white"])
            draw2.text(
                (tx_qr, ty_qr + int(42 * s)),
                f"REDE: {m.get('wifi', 'Wi-Fi Clientes').upper()}",
                font=fonts["polpa_item"],
                fill=colors["price"],
            )
            draw2.text(
                (tx_qr, ty_qr + int(84 * s)),
                "APONTE A CÂMERA DO CELULAR PARA CONECTAR",
                font=fonts["item_desc"],
                fill=colors["muted"],
            )

    # Coluna 2 (Verso): Cervejas & Drinks (48 a 67)
    ccx0 = int(tx0 + (col_w + col_gap))
    ccx1 = int(ccx0 + col_w)
    draw_section_card_shell(page2, draw2, ccx0, vcols_y0, ccx1, vcols_y1, bg_card, colors["border"], accent, s)
    ccy_in = draw_card_title_bar(
        draw2,
        ccx0,
        vcols_y0,
        ccx1,
        _meta_text(m, "cervejas_drinks_title", "Cervejas & Drinks"),
        _meta_text(m, "cervejas_drinks_subtitle", "Geladas & Doses"),
        fonts,
        colors,
        s,
        is_pill_sub=False,
    )
    draw_column_items(draw2, ccx0, ccy_in, ccx1, vcols_y1, data.get("cervejas_drinks", []), fonts, colors, s, fs, line_gap)

    # Coluna 3 (Verso): Bebidas Sem Álcool (68 a 92 — agora com altura total da página!)
    bcx0 = int(tx0 + 2 * (col_w + col_gap))
    bcx1 = int(bcx0 + col_w)
    draw_section_card_shell(page2, draw2, bcx0, vcols_y0, bcx1, vcols_y1, bg_card, colors["border"], accent, s)
    bcy_in = draw_card_title_bar(
        draw2,
        bcx0,
        vcols_y0,
        bcx1,
        _meta_text(m, "bebidas_sem_alcool_title", "Bebidas Sem Álcool"),
        _meta_text(m, "bebidas_sem_alcool_subtitle", "Lata, 600ml & 2L"),
        fonts,
        colors,
        s,
        is_pill_sub=False,
    )
    bebidas = data.get("bebidas_sem_alcool", [])
    draw_column_items(draw2, bcx0, bcy_in, bcx1, vcols_y1, bebidas, fonts, colors, s, fs, line_gap)

    # Salva PDF multipágina na resolução exata (medida física exata em mm na gráfica!)
    page1.save(
        output_pdf_path,
        "PDF",
        resolution=dpi,
        save_all=True,
        append_images=[page2],
    )
    return output_pdf_path


if __name__ == "__main__":
    with open("cardapio_data.json", "r", encoding="utf-8") as f:
        d = json.load(f)
    out = generate_pdf(d, "Cardapio_Arena_Juvenal_A3_420x297mm_Grafica.pdf")
    print("Generated:", out)
