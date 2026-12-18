import math
import os
from PIL import Image, ImageDraw
import pdf_engine


def _load_banner_fonts(scale: float, font_scale: float):
    fs = scale * font_scale
    return {
        "brand": pdf_engine.load_font("black", max(18, int(68 * scale))),
        "badge": pdf_engine.load_font("black", max(14, int(36 * fs))),
        "headline": pdf_engine.load_font("black", max(28, int(136 * fs))),
        "headline_md": pdf_engine.load_font("black", max(22, int(98 * fs))),
        "subheadline": pdf_engine.load_font("bold", max(16, int(46 * fs))),
        "price_label": pdf_engine.load_font("bold", max(14, int(30 * fs))),
        "price_big": pdf_engine.load_font("black", max(28, int(126 * fs))),
        "item_name": pdf_engine.load_font("bold", max(16, int(44 * fs))),
        "item_price": pdf_engine.load_font("black", max(16, int(46 * fs))),
        "item_desc": pdf_engine.load_font("regular", max(13, int(28 * fs))),
        "card_title": pdf_engine.load_font("black", max(16, int(42 * fs))),
        "footer_lbl": pdf_engine.load_font("bold", max(13, int(30 * scale))),
        "footer_val": pdf_engine.load_font("black", max(13, int(32 * scale))),
        "note": pdf_engine.load_font("regular", max(13, int(28 * scale))),
    }


def _draw_centered_wrapped(draw, cx, y0, max_w, text, font, fill, line_spacing=1.12):
    if not text:
        return y0
    lines = pdf_engine.wrap_text(draw, text, font, max_w)
    cur_y = y0
    sample = draw.textbbox((0, 0), "ÁÉÍÓÚÇÃÕR$019", font=font)
    lh = int((sample[3] - sample[1]) * line_spacing)
    for ln in lines:
        bb = draw.textbbox((0, 0), ln, font=font)
        lw = bb[2] - bb[0]
        draw.text((int(cx - lw / 2 - bb[0]), int(cur_y - bb[1])), ln, font=font, fill=fill)
        cur_y += lh
    return cur_y


def _draw_banner_item(draw, x0, x1, y0, item, fonts, colors, s):
    name = str(item.get("name", "")).strip().upper()
    price = str(item.get("price", "")).strip()
    desc = str(item.get("desc", "")).strip()

    f_name = fonts["item_name"]
    f_price = fonts["item_price"]
    f_desc = fonts["item_desc"]

    nb = draw.textbbox((0, 0), name or "A", font=f_name)
    pb = draw.textbbox((0, 0), price or "R$ 0", font=f_price)
    nw, nh = nb[2] - nb[0], nb[3] - nb[1]
    pw, ph = pb[2] - pb[0], pb[3] - pb[1]
    row_h = max(nh, ph)

    draw.text((x0 - nb[0], y0 - nb[1]), name, font=f_name, fill=colors["white"])
    if price:
        px = x1 - pw
        draw.text((px - pb[0], y0 - pb[1]), price, font=f_price, fill=colors["price"])
        dot_x0 = x0 + nw + int(16 * s)
        dot_x1 = px - int(16 * s)
        if dot_x1 > dot_x0 + int(18 * s):
            dot_y = int(y0 + row_h * 0.78)
            step = max(8, int(14 * s))
            for dx in range(int(dot_x0), int(dot_x1), step):
                draw.ellipse([dx, dot_y, dx + max(2, int(3.5 * s)), dot_y + max(2, int(3.5 * s))], fill=colors["dots"])

    end_y = y0 + int(row_h * 1.18)
    if desc:
        desc_lines = pdf_engine.wrap_text(draw, desc, f_desc, (x1 - x0) - int(8 * s))
        db = draw.textbbox((0, 0), "Ág", font=f_desc)
        dlh = int((db[3] - db[1]) * 1.22)
        for ln in desc_lines:
            draw.text((x0, end_y - db[1]), ln, font=f_desc, fill=colors["muted"])
            end_y += dlh
        end_y += int(6 * s)
    return end_y


def _draw_prohibition_ring(draw: ImageDraw.ImageDraw, sz: int, red=(185, 28, 28, 255)):
    pad = int(sz * 0.08)
    ring_w = max(6, int(sz * 0.095))
    draw.ellipse([pad, pad, sz - pad, sz - pad], outline=red, width=ring_w)
    cx = sz / 2.0
    cy = sz / 2.0
    r = (sz / 2.0) - pad - ring_w * 0.35
    d = r * math.cos(math.pi / 4.0)
    draw.line([(cx - d, cy - d), (cx + d, cy + d)], fill=red, width=ring_w)


def _render_sign_icon(icon_type: str, size_px: int, custom_icon_uri: str = ""):
    if size_px <= 16:
        return None

    # 1. Suporte a ícone/imagem personalizada enviada pelo usuário (PNG/JPG base64)
    if icon_type == "custom" and custom_icon_uri:
        custom_im = pdf_engine.decode_data_uri(custom_icon_uri)
        if custom_im is not None:
            custom_im = custom_im.convert("RGBA")
            w, h = custom_im.size
            scale = min(size_px / float(w), size_px / float(h))
            nw, nh = max(1, int(w * scale)), max(1, int(h * scale))
            resized = custom_im.resize((nw, nh), Image.Resampling.LANCZOS)
            canvas = Image.new("RGBA", (size_px, size_px), (0, 0, 0, 0))
            canvas.paste(resized, ((size_px - nw) // 2, (size_px - nh) // 2), resized)
            return canvas

    if not icon_type or icon_type == "nenhum":
        return None

    ss = 3
    sz = size_px * ss
    im = Image.new("RGBA", (sz, sz), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)
    black = (15, 23, 42, 255)
    red = (185, 28, 28, 255)
    yellow = (234, 179, 8, 255)
    blue = (37, 99, 235, 255)
    green = (22, 163, 74, 255)
    white = (255, 255, 255, 255)

    if icon_type == "proibido_comer_beber":
        # Copo com canudo à esquerda
        sw = max(4, int(sz * 0.038))
        draw.line(
            [(int(sz * 0.35), int(sz * 0.36)), (int(sz * 0.37), int(sz * 0.25)), (int(sz * 0.47), int(sz * 0.23))],
            fill=black, width=sw, joint="curve"
        )
        draw.rounded_rectangle([int(sz * 0.23), int(sz * 0.35), int(sz * 0.48), int(sz * 0.41)], radius=int(sz * 0.02), fill=black)
        draw.polygon(
            [(int(sz * 0.25), int(sz * 0.42)), (int(sz * 0.46), int(sz * 0.42)), (int(sz * 0.435), int(sz * 0.75)), (int(sz * 0.275), int(sz * 0.75))],
            fill=black
        )
        # Hambúrguer estilizado à direita (muito mais legível que batata)
        draw.pieslice([int(sz * 0.53), int(sz * 0.38), int(sz * 0.79), int(sz * 0.56)], start=180, end=360, fill=black)
        draw.rounded_rectangle([int(sz * 0.51), int(sz * 0.51), int(sz * 0.81), int(sz * 0.575)], radius=int(sz * 0.025), fill=black)
        draw.rounded_rectangle([int(sz * 0.53), int(sz * 0.60), int(sz * 0.79), int(sz * 0.71)], radius=int(sz * 0.03), fill=black)
        _draw_prohibition_ring(draw, sz, red=red)

    elif icon_type == "proibido_marmita":
        # Garfo à esquerda
        gx = int(sz * 0.25)
        for dx in (-0.024, 0.0, 0.024):
            draw.rounded_rectangle(
                [int(gx + sz * dx - sz * 0.009), int(sz * 0.28), int(gx + sz * dx + sz * 0.009), int(sz * 0.46)],
                radius=int(sz * 0.007), fill=black
            )
        draw.rounded_rectangle([int(gx - sz * 0.034), int(sz * 0.44), int(gx + sz * 0.034), int(sz * 0.50)], radius=int(sz * 0.015), fill=black)
        draw.rounded_rectangle([int(gx - sz * 0.016), int(sz * 0.49), int(gx + sz * 0.016), int(sz * 0.74)], radius=int(sz * 0.012), fill=black)

        # Marmita/Embalagem central
        draw.rounded_rectangle([int(sz * 0.34), int(sz * 0.43), int(sz * 0.66), int(sz * 0.70)], radius=int(sz * 0.045), fill=black)
        draw.rounded_rectangle([int(sz * 0.38), int(sz * 0.47), int(sz * 0.62), int(sz * 0.66)], radius=int(sz * 0.025), fill=white)
        draw.rounded_rectangle([int(sz * 0.42), int(sz * 0.51), int(sz * 0.58), int(sz * 0.62)], radius=int(sz * 0.018), fill=black)
        draw.rounded_rectangle([int(sz * 0.32), int(sz * 0.35), int(sz * 0.68), int(sz * 0.40)], radius=int(sz * 0.02), fill=black)

        # Faca à direita
        kx = int(sz * 0.75)
        draw.rounded_rectangle([int(kx - sz * 0.02), int(sz * 0.28), int(kx + sz * 0.025), int(sz * 0.54)], radius=int(sz * 0.018), fill=black)
        draw.rounded_rectangle([int(kx - sz * 0.016), int(sz * 0.52), int(kx + sz * 0.016), int(sz * 0.74)], radius=int(sz * 0.012), fill=black)
        _draw_prohibition_ring(draw, sz, red=red)

    elif icon_type == "proibido_bebida_externa":
        # Garrafa à esquerda
        draw.rounded_rectangle([int(sz * 0.33), int(sz * 0.24), int(sz * 0.41), int(sz * 0.37)], radius=int(sz * 0.012), fill=black)
        draw.rounded_rectangle([int(sz * 0.28), int(sz * 0.36), int(sz * 0.46), int(sz * 0.76)], radius=int(sz * 0.04), fill=black)
        # Lata à direita
        draw.rounded_rectangle([int(sz * 0.53), int(sz * 0.44), int(sz * 0.72), int(sz * 0.76)], radius=int(sz * 0.03), fill=black)
        draw.rounded_rectangle([int(sz * 0.55), int(sz * 0.41), int(sz * 0.70), int(sz * 0.45)], radius=int(sz * 0.012), fill=black)
        _draw_prohibition_ring(draw, sz, red=red)

    elif icon_type == "proibido_vidro":
        # Garrafa de vidro central destacada
        draw.rounded_rectangle([int(sz * 0.44), int(sz * 0.22), int(sz * 0.56), int(sz * 0.38)], radius=int(sz * 0.015), fill=black)
        draw.polygon(
            [(int(sz * 0.44), int(sz * 0.37)), (int(sz * 0.56), int(sz * 0.37)), (int(sz * 0.62), int(sz * 0.48)), (int(sz * 0.38), int(sz * 0.48))],
            fill=black
        )
        draw.rounded_rectangle([int(sz * 0.38), int(sz * 0.46), int(sz * 0.62), int(sz * 0.78)], radius=int(sz * 0.035), fill=black)
        _draw_prohibition_ring(draw, sz, red=red)

    elif icon_type == "proibido_fumar":
        draw.rounded_rectangle([int(sz * 0.20), int(sz * 0.53), int(sz * 0.68), int(sz * 0.63)], radius=int(sz * 0.015), fill=black)
        draw.rectangle([int(sz * 0.71), int(sz * 0.53), int(sz * 0.77), int(sz * 0.63)], fill=black)
        draw.rectangle([int(sz * 0.79), int(sz * 0.53), int(sz * 0.82), int(sz * 0.63)], fill=black)
        sw = max(3, int(sz * 0.024))
        draw.arc([int(sz * 0.65), int(sz * 0.31), int(sz * 0.78), int(sz * 0.49)], start=250, end=80, fill=black, width=sw)
        draw.arc([int(sz * 0.72), int(sz * 0.26), int(sz * 0.85), int(sz * 0.46)], start=250, end=80, fill=black, width=sw)
        _draw_prohibition_ring(draw, sz, red=red)

    elif icon_type == "proibido_som_alto":
        # Caixa de som + ondas
        draw.rounded_rectangle([int(sz * 0.26), int(sz * 0.30), int(sz * 0.56), int(sz * 0.72)], radius=int(sz * 0.03), fill=black)
        draw.ellipse([int(sz * 0.35), int(sz * 0.35), int(sz * 0.47), int(sz * 0.47)], fill=white)
        draw.ellipse([int(sz * 0.32), int(sz * 0.50), int(sz * 0.50), int(sz * 0.68)], fill=white)
        draw.ellipse([int(sz * 0.37), int(sz * 0.55), int(sz * 0.45), int(sz * 0.63)], fill=black)
        sw = max(4, int(sz * 0.032))
        draw.arc([int(sz * 0.54), int(sz * 0.38), int(sz * 0.70), int(sz * 0.64)], start=300, end=60, fill=black, width=sw)
        draw.arc([int(sz * 0.60), int(sz * 0.30), int(sz * 0.80), int(sz * 0.72)], start=300, end=60, fill=black, width=sw)
        _draw_prohibition_ring(draw, sz, red=red)

    elif icon_type == "proibido_pets":
        # Pata estilizada
        draw.ellipse([int(sz * 0.36), int(sz * 0.50), int(sz * 0.64), int(sz * 0.72)], fill=black)
        for px, py in [(0.31, 0.40), (0.43, 0.32), (0.57, 0.32), (0.69, 0.40)]:
            draw.ellipse([int(sz * (px - 0.055)), int(sz * (py - 0.07)), int(sz * (px + 0.055)), int(sz * (py + 0.07))], fill=black)
        _draw_prohibition_ring(draw, sz, red=red)

    elif icon_type == "atencao":
        pts = [(sz * 0.5, sz * 0.10), (sz * 0.90, sz * 0.86), (sz * 0.10, sz * 0.86)]
        draw.polygon(pts, fill=yellow, outline=black)
        draw.line([pts[0], pts[1], pts[2], pts[0]], fill=black, width=max(4, int(sz * 0.052)), joint="curve")
        draw.rounded_rectangle([int(sz * 0.455), int(sz * 0.34), int(sz * 0.545), int(sz * 0.62)], radius=int(sz * 0.03), fill=black)
        draw.ellipse([int(sz * 0.45), int(sz * 0.68), int(sz * 0.55), int(sz * 0.78)], fill=black)

    elif icon_type == "info":
        pad = int(sz * 0.08)
        draw.ellipse([pad, pad, sz - pad, sz - pad], fill=blue)
        draw.ellipse([int(sz * 0.44), int(sz * 0.24), int(sz * 0.56), int(sz * 0.36)], fill=white)
        draw.rounded_rectangle([int(sz * 0.44), int(sz * 0.42), int(sz * 0.56), int(sz * 0.76)], radius=int(sz * 0.035), fill=white)

    elif icon_type == "wifi":
        pad = int(sz * 0.08)
        draw.ellipse([pad, pad, sz - pad, sz - pad], fill=blue)
        sw = max(5, int(sz * 0.055))
        draw.arc([int(sz * 0.22), int(sz * 0.28), int(sz * 0.78), int(sz * 0.84)], start=225, end=315, fill=white, width=sw)
        draw.arc([int(sz * 0.32), int(sz * 0.39), int(sz * 0.68), int(sz * 0.75)], start=225, end=315, fill=white, width=sw)
        draw.arc([int(sz * 0.41), int(sz * 0.50), int(sz * 0.59), int(sz * 0.68)], start=225, end=315, fill=white, width=sw)
        draw.ellipse([int(sz * 0.455), int(sz * 0.65), int(sz * 0.545), int(sz * 0.74)], fill=white)

    elif icon_type == "permitido_check":
        pad = int(sz * 0.08)
        draw.ellipse([pad, pad, sz - pad, sz - pad], fill=green)
        sw = max(6, int(sz * 0.085))
        draw.line(
            [(int(sz * 0.30), int(sz * 0.52)), (int(sz * 0.45), int(sz * 0.67)), (int(sz * 0.72), int(sz * 0.35))],
            fill=white, width=sw, joint="curve"
        )
    else:
        return None

    return im.resize((size_px, size_px), Image.Resampling.LANCZOS)


def _generate_placa_page(
    data: dict,
    total_w_px: int,
    total_h_px: int,
    bleed_px: int,
    trim_w_px: int,
    trim_h_px: int,
    show_crop: bool,
    font_scale: float,
) -> Image.Image:
    st = data.get("settings", {})
    content = data.get("content", {})
    meta = data.get("meta", {})

    sign_color = pdf_engine.hex_to_rgb(st.get("sign_color", "#3b82c4"), (59, 130, 196))
    placa_theme = str(st.get("placa_theme", "light"))  # "light" ou "dark"
    bg_col = (8, 21, 38) if placa_theme == "dark" else (255, 255, 255)
    text_color = (255, 255, 255) if placa_theme == "dark" else (15, 23, 42)
    sub_color = (203, 213, 225) if placa_theme == "dark" else (51, 65, 85)

    lum = 0.299 * sign_color[0] + 0.587 * sign_color[1] + 0.114 * sign_color[2]
    header_fg = (15, 23, 42) if lum > 175 else (255, 255, 255)

    page = Image.new("RGB", (total_w_px, total_h_px), bg_col)
    draw = ImageDraw.Draw(page)

    if show_crop and bleed_px > 0:
        pdf_engine.draw_crop_marks(draw, total_w_px, total_h_px, bleed_px)

    min_side = min(trim_w_px, trim_h_px)
    is_landscape = trim_w_px >= trim_h_px

    outer_pad = int(min_side * 0.045)
    border_w = max(4, int(min_side * 0.016))
    bx0 = bleed_px + outer_pad
    by0 = bleed_px + outer_pad
    bx1 = bleed_px + trim_w_px - outer_pad
    by1 = bleed_px + trim_h_px - outer_pad
    outer_r = max(12, int(min_side * 0.05))

    draw.rounded_rectangle([bx0, by0, bx1, by1], radius=outer_r, outline=sign_color, width=border_w)

    inner_pad = int(min_side * 0.045)
    hx0 = bx0 + inner_pad
    hy0 = by0 + inner_pad
    hx1 = bx1 - inner_pad
    avail_h = (by1 - by0) - inner_pad * 2

    raw_hdr = content.get("sign_header")
    header_txt = ("AVISO" if raw_hdr is None else str(raw_hdr)).strip().upper()
    if header_txt:
        # Altura proporcional da faixa superior sem estourar
        hdr_h = int(avail_h * (0.24 if is_landscape else 0.19))
        hy1 = hy0 + hdr_h
        hdr_r = max(10, int(min_side * 0.034))
        draw.rounded_rectangle([hx0, hy0, hx1, hy1], radius=hdr_r, fill=sign_color)

        max_hw = int((hx1 - hx0) * 0.90)
        max_hh = int(hdr_h * 0.66)
        h_size = max(20, int(hdr_h * 0.64))
        f_hdr = pdf_engine.load_font("black", h_size)
        for _ in range(24):
            bb = draw.textbbox((0, 0), header_txt, font=f_hdr)
            if (bb[2] - bb[0]) <= max_hw and (bb[3] - bb[1]) <= max_hh:
                break
            h_size = max(16, int(h_size * 0.90))
            f_hdr = pdf_engine.load_font("black", h_size)
        bb = draw.textbbox((0, 0), header_txt, font=f_hdr)
        hw, hh = bb[2] - bb[0], bb[3] - bb[1]
        draw.text(
            (int((hx0 + hx1) / 2 - hw / 2 - bb[0]), int((hy0 + hy1) / 2 - hh / 2 - bb[1])),
            header_txt,
            font=f_hdr,
            fill=header_fg,
        )
        body_top = hy1 + int(min_side * 0.04)
    else:
        body_top = hy0 + int(min_side * 0.02)

    body_bot = by1 - inner_pad
    if st.get("show_logo", False):
        foot_txt = f"{meta.get('brand_main', 'ARENA')} {meta.get('brand_accent', 'JUVENAL')}".strip().upper()
        f_ft = pdf_engine.load_font("bold", max(14, int(min_side * 0.026)))
        fb = draw.textbbox((0, 0), foot_txt, font=f_ft)
        fh = fb[3] - fb[1]
        draw.text(
            (int((bx0 + bx1) / 2 - (fb[2] - fb[0]) / 2 - fb[0]), body_bot - fh - fb[1]),
            foot_txt,
            font=f_ft,
            fill=(148, 163, 184) if placa_theme == "dark" else (100, 116, 139),
        )
        body_bot -= fh + int(min_side * 0.022)

    body_w = hx1 - hx0
    body_h = max(40, body_bot - body_top)

    icon_type = str(content.get("sign_icon", "proibido_comer_beber")).strip()
    custom_icon_uri = str(data.get("assets", {}).get("sign_custom_icon", "")).strip()
    icon_pos = str(st.get("sign_icon_pos", "right" if is_landscape else "top"))
    icon_scale = float(st.get("sign_icon_scale", 1.0))
    text_align = str(st.get("sign_text_align", "center"))

    has_icon = (icon_type and icon_type != "nenhum" and icon_pos != "none")
    if icon_type == "custom" and not custom_icon_uri:
        has_icon = False

    if has_icon:
        if icon_pos in ("right", "left"):
            gap = int(body_w * 0.04)
            icon_col_w = int(body_w * 0.42)
            text_col_w = body_w - icon_col_w - gap
            if icon_pos == "right":
                text_x0, text_x1 = hx0, hx0 + text_col_w
                icon_area_x0, icon_area_x1 = text_x1 + gap, hx1
            else:
                icon_area_x0, icon_area_x1 = hx0, hx0 + icon_col_w
                text_x0, text_x1 = icon_area_x1 + gap, hx1
            text_y0, text_y1 = body_top, body_bot
            base_sz = min(icon_area_x1 - icon_area_x0, body_h) * 0.90
            icon_sz = max(24, int(base_sz * icon_scale))
            icon_cx = (icon_area_x0 + icon_area_x1) // 2
            icon_cy = (body_top + body_bot) // 2
        else:  # "top"
            gap = int(body_h * 0.04)
            icon_area_h = int(body_h * 0.42)
            base_sz = min(body_w * 0.70, icon_area_h * 0.92)
            icon_sz = max(24, int(base_sz * icon_scale))
            icon_cx = (hx0 + hx1) // 2
            icon_cy = body_top + icon_area_h // 2
            text_x0, text_x1 = hx0, hx1
            text_y0, text_y1 = body_top + icon_area_h + gap, body_bot

        icon_im = _render_sign_icon(icon_type, icon_sz, custom_icon_uri)
        if icon_im is not None:
            page.paste(icon_im, (icon_cx - icon_sz // 2, icon_cy - icon_sz // 2), icon_im)
    else:
        text_x0, text_x1 = hx0, hx1
        text_y0, text_y1 = body_top, body_bot

    raw_msg = str(content.get("body_text") or "PROIBIDO\nCOMER E\nBEBER NESTE\nLOCAL").strip().upper()
    sub_msg = str(content.get("subheadline") or "").strip().upper()

    t_w = max(40, text_x1 - text_x0)
    t_h = max(40, text_y1 - text_y0)

    raw_lines = [ln.strip() for ln in raw_msg.splitlines() if ln.strip()]
    if not raw_lines:
        raw_lines = ["AVISO"]

    f_size = max(20, int(min_side * 0.135 * font_scale))
    wrapped, sub_lines = [], []
    lh, sub_lh, total_th = 0, 0, 0
    f_msg = pdf_engine.load_font("black", f_size)
    f_sub = pdf_engine.load_font("bold", max(14, int(f_size * 0.42)))

    for _ in range(30):
        f_msg = pdf_engine.load_font("black", f_size)
        wrapped = []
        for rl in raw_lines:
            wrapped.extend(pdf_engine.wrap_text(draw, rl, f_msg, int(t_w * 0.96)))
        sample = draw.textbbox((0, 0), "ÁÉÍÓÚÇÃÕ", font=f_msg)
        placa_line_gap = float(st.get("line_gap", 7))
        lh = int((sample[3] - sample[1]) * (1.02 + placa_line_gap * 0.02))
        total_th = len(wrapped) * lh

        sub_lines = []
        sub_lh = 0
        if sub_msg:
            f_sub = pdf_engine.load_font("bold", max(14, int(f_size * 0.42)))
            sub_lines = pdf_engine.wrap_text(draw, sub_msg, f_sub, int(t_w * 0.96))
            sb = draw.textbbox((0, 0), "ÁÉÍÓÚÇÃÕ", font=f_sub)
            sub_lh = int((sb[3] - sb[1]) * 1.25)
            total_th += int(f_size * 0.35) + len(sub_lines) * sub_lh

        max_line_w = max((draw.textbbox((0, 0), ln, font=f_msg)[2] - draw.textbbox((0, 0), ln, font=f_msg)[0]) for ln in wrapped)
        if total_th <= int(t_h * 0.94) and max_line_w <= int(t_w * 0.98):
            break
        f_size = max(16, int(f_size * 0.92))

    cur_ty = text_y0 + max(0, (t_h - total_th) // 2)
    for ln in wrapped:
        bb = draw.textbbox((0, 0), ln, font=f_msg)
        lw = bb[2] - bb[0]
        tx = int(text_x0 + int(t_w * 0.02) - bb[0]) if text_align == "left" else int((text_x0 + text_x1) / 2 - lw / 2 - bb[0])
        draw.text((tx, int(cur_ty - bb[1])), ln, font=f_msg, fill=text_color)
        cur_ty += lh

    if sub_lines:
        cur_ty += int(f_size * 0.30)
        for ln in sub_lines:
            bb = draw.textbbox((0, 0), ln, font=f_sub)
            lw = bb[2] - bb[0]
            tx = int(text_x0 + int(t_w * 0.02) - bb[0]) if text_align == "left" else int((text_x0 + text_x1) / 2 - lw / 2 - bb[0])
            draw.text((tx, int(cur_ty - bb[1])), ln, font=f_sub, fill=sub_color)
            cur_ty += sub_lh

    return page


def generate_banner_pdf(data: dict, output_pdf_path: str) -> str:
    st = data.get("settings", {})
    meta = data.get("meta", {})
    content = data.get("content", {})
    items = data.get("items", [])

    w_mm = float(st.get("width_mm", 1200))
    h_mm = float(st.get("height_mm", 800))
    bleed_mm = float(st.get("bleed_mm", 5))
    show_crop = bool(st.get("show_crop_marks", True))
    font_scale = float(st.get("font_scale", 1.0))
    line_gap = float(st.get("line_gap", 7))
    gap_ratio = max(0.3, line_gap / 7.0)
    layout = str(st.get("layout", "promo"))

    total_w_mm = w_mm + bleed_mm * 2
    total_h_mm = h_mm + bleed_mm * 2

    max_dim_mm = max(total_w_mm, total_h_mm)
    dpi = 240.0 if max_dim_mm <= 600 else (150.0 if max_dim_mm <= 1300 else 100.0)
    mm_to_px = dpi / 25.4

    total_w_px = int(round(total_w_mm * mm_to_px))
    total_h_px = int(round(total_h_mm * mm_to_px))
    bleed_px = int(round(bleed_mm * mm_to_px))

    trim_w_px = total_w_px - bleed_px * 2
    trim_h_px = total_h_px - bleed_px * 2

    if layout == "placa":
        page = _generate_placa_page(
            data, total_w_px, total_h_px, bleed_px, trim_w_px, trim_h_px, show_crop, font_scale
        )
        out_dir = os.path.dirname(os.path.abspath(output_pdf_path))
        if out_dir and not os.path.exists(out_dir):
            os.makedirs(out_dir, exist_ok=True)
        page.save(output_pdf_path, "PDF", resolution=dpi)
        return output_pdf_path

    # Escala proporcional à menor dimensão de referência (800mm @ 150 DPI ~ 4724px -> ref 2400px)
    s = min(trim_w_px, trim_h_px) / 2100.0
    fonts = _load_banner_fonts(s, font_scale)

    bg_primary = pdf_engine.hex_to_rgb(st.get("bg_primary", "#081526"), (8, 21, 38))
    bg_card = pdf_engine.hex_to_rgb(st.get("bg_card", "#0e2038"), (14, 32, 56))
    accent = pdf_engine.hex_to_rgb(st.get("accent_color", "#f59e0b"), (245, 158, 11))
    price_col = pdf_engine.hex_to_rgb(st.get("price_color", "#ffffff"), (255, 255, 255))

    colors = {
        "bg_primary": bg_primary,
        "bg_card": bg_card,
        "accent": accent,
        "price": price_col,
        "white": (255, 255, 255),
        "muted": (203, 213, 225),
        "border": (45, 76, 118),
        "dots": (71, 85, 105),
    }

    page = Image.new("RGB", (total_w_px, total_h_px), bg_primary)
    draw = ImageDraw.Draw(page)

    if show_crop and bleed_px > 0:
        pdf_engine.draw_crop_marks(draw, total_w_px, total_h_px, bleed_px)

    pad_x = int(90 * s)
    pad_y = int(75 * s)
    tx0 = bleed_px + pad_x
    ty0 = bleed_px + pad_y
    tx1 = bleed_px + trim_w_px - pad_x
    ty1 = bleed_px + trim_h_px - pad_y
    tw = tx1 - tx0
    cx = (tx0 + tx1) // 2

    # Moldura externa sutil de acabamento
    draw.rounded_rectangle(
        [tx0 - int(28 * s), ty0 - int(24 * s), tx1 + int(28 * s), ty1 + int(24 * s)],
        radius=max(8, int(24 * s)),
        outline=colors["border"],
        width=max(2, int(4 * s)),
    )

    cur_y = ty0

    # Cabeçalho superior da marca
    logo_im = None
    if st.get("show_logo", True):
        logo_uri = data.get("assets", {}).get("logo", "")
        if logo_uri:
            logo_im = pdf_engine.decode_data_uri(logo_uri)

    brand_main = str(meta.get("brand_main", "ARENA")).strip().upper()
    brand_accent = str(meta.get("brand_accent", "JUVENAL")).strip().upper()
    brand_sub = str(meta.get("brand_sub", "GASTRONOMIA & ESPORTE")).strip().upper()

    hdr_h = int(130 * s)
    lx = tx0
    if logo_im is not None:
        l_sz = int(112 * s)
        l_res = logo_im.resize((l_sz, l_sz), Image.Resampling.LANCZOS)
        page.paste(l_res, (lx, cur_y + (hdr_h - l_sz) // 2), l_res)
        lx += l_sz + int(28 * s)

    f_br = fonts["brand"]
    b1 = draw.textbbox((0, 0), brand_main + " ", font=f_br)
    b2 = draw.textbbox((0, 0), brand_accent, font=f_br)
    bh = max(b1[3] - b1[1], b2[3] - b2[1])
    by = cur_y + (hdr_h - bh) // 2 - b1[1]
    draw.text((lx, by), brand_main, font=f_br, fill=colors["white"])
    draw.text((lx + (b1[2] - b1[0]), by), brand_accent, font=f_br, fill=accent)

    # Selo / Badge superior direito
    badge_txt = str(content.get("badge", "")).strip().upper()
    if badge_txt:
        f_bg = fonts["badge"]
        bb = draw.textbbox((0, 0), badge_txt, font=f_bg)
        bw, bht = bb[2] - bb[0], bb[3] - bb[1]
        bp_x, bp_y = int(30 * s), int(16 * s)
        bx0 = tx1 - bw - bp_x * 2
        by0 = cur_y + (hdr_h - bht - bp_y * 2) // 2
        draw.rounded_rectangle(
            [bx0, by0, tx1, by0 + bht + bp_y * 2],
            radius=max(6, int(14 * s)),
            fill=accent,
        )
        # Texto escuro ou branco contrastante no badge
        lum = 0.299 * accent[0] + 0.587 * accent[1] + 0.114 * accent[2]
        badge_fg = (8, 21, 38) if lum > 150 else (255, 255, 255)
        draw.text((bx0 + bp_x - bb[0], by0 + bp_y - bb[1]), badge_txt, font=f_bg, fill=badge_fg)

    cur_y += hdr_h + int(16 * s)
    draw.line([(tx0, cur_y), (tx1, cur_y)], fill=accent, width=max(3, int(7 * s)))
    cur_y += int(36 * s)

    # Barra de rodapé (Contatos / Observação)
    show_footer = bool(st.get("show_footer", True))
    footer_h = int(112 * s) if show_footer else 0
    bot_limit = ty1 - footer_h - (int(28 * s) if show_footer else 0)

    if show_footer:
        fy0 = ty1 - footer_h
        pdf_engine.draw_section_card_shell(page, draw, tx0, fy0, tx1, ty1, bg_card, colors["border"], accent, s)
        pairs = []
        if meta.get("delivery"):
            pairs.append(("DELIVERY:", str(meta["delivery"]).upper()))
        if meta.get("instagram"):
            pairs.append(("INSTAGRAM:", str(meta["instagram"]).upper()))
        if meta.get("wifi"):
            pairs.append(("WI-FI:", str(meta["wifi"]).upper()))
        if content.get("footer_note"):
            pairs.append(("", str(content["footer_note"]).upper()))

        f_fl = fonts["footer_lbl"]
        f_fv = fonts["footer_val"]
        f_cy = fy0 + footer_h / 2.0 + int(4 * s)
        if pairs:
            step_w = (tw - int(64 * s)) / float(len(pairs))
            for idx, (lbl, val) in enumerate(pairs):
                px = tx0 + int(32 * s) + int(idx * step_w)
                if lbl:
                    lb = draw.textbbox((0, 0), lbl, font=f_fl)
                    vb = draw.textbbox((0, 0), val, font=f_fv)
                    lh = lb[3] - lb[1]
                    vh = vb[3] - vb[1]
                    draw.text((px - lb[0], int(f_cy - lh / 2 - lb[1])), lbl, font=f_fl, fill=colors["muted"])
                    draw.text(
                        (px + (lb[2] - lb[0]) + int(12 * s) - vb[0], int(f_cy - vh / 2 - vb[1])),
                        val,
                        font=f_fv,
                        fill=colors["price"],
                    )
                else:
                    vb = draw.textbbox((0, 0), val, font=f_fv)
                    vh = vb[3] - vb[1]
                    draw.text((px - vb[0], int(f_cy - vh / 2 - vb[1])), val, font=f_fv, fill=accent)

    # Headline & Subheadline
    headline = str(content.get("headline", "")).strip().upper()
    subheadline = str(content.get("subheadline", "")).strip()
    show_price_badge = bool(content.get("show_price_badge", True))
    price_label = str(content.get("price_label", "A PARTIR DE")).strip().upper()
    price_value = str(content.get("price_value", "")).strip()

    is_landscape = trim_w_px >= trim_h_px

    if layout == "promo":
        # Topo: Headline + Subheadline centralizados
        if headline:
            cur_y = _draw_centered_wrapped(draw, cx, cur_y, int(tw * 0.94), headline, fonts["headline"], colors["white"])
            cur_y += int(14 * s)
        if subheadline:
            cur_y = _draw_centered_wrapped(draw, cx, cur_y, int(tw * 0.90), subheadline, fonts["subheadline"], accent)
            cur_y += int(34 * s)

        # Corpo: Preço em destaque + Lista de itens (lado a lado se horizontal, empilhado se vertical)
        if show_price_badge and price_value and items and is_landscape:
            left_w = int(tw * 0.36)
            gap_x = int(40 * s)
            px0, px1 = tx0, tx0 + left_w
            ix0, ix1 = px1 + gap_x, tx1

            pdf_engine.draw_section_card_shell(page, draw, px0, cur_y, px1, bot_limit, bg_card, accent, accent, s)
            pcx = (px0 + px1) // 2
            pcy = (cur_y + bot_limit) // 2
            if price_label:
                lb = draw.textbbox((0, 0), price_label, font=fonts["price_label"])
                draw.text(
                    (pcx - (lb[2] - lb[0]) // 2 - lb[0], pcy - int(96 * s) - lb[1]),
                    price_label,
                    font=fonts["price_label"],
                    fill=colors["muted"],
                )
            vb = draw.textbbox((0, 0), price_value, font=fonts["price_big"])
            draw.text(
                (pcx - (vb[2] - vb[0]) // 2 - vb[0], pcy - int(22 * s) - vb[1]),
                price_value,
                font=fonts["price_big"],
                fill=accent,
            )

            pdf_engine.draw_section_card_shell(page, draw, ix0, cur_y, ix1, bot_limit, bg_card, colors["border"], accent, s)
            iy = cur_y + int(42 * s)
            for it in items:
                if iy > bot_limit - int(55 * s):
                    break
                iy = _draw_banner_item(draw, ix0 + int(42 * s), ix1 - int(42 * s), iy, it, fonts, colors, s)
                iy += int(18 * s * gap_ratio)
        else:
            if show_price_badge and price_value:
                box_h = int(200 * s)
                box_w = min(tw, int(720 * s))
                bx0 = cx - box_w // 2
                bx1 = cx + box_w // 2
                pdf_engine.draw_section_card_shell(page, draw, bx0, cur_y, bx1, cur_y + box_h, bg_card, accent, accent, s)
                if price_label:
                    lb = draw.textbbox((0, 0), price_label, font=fonts["price_label"])
                    draw.text(
                        (cx - (lb[2] - lb[0]) // 2 - lb[0], cur_y + int(32 * s) - lb[1]),
                        price_label,
                        font=fonts["price_label"],
                        fill=colors["muted"],
                    )
                vb = draw.textbbox((0, 0), price_value, font=fonts["price_big"])
                draw.text(
                    (cx - (vb[2] - vb[0]) // 2 - vb[0], cur_y + int(76 * s) - vb[1]),
                    price_value,
                    font=fonts["price_big"],
                    fill=accent,
                )
                cur_y += box_h + int(30 * s)

            if items:
                pdf_engine.draw_section_card_shell(page, draw, tx0, cur_y, tx1, bot_limit, bg_card, colors["border"], accent, s)
                cols = 2 if (is_landscape and len(items) > 5) else 1
                per_col = max(1, math.ceil(len(items) / float(cols)))
                c_gap = int(56 * s)
                c_w = (tw - int(84 * s) - c_gap * (cols - 1)) / float(cols)
                for c_i in range(cols):
                    sub = items[c_i * per_col : (c_i + 1) * per_col]
                    cx0 = tx0 + int(42 * s) + int(c_i * (c_w + c_gap))
                    cx1 = int(cx0 + c_w)
                    iy = cur_y + int(38 * s)
                    for it in sub:
                        if iy > bot_limit - int(45 * s):
                            break
                        iy = _draw_banner_item(draw, cx0, cx1, iy, it, fonts, colors, s)
                        iy += int(16 * s * gap_ratio)

    elif layout == "almoco":
        # Destaque centralizado + cards grandes para cada item
        if headline:
            cur_y = _draw_centered_wrapped(draw, cx, cur_y, int(tw * 0.94), headline, fonts["headline"], colors["white"])
            cur_y += int(12 * s)
        if subheadline:
            cur_y = _draw_centered_wrapped(draw, cx, cur_y, int(tw * 0.90), subheadline, fonts["subheadline"], accent)
            cur_y += int(36 * s)

        if items:
            cols = min(len(items), 3 if is_landscape else 2)
            rows_cnt = max(1, math.ceil(len(items) / float(cols)))
            gap_x = int(32 * s)
            gap_y = int(28 * s * gap_ratio)
            card_w = (tw - gap_x * (cols - 1)) / float(cols)
            card_h = (bot_limit - cur_y - gap_y * (rows_cnt - 1)) / float(rows_cnt)
            for idx, it in enumerate(items):
                r_i, c_i = divmod(idx, cols)
                kx0 = int(tx0 + c_i * (card_w + gap_x))
                ky0 = int(cur_y + r_i * (card_h + gap_y))
                kx1 = int(kx0 + card_w)
                ky1 = int(ky0 + card_h)
                pdf_engine.draw_section_card_shell(page, draw, kx0, ky0, kx1, ky1, bg_card, colors["border"], accent, s)
                kcx = (kx0 + kx1) // 2
                kcy = (ky0 + ky1) // 2
                name_str = str(it.get("name", "")).strip().upper()
                price_str = str(it.get("price", "")).strip()
                desc_str = str(it.get("desc", "")).strip()
                ny = _draw_centered_wrapped(
                    draw, kcx, kcy - int(72 * s), int(card_w - 48 * s), name_str, fonts["card_title"], colors["white"]
                )
                if price_str:
                    pb = draw.textbbox((0, 0), price_str, font=fonts["headline_md"])
                    draw.text(
                        (kcx - (pb[2] - pb[0]) // 2 - pb[0], ny + int(14 * s) - pb[1]),
                        price_str,
                        font=fonts["headline_md"],
                        fill=accent,
                    )
                if desc_str:
                    _draw_centered_wrapped(
                        draw, kcx, ky1 - int(66 * s), int(card_w - 48 * s), desc_str, fonts["item_desc"], colors["muted"]
                    )

    elif layout == "aviso":
        # Banner de Aviso / Texto Livre (Comunicado de Parede — fiel ao preview do Studio)
        if headline:
            cur_y = _draw_centered_wrapped(
                draw, cx, cur_y, int(tw * 0.80), headline, fonts["headline"], accent, line_spacing=1.08
            )
            cur_y += int(16 * s)
        if subheadline:
            cur_y = _draw_centered_wrapped(
                draw, cx, cur_y, int(tw * 0.90), subheadline, fonts["subheadline"], colors["white"], line_spacing=1.18
            )
            cur_y += int(28 * s)

        body_text = str(content.get("body_text", "")).strip()
        highlight_note = str(content.get("highlight_note", "")).strip()

        icon_type = str(content.get("sign_icon", "")).strip()
        custom_icon_uri = str(data.get("assets", {}).get("sign_custom_icon", "")).strip()
        notice_icon_pos = str(st.get("notice_icon_pos", "right"))
        notice_text_align = str(st.get("notice_text_align", "center"))
        has_icon = bool(icon_type and icon_type != "nenhum" and notice_icon_pos != "none")
        if icon_type == "custom" and not custom_icon_uri:
            has_icon = False

        box_x0, box_y0, box_x1, box_y1 = tx0, cur_y, tx1, bot_limit
        if has_icon:
            if notice_icon_pos in ("right", "left"):
                gap = int(34 * s)
                ic_w = int(tw * 0.32)
                if notice_icon_pos == "right":
                    box_x0, box_x1 = tx0, tx1 - ic_w - gap
                    ic_x0, ic_y0, ic_x1, ic_y1 = box_x1 + gap, cur_y, tx1, bot_limit
                else:
                    ic_x0, ic_y0, ic_x1, ic_y1 = tx0, cur_y, tx0 + ic_w, bot_limit
                    box_x0, box_x1 = ic_x1 + gap, tx1
            else:  # "top"
                gap = int(28 * s)
                ic_h = int((bot_limit - cur_y) * 0.36)
                ic_x0, ic_y0, ic_x1, ic_y1 = tx0, cur_y, tx1, cur_y + ic_h
                box_y0 = ic_y1 + gap

            draw.rounded_rectangle(
                [ic_x0, ic_y0, ic_x1, ic_y1],
                radius=max(10, int(28 * s)),
                fill=(255, 255, 255),
                outline=accent,
                width=max(2, int(5 * s)),
            )
            ic_sz = max(24, int(min(ic_x1 - ic_x0, ic_y1 - ic_y0) * 0.78))
            ic_im = _render_sign_icon(icon_type, ic_sz, custom_icon_uri)
            if ic_im is not None:
                ic_cx = (ic_x0 + ic_x1) // 2
                ic_cy = (ic_y0 + ic_y1) // 2
                page.paste(ic_im, (ic_cx - ic_sz // 2, ic_cy - ic_sz // 2), ic_im)

        pdf_engine.draw_section_card_shell(page, draw, box_x0, box_y0, box_x1, box_y1, bg_card, accent, accent, s)
        box_w = max(80, box_x1 - box_x0)
        box_cx = (box_x0 + box_x1) // 2
        inner_pad_x = int(64 * s)
        box_left = box_x0 + inner_pad_x
        inner_max_w = max(80, box_w - inner_pad_x * 2)
        avail_box_h = max(int(140 * s), (box_y1 - box_y0) - int(68 * s))
        paragraphs = [
            ln.strip()
            for ln in body_text.splitlines()
            if ln.strip() and ln.strip().upper() != headline
        ]

        # Escala responsiva fiel ao preview (grande para poucos tópicos, reduz suavemente se houver muitas linhas)
        pill_fill = pdf_engine.blend(bg_card, (255, 255, 255), 0.07)
        pill_outline = pdf_engine.blend(bg_card, (255, 255, 255), 0.22)

        fit_k = 1.0
        for _ in range(10):
            f_body = pdf_engine.load_font("black", max(18, int(82 * s * font_scale * fit_k)))
            f_note = pdf_engine.load_font("black", max(16, int(56 * s * font_scale * fit_k)))
            sample_b = draw.textbbox((0, 0), "ÁÉÍÓÚÇÃÕg", font=f_body)
            line_h = int((sample_b[3] - sample_b[1]) * 1.25)
            pill_pad_y = int(22 * s * fit_k)
            pill_pad_x = int(48 * s * fit_k)
            block_gap = int(34 * s * fit_k * gap_ratio)

            wrapped_blocks = []
            total_h = 0
            for p in paragraphs:
                is_bullet = p.startswith("•") or p.startswith("-")
                max_line_w = max(40, inner_max_w - (pill_pad_x * 2 if is_bullet else 0))
                wlines = pdf_engine.wrap_text(draw, p, f_body, max_line_w)
                block_h = len(wlines) * line_h + (pill_pad_y * 2 if is_bullet else 0)
                wrapped_blocks.append((is_bullet, wlines, block_h))
                total_h += block_h + block_gap

            if highlight_note:
                note_lines = pdf_engine.wrap_text(draw, highlight_note, f_note, inner_max_w)
                sample_n = draw.textbbox((0, 0), "ÁÉÍÓÚÇÃÕg", font=f_note)
                note_lh = int((sample_n[3] - sample_n[1]) * 1.24)
                total_h += int(18 * s * fit_k) + len(note_lines) * note_lh
            else:
                note_lines = []
                note_lh = 0

            if total_h <= avail_box_h or fit_k <= 0.42:
                break
            fit_k *= 0.88

        text_y = box_y0 + int(34 * s) + max(0, (avail_box_h - total_h) // 2)
        align_left = notice_text_align == "left"

        for is_bullet, wlines, block_h in wrapped_blocks:
            if text_y > box_y1 - int(40 * s):
                break
            if is_bullet:
                max_lw = max((draw.textbbox((0, 0), ln, font=f_body)[2] - draw.textbbox((0, 0), ln, font=f_body)[0]) for ln in wlines)
                pill_w = min(inner_max_w, max_lw + pill_pad_x * 2)
                if align_left:
                    px0 = box_left
                    px1 = box_left + pill_w
                else:
                    px0 = box_cx - pill_w // 2
                    px1 = box_cx + pill_w // 2
                draw.rounded_rectangle(
                    [px0, text_y, px1, text_y + block_h],
                    radius=max(6, int(18 * s * fit_k)),
                    fill=pill_fill,
                    outline=pill_outline,
                    width=max(2, int(3 * s)),
                )
                ly = text_y + pill_pad_y
                for ln in wlines:
                    bb = draw.textbbox((0, 0), ln, font=f_body)
                    lw = bb[2] - bb[0]
                    tx = int(px0 + pill_pad_x - bb[0]) if align_left else int(box_cx - lw / 2 - bb[0])
                    draw.text((tx, int(ly - bb[1])), ln, font=f_body, fill=colors["price"])
                    ly += line_h
            else:
                ly = text_y
                for ln in wlines:
                    bb = draw.textbbox((0, 0), ln, font=f_body)
                    lw = bb[2] - bb[0]
                    tx = int(box_left - bb[0]) if align_left else int(box_cx - lw / 2 - bb[0])
                    draw.text((tx, int(ly - bb[1])), ln, font=f_body, fill=colors["white"])
                    ly += line_h
            text_y += block_h + block_gap

        if note_lines and text_y < box_y1 - int(32 * s):
            text_y += int(14 * s * fit_k)
            for ln in note_lines:
                if text_y > box_y1 - int(22 * s):
                    break
                bb = draw.textbbox((0, 0), ln, font=f_note)
                lw = bb[2] - bb[0]
                tx = int(box_left - bb[0]) if align_left else int(box_cx - lw / 2 - bb[0])
                draw.text((tx, int(text_y - bb[1])), ln, font=f_note, fill=accent)
                text_y += note_lh

    else:
        # Layout "tabela": Tabela de parede limpa em 1 ou 2 colunas
        if headline:
            cur_y = _draw_centered_wrapped(draw, cx, cur_y, int(tw * 0.94), headline, fonts["headline_md"], colors["white"])
            cur_y += int(10 * s)
        if subheadline:
            cur_y = _draw_centered_wrapped(draw, cx, cur_y, int(tw * 0.90), subheadline, fonts["subheadline"], accent)
            cur_y += int(28 * s)

        pdf_engine.draw_section_card_shell(page, draw, tx0, cur_y, tx1, bot_limit, bg_card, colors["border"], accent, s)
        if items:
            cols = 2 if (is_landscape and len(items) > 6) else 1
            per_col = max(1, math.ceil(len(items) / float(cols)))
            c_gap = int(60 * s)
            c_w = (tw - int(84 * s) - c_gap * (cols - 1)) / float(cols)
            for c_i in range(cols):
                sub = items[c_i * per_col : (c_i + 1) * per_col]
                cx0 = tx0 + int(42 * s) + int(c_i * (c_w + c_gap))
                cx1 = int(cx0 + c_w)
                iy = cur_y + int(40 * s)
                for it in sub:
                    if iy > bot_limit - int(45 * s):
                        break
                    iy = _draw_banner_item(draw, cx0, cx1, iy, it, fonts, colors, s)
                    iy += int(16 * s * gap_ratio)

    out_dir = os.path.dirname(os.path.abspath(output_pdf_path))
    if out_dir and not os.path.exists(out_dir):
        os.makedirs(out_dir, exist_ok=True)
    page.save(output_pdf_path, "PDF", resolution=dpi)
    return output_pdf_path
