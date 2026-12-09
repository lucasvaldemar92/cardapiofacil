import base64
import io
import json
import math
import os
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
    r = max(4, int(22 * s))
    top_bar_h = max(3, int(9 * s))
    draw.rounded_rectangle([x0, y0, x1, y1], radius=r, fill=bg_card, outline=border_col, width=max(1, int(2.5 * s)))
    # Top accent highlight
    draw.rounded_rectangle([x0, y0, x1, y0 + r * 2], radius=r, fill=accent_col)
    draw.rectangle([x0, y0 + top_bar_h, x1, y0 + r * 2 + 2], fill=bg_card)
    # Re-stroke outline smoothly
    draw.rounded_rectangle([x0, y0, x1, y1], radius=r, fill=None, outline=border_col, width=max(1, int(2.5 * s)))
    draw.line([(x0 + r // 2, y0 + top_bar_h // 2), (x1 - r // 2, y0 + top_bar_h // 2)], fill=accent_col, width=top_bar_h)


def draw_dotted_leader(draw, x_start, x_end, y, color, s):
    if x_end - x_start < int(16 * s):
        return
    step = max(4, int(9 * s))
    r = max(1, int(1.4 * s))
    for x in range(int(x_start), int(x_end), step):
        draw.ellipse([x - r, y - r, x + r, y + r], fill=color)


def draw_item_row(draw, x0, x1, y_center, item, fonts, colors, s, has_num=True):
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

    pb = draw.textbbox((0, 0), price_str, font=f_price)
    pw = pb[2] - pb[0]
    ph = pb[3] - pb[1]

    nb = draw.textbbox((0, 0), name_str, font=f_name)
    nw = nb[2] - nb[0]
    nh = nb[3] - nb[1]

    name_y = int(y_center - nh / 2 - nb[1])
    price_y = int(y_center - ph / 2 - pb[1])

    draw.text((cur_x, name_y), name_str, font=f_name, fill=colors["white"])
    draw.text((x1 - pw, price_y), price_str, font=f_price, fill=colors["price"])

    dots_x0 = cur_x + nw + int(16 * s)
    dots_x1 = x1 - pw - int(16 * s)
    dots_y = int(y_center + nh * 0.32)
    draw_dotted_leader(draw, dots_x0, dots_x1, dots_y, colors["dots"], s)


def draw_header(img, draw, trim_x0, trim_y0, trim_w, data, fonts, colors, s, logo_im):
    m = data["meta"]
    st = data["settings"]
    header_h = int(132 * s)
    cur_x = trim_x0

    if st.get("show_logo", True) and logo_im is not None:
        logo_sz = int(112 * s)
        resized = logo_im.resize((logo_sz, logo_sz), Image.Resampling.LANCZOS)
        ly = trim_y0 + (header_h - logo_sz) // 2 - int(6 * s)
        # Outer neon ring
        ring_pad = max(2, int(4 * s))
        draw.ellipse(
            [cur_x - ring_pad, ly - ring_pad, cur_x + logo_sz + ring_pad, ly + logo_sz + ring_pad],
            fill=colors["bg_card"],
            outline=colors["accent"],
            width=max(2, int(4 * s)),
        )
        img.paste(resized, (cur_x, ly), resized)
        cur_x += logo_sz + int(26 * s)

    # Brand title: ARENA JUVENAL
    b_main = m.get("brand_main", "ARENA").upper()
    b_acc = m.get("brand_accent", "JUVENAL").upper()
    f_brand = fonts["brand"]
    bb1 = draw.textbbox((0, 0), b_main + " ", font=f_brand)
    w1 = bb1[2] - bb1[0]
    h1 = bb1[3] - bb1[1]
    by = trim_y0 + int((header_h - h1) * 0.42 - bb1[1])
    draw.text((cur_x, by), b_main, font=f_brand, fill=colors["white"])
    draw.text((cur_x + w1, by), b_acc, font=f_brand, fill=colors["accent"])

    bb2 = draw.textbbox((0, 0), b_acc, font=f_brand)
    w2 = bb2[2] - bb2[0]

    # Tagline pill
    tagline = m.get("tagline", "Gastronomia & Esporte").upper()
    f_tag = fonts["tagline"]
    tb = draw.textbbox((0, 0), tagline, font=f_tag)
    tw, th = tb[2] - tb[0], tb[3] - tb[1]
    tx = cur_x + w1 + w2 + int(24 * s)
    ty = trim_y0 + int((header_h - th) * 0.48)
    pad_x, pad_y = int(18 * s), int(8 * s)
    draw.rounded_rectangle(
        [tx, ty - pad_y, tx + tw + pad_x * 2, ty + th + pad_y],
        radius=max(4, int(10 * s)),
        fill=colors["badge_bg"],
        outline=colors["badge_border"],
        width=max(1, int(2 * s)),
    )
    draw.text((tx + pad_x, ty - tb[1]), tagline, font=f_tag, fill=colors["muted_bright"])

    # Contact pills on the right (altura e alinhamento vertical uniformes)
    pills = [
        ("DELIVERY:", m.get("delivery", "(00) 9 0000-0000")),
        ("INSTAGRAM:", m.get("instagram", "@seuinstagram")),
    ]
    right_x = trim_x0 + trim_w
    f_clabel = fonts["contact_label"]
    f_cval = fonts["contact_val"]

    ref_lbl = draw.textbbox((0, 0), "H0", font=f_clabel)
    ref_val = draw.textbbox((0, 0), "H0", font=f_cval)
    cap_h_lbl = ref_lbl[3] - ref_lbl[1]
    cap_h_val = ref_val[3] - ref_val[1]

    p_pad_x = int(24 * s)
    p_pad_y = int(18 * s)
    pill_gap_x = int(12 * s)
    ph = max(cap_h_lbl, cap_h_val) + p_pad_y * 2
    py0 = trim_y0 + (header_h - ph) // 2 - int(6 * s)
    pill_cy = py0 + ph / 2.0
    ty_lbl = int(round(pill_cy - cap_h_lbl / 2.0 - ref_lbl[1]))
    ty_val = int(round(pill_cy - cap_h_val / 2.0 - ref_val[1]))

    for lbl, val in reversed(pills):
        lb = draw.textbbox((0, 0), lbl, font=f_clabel)
        vb = draw.textbbox((0, 0), val, font=f_cval)
        lw = lb[2] - lb[0]
        vw = vb[2] - vb[0]
        pw = lw + pill_gap_x + vw + p_pad_x * 2
        px0 = right_x - pw
        draw.rounded_rectangle(
            [px0, py0, right_x, py0 + ph],
            radius=max(4, int(12 * s)),
            fill=colors["bg_card"],
            outline=colors["border"],
            width=max(1, int(2.5 * s)),
        )
        # Left accent bar on pill
        draw.rounded_rectangle(
            [px0, py0, px0 + max(3, int(8 * s)), py0 + ph],
            radius=max(2, int(4 * s)),
            fill=colors["accent"],
        )
        draw.text((px0 + p_pad_x - lb[0], ty_lbl), lbl, font=f_clabel, fill=colors["muted"])
        draw.text((px0 + p_pad_x + lw + pill_gap_x - vb[0], ty_val), val, font=f_cval, fill=colors["white"])
        right_x = px0 - int(24 * s)

    # Bottom header divider line
    line_y = trim_y0 + header_h - int(4 * s)
    draw.line([(trim_x0, line_y), (trim_x0 + trim_w, line_y)], fill=colors["accent"], width=max(2, int(6 * s)))
    draw.line(
        [(trim_x0 + int(trim_w * 0.65), line_y), (trim_x0 + trim_w, line_y)],
        fill=colors["white"],
        width=max(2, int(6 * s)),
    )
    return trim_y0 + header_h + int(22 * s)


def draw_footer(draw, trim_x0, trim_y1, trim_w, right_text, fonts, colors, s):
    footer_h = int(42 * s)
    fy0 = trim_y1 - footer_h
    draw.line([(trim_x0, fy0), (trim_x0 + trim_w, fy0)], fill=colors["border"], width=max(1, int(2 * s)))
    f_foot = fonts["footer"]
    left_str = "Arena Juvenal • Gastronomia e Esporte"
    draw.text((trim_x0, fy0 + int(12 * s)), left_str, font=f_foot, fill=colors["muted"])
    rb = draw.textbbox((0, 0), right_text, font=f_foot)
    rw = rb[2] - rb[0]
    draw.text((trim_x0 + trim_w - rw, fy0 + int(12 * s)), right_text, font=f_foot, fill=colors["muted"])
    return fy0 - int(16 * s)


def draw_card_title_bar(draw, x0, y0, x1, title, subtitle, fonts, colors, s, is_pill_sub=True):
    pad_x = int(32 * s)
    ty = y0 + int(22 * s)
    marker_w = max(3, int(12 * s))
    marker_h = max(8, int(34 * s))
    draw.rounded_rectangle(
        [x0 + pad_x, ty, x0 + pad_x + marker_w, ty + marker_h],
        radius=max(2, int(4 * s)),
        fill=colors["accent"],
    )
    f_title = fonts["card_title"]
    tb = draw.textbbox((0, 0), title.upper(), font=f_title)
    th = tb[3] - tb[1]
    draw.text(
        (x0 + pad_x + marker_w + int(14 * s), ty + (marker_h - th) // 2 - tb[1]),
        title.upper(),
        font=f_title,
        fill=colors["white"],
    )

    if subtitle:
        f_sub = fonts["band_sub"]
        sb = draw.textbbox((0, 0), subtitle, font=f_sub)
        sw, sh = sb[2] - sb[0], sb[3] - sb[1]
        if is_pill_sub:
            spad_x, spad_y = int(18 * s), int(6 * s)
            bx0 = x1 - pad_x - sw - spad_x * 2
            by0 = ty + (marker_h - sh) // 2 - spad_y
            draw.rounded_rectangle(
                [bx0, by0, x1 - pad_x, by0 + sh + spad_y * 2],
                radius=max(3, int(8 * s)),
                fill=colors["badge_bg"],
                outline=colors["badge_border"],
                width=max(1, int(1.8 * s)),
            )
            draw.text((bx0 + spad_x, by0 + spad_y - sb[1]), subtitle, font=f_sub, fill=colors["price"])
        else:
            draw.text(
                (x1 - pad_x - sw, ty + (marker_h - sh) // 2 - sb[1]),
                subtitle,
                font=f_sub,
                fill=colors["muted"],
            )

    div_y = ty + marker_h + int(14 * s)
    draw.line([(x0 + pad_x, div_y), (x1 - pad_x, div_y)], fill=colors["border"], width=max(1, int(2 * s)))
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
    # If total_content_h exceeds avail_h slightly, scale down row_base_h and desc_line_h proportionally
    if total_content_h > avail_h and total_content_h > 0:
        fit_ratio = avail_h / float(total_content_h)
        row_base_h = int(row_base_h * fit_ratio)
        desc_line_h = int(desc_line_h * fit_ratio)
        item_heights = [
            row_base_h + (len(wrapped_descs[i]) * desc_line_h + int(2 * s) if wrapped_descs[i] else 0)
            for i in range(n)
        ]
        total_content_h = sum(item_heights)

    max_fit_gap = max(0.0, (avail_h - total_content_h) / max(1, n - 1)) if n > 1 else 0.0
    preferred_gap = float(line_gap_px) * 3.125 * s
    gap = min(preferred_gap, max_fit_gap)

    cur_y = float(y0 + int(4 * s))
    for i, it in enumerate(items):
        row_center_y = cur_y + row_base_h * 0.48
        draw_item_row(draw, ix0, ix1, row_center_y, it, fonts, colors, s, has_num=True)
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
        "brand": load_font("black", 96 * s),
        "tagline": load_font("bold", 28 * s),
        "contact_label": load_font("bold", 36 * s),
        "contact_val": load_font("black", 42 * s),
        "card_title": load_font("black", 44 * s),
        "band_sub": load_font("bold", 34 * s),
        "item_num": load_font("black", 36 * fs),
        "item_name": load_font("bold", 36.5 * fs),
        "item_price": load_font("black", 39 * fs),
        "item_desc": load_font("semibold", 28.5 * fs),
        "polpa_title": load_font("black", 32 * fs),
        "polpa_item": load_font("bold", 34 * fs),
        "footer": load_font("semibold", 28 * s),
    }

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

    # Bottom Almoço card
    lunch_h = int(172 * s)
    lunch_y0 = bot_limit_y - lunch_h
    draw_section_card_shell(page1, draw1, tx0, lunch_y0, tx0 + tw, bot_limit_y, bg_card, colors["border"], accent, s)
    ly_inner = draw_card_title_bar(
        draw1,
        tx0,
        lunch_y0,
        tx0 + tw,
        m.get("lunch_title", "Almoço"),
        m.get("lunch_subtitle", "(Segunda a Sábado das 11:20 às 14:00)"),
        fonts,
        colors,
        s,
    )
    almoco_items = data.get("almoco", [])
    if almoco_items:
        cols4_w = (tw - int(64 * s) - int(72 * s) * 3) / 4.0
        row_cy = ly_inner + int((bot_limit_y - ly_inner) * 0.42)
        for i, al in enumerate(almoco_items[:4]):
            cx0 = tx0 + int(32 * s) + int(i * (cols4_w + int(72 * s)))
            draw_item_row(draw1, cx0, int(cx0 + cols4_w), row_cy, al, fonts, colors, s, has_num=False)

    # Dimensões das 3 colunas centrais (compartilhadas por Combos, Miolo e Adicionais)
    col_gap = int(30 * s)
    col_w = (tw - col_gap * 2) / 3.0

    # Top Combos da Arena card (full-width, 3 subcolunas alinhadas com o miolo)
    combos = data.get("combos", [])
    if combos:
        combos_per_col = max(1, math.ceil(len(combos) / 3.0))
        combos_h = int((88 * s) + combos_per_col * (82 * fs) + max(0, combos_per_col - 1) * (10 * s))
        combos_y0 = cur_y
        combos_y1 = combos_y0 + combos_h
        combos_range = f"{combos[0].get('num', '')} - {combos[-1].get('num', '')}"
        combos_sub_base = m.get("combos_subtitle", "Lanche + Batata 150g + Bebida / Porções")
        combos_sub = f"{combos_sub_base}  |  {combos_range}" if combos_range.strip(" -") else combos_sub_base
        draw_section_card_shell(page1, draw1, tx0, combos_y0, tx0 + tw, combos_y1, bg_card, colors["border"], accent, s)
        cby_in = draw_card_title_bar(
            draw1,
            tx0,
            combos_y0,
            tx0 + tw,
            m.get("combos_title", "Combos da Arena"),
            combos_sub,
            fonts,
            colors,
            s,
            is_pill_sub=True,
        )
        combos_cols = [
            combos[:combos_per_col],
            combos[combos_per_col : combos_per_col * 2],
            combos[combos_per_col * 2 :],
        ]
        for c_i, c_items in enumerate(combos_cols):
            cx0 = int(tx0 + c_i * (col_w + col_gap))
            cx1 = int(cx0 + col_w)
            draw_column_items(draw1, cx0, cby_in, cx1, combos_y1, c_items, fonts, colors, s, fs, line_gap)
        cols_y0 = combos_y1 + int(22 * s)
    else:
        cols_y0 = cur_y

    # Bottom Adicionais card (full-width, 3 subcolunas alinhadas com o miolo, acima de Almoço)
    adds = data.get("adicionais", [])
    if adds:
        adds_base, adds_rem = divmod(len(adds), 3)
        adds_cols = []
        adds_off = 0
        for c_i in range(3):
            cnt = adds_base + (1 if c_i < adds_rem else 0)
            adds_cols.append(adds[adds_off : adds_off + cnt])
            adds_off += cnt
        adds_rows = max(1, max(len(c) for c in adds_cols))
        adds_h = int((86 + adds_rows * 50) * s)
        adds_y1 = lunch_y0 - int(22 * s)
        adds_y0 = adds_y1 - adds_h
        draw_section_card_shell(page1, draw1, tx0, adds_y0, tx0 + tw, adds_y1, bg_card, colors["border"], accent, s)
        ay_inner = draw_card_title_bar(
            draw1,
            tx0,
            adds_y0,
            tx0 + tw,
            "Adicionais",
            "Turbine seu Lanche ou Porção",
            fonts,
            colors,
            s,
        )
        row_step = (adds_y1 - int(14 * s) - ay_inner) / max(1, adds_rows)
        for c_i, c_adds in enumerate(adds_cols):
            cx0 = int(tx0 + c_i * (col_w + col_gap)) + int(32 * s)
            cx1 = int(tx0 + c_i * (col_w + col_gap) + col_w) - int(32 * s)
            for r_idx, ad in enumerate(c_adds):
                rcy = ay_inner + (r_idx + 0.48) * row_step
                draw_item_row(draw1, cx0, cx1, rcy, ad, fonts, colors, s, has_num=False)
        cols_y1 = adds_y0 - int(22 * s)
    else:
        cols_y1 = lunch_y0 - int(22 * s)

    # 3 Central Columns (Frente)
    front_cols = [
        ("Porções", f"01 — {len(data.get('porcoes', [])):02d}", data.get("porcoes", [])),
        ("Dog Salsicha", "Duplo Salsicha", data.get("dog_salsicha", [])),
        ("X Dog Hambúrguer", "Hambúrguer Artesanal 160g", data.get("xdog_hamburguer", [])),
    ]
    for c_i, (c_title, c_sub, c_items) in enumerate(front_cols):
        cx0 = int(tx0 + c_i * (col_w + col_gap))
        cx1 = int(cx0 + col_w)
        draw_section_card_shell(page1, draw1, cx0, cols_y0, cx1, cols_y1, bg_card, colors["border"], accent, s)
        cy_in = draw_card_title_bar(draw1, cx0, cols_y0, cx1, c_title, c_sub, fonts, colors, s, is_pill_sub=False)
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

    # Bottom Conectividade bar (faixa única unificada, sem cabeçalho)
    conn_h = int(96 * s)
    conn_y0 = bot_limit_y2 - conn_h
    draw_section_card_shell(page2, draw2, tx0, conn_y0, tx0 + tw, bot_limit_y2, bg_card, colors["border"], accent, s)
    conn_pairs = [
        ("WI-FI:", str(m.get("wifi", "Wi-Fi Clientes")).upper()),
        ("INSTAGRAM:", str(m.get("instagram", "@seuinstagram")).upper()),
        ("DELIVERY:", str(m.get("delivery", "(00) 9 0000-0000")).upper()),
        ("PAGAMENTOS:", str(m.get("payments", "Pix / Cartões")).upper()),
    ]
    f_cl = fonts["item_name"]
    f_cv = fonts["item_price"]
    ref_cl = draw2.textbbox((0, 0), "H0", font=f_cl)
    ref_cv = draw2.textbbox((0, 0), "H0", font=f_cv)
    cap_cl = ref_cl[3] - ref_cl[1]
    cap_cv = ref_cv[3] - ref_cv[1]
    conn_top_bar = max(3, int(9 * s))
    conn_cy = conn_y0 + conn_top_bar + (conn_h - conn_top_bar) / 2.0
    y_cl = int(round(conn_cy - cap_cl / 2.0 - ref_cl[1]))
    y_cv = int(round(conn_cy - cap_cv / 2.0 - ref_cv[1]))

    pair_gap = int(14 * s)
    conn_pad_x = int(42 * s)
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
        draw2.text((int(round(cur_cx - lb0)), y_cl), lbl, font=f_cl, fill=colors["muted"])
        draw2.text((int(round(cur_cx + lw + pair_gap - vb0)), y_cv), val, font=f_cv, fill=colors["price"])
        cur_cx += pw + between_gap

    # 3 Colunas Verticais Paralelas (Verso) — do cabeçalho até a barra de conectividade
    vcols_y0 = cur_y2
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

    # Seção 2 (Meio da Coluna 1, logo abaixo do item 43): Sucos Naturais (44 a 47)
    sucos_sep_y = crepes_end_y + int(40 * s)
    sep_bar_h = max(3, int(9 * s))
    draw2.line(
        [(scx0 + max(1, int(2 * s)), sucos_sep_y), (scx1 - max(1, int(2 * s)), sucos_sep_y)],
        fill=accent,
        width=sep_bar_h,
    )
    sucos_hdr_y0 = sucos_sep_y + int(22 * s)
    scy_in = draw_card_title_bar(
        draw2,
        scx0,
        sucos_hdr_y0,
        scx1,
        "Sucos Naturais",
        "Copo & Jarra",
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
    ccy_in = draw_card_title_bar(draw2, ccx0, vcols_y0, ccx1, "Cervejas & Drinks", "Geladas & Doses", fonts, colors, s, is_pill_sub=False)
    draw_column_items(draw2, ccx0, ccy_in, ccx1, vcols_y1, data.get("cervejas_drinks", []), fonts, colors, s, fs, line_gap)

    # Coluna 3 (Verso): Bebidas Sem Álcool (68 a 92 — agora com altura total da página!)
    bcx0 = int(tx0 + 2 * (col_w + col_gap))
    bcx1 = int(bcx0 + col_w)
    draw_section_card_shell(page2, draw2, bcx0, vcols_y0, bcx1, vcols_y1, bg_card, colors["border"], accent, s)
    bcy_in = draw_card_title_bar(draw2, bcx0, vcols_y0, bcx1, "Bebidas Sem Álcool", "Lata, 600ml & 2L", fonts, colors, s, is_pill_sub=False)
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
