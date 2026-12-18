import json
import os


def get_default_banner_data(cardapio_data: dict | None = None) -> dict:
    meta = (cardapio_data or {}).get("meta", {})
    assets = (cardapio_data or {}).get("assets", {})
    return {
        "meta": {
            "brand_main": meta.get("brand_main", "ARENA"),
            "brand_accent": meta.get("brand_accent", "JUVENAL"),
            "brand_sub": meta.get("brand_sub", "Gastronomia & Esporte"),
            "delivery": meta.get("delivery", "(00) 9 0000-0000"),
            "instagram": meta.get("instagram", "@seuinstagram"),
            "wifi": meta.get("wifi", "Wi-Fi Clientes"),
        },
        "settings": {
            "preset": "BANNER_120x80",
            "width_mm": 1200,
            "height_mm": 800,
            "bleed_mm": 5,
            "show_crop_marks": True,
            "font_scale": 1.0,
            "line_gap": 7,
            "layout": "promo",
            "sign_color": "#3b82c4",
            "show_logo": True,
            "show_footer": True,
            "bg_primary": "#081526",
            "bg_card": "#0e2038",
            "accent_color": "#f59e0b",
            "price_color": "#ffffff",
        },
        "content": {
            "badge": "DESTAQUE DA ARENA",
            "headline": "COMBOS DA ARENA",
            "subheadline": "Lanche + Batata Frita + Refrigerante Gelado",
            "show_price_badge": True,
            "price_label": "A PARTIR DE",
            "price_value": "R$ 30,00",
            "body_text": "",
            "highlight_note": "",
            "sign_header": "AVISO",
            "sign_icon": "proibido_comer_beber",
            "footer_note": "PEÇA NO BALCÃO OU PELO DELIVERY",
        },
        "items": [
            {
                "name": "COMBO DOG SIMPLES",
                "price": "R$ 30,00",
                "desc": "Dog Duplo + Batata + Refrigerante Lata",
            },
            {
                "name": "COMBO X DOG BURGUER",
                "price": "R$ 34,00",
                "desc": "X Dog Burguer 160g + Batata + Refrigerante Lata",
            },
            {
                "name": "COMBO X DOG BACON",
                "price": "R$ 38,00",
                "desc": "X Dog Bacon 160g + Batata + Refrigerante Lata",
            },
            {
                "name": "COMBO DUO DOG SIMPLES",
                "price": "R$ 49,00",
                "desc": "2 Dogs + 2 Batatas + 1 Refrigerante 600ml",
            },
            {
                "name": "COMBO DUO X DOG BACON",
                "price": "R$ 65,00",
                "desc": "2 X Dog Bacon + 2 Batatas + 1 Refrigerante 600ml",
            },
        ],
        "assets": {
            "logo": assets.get("logo", ""),
        },
    }


HOME_HTML = r"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Arena Juvenal — Central de Criação (Cardápios & Banners)</title>
  <link href="https://fonts.googleapis.com/css2?family=Montserrat:wght@500;700;800;900&display=swap" rel="stylesheet">
  <style>
    *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      font-family: 'Montserrat', sans-serif;
      background: radial-gradient(circle at top, #102542 0%, #06101f 65%, #040a14 100%);
      color: #f8fafc;
      min-height: 100vh;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      padding: 32px 20px;
    }
    .hub-container {
      width: 100%;
      max-width: 980px;
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 36px;
    }
    .hub-header {
      text-align: center;
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 12px;
    }
    .hub-logo {
      width: 78px;
      height: 78px;
      object-fit: contain;
      border-radius: 50%;
      border: 2px solid rgba(255, 255, 255, 0.2);
      background: rgba(255, 255, 255, 0.04);
      padding: 6px;
      display: none;
    }
    .hub-pill {
      font-size: 11px;
      font-weight: 800;
      letter-spacing: 1.8px;
      text-transform: uppercase;
      color: #f59e0b;
      background: rgba(245, 158, 11, 0.12);
      border: 1px solid rgba(245, 158, 11, 0.35);
      padding: 5px 14px;
      border-radius: 999px;
    }
    .hub-title {
      font-size: 34px;
      font-weight: 900;
      letter-spacing: 1px;
      text-transform: uppercase;
    }
    .hub-title span { color: #f59e0b; }
    .hub-sub {
      font-size: 14px;
      color: #94a3b8;
      max-width: 580px;
      line-height: 1.5;
    }
    .hub-grid {
      width: 100%;
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 24px;
    }
    @media (max-width: 720px) {
      .hub-grid { grid-template-columns: 1fr; }
      .hub-title { font-size: 26px; }
    }
    .hub-card {
      position: relative;
      display: flex;
      flex-direction: column;
      gap: 16px;
      padding: 30px 28px;
      background: linear-gradient(160deg, rgba(16, 35, 62, 0.92), rgba(9, 20, 38, 0.96));
      border: 1px solid #1e3a5f;
      border-radius: 18px;
      text-decoration: none;
      color: inherit;
      transition: transform 0.2s ease, border-color 0.2s ease, box-shadow 0.2s ease;
      overflow: hidden;
    }
    .hub-card::before {
      content: "";
      position: absolute;
      top: 0; left: 0; right: 0;
      height: 4px;
      background: linear-gradient(90deg, #3b82f6, #60a5fa);
    }
    .hub-card.banner-card::before {
      background: linear-gradient(90deg, #f59e0b, #fbbf24);
    }
    .hub-card:hover {
      transform: translateY(-4px);
      border-color: #60a5fa;
      box-shadow: 0 20px 40px rgba(0, 0, 0, 0.45);
    }
    .hub-card.banner-card:hover {
      border-color: #f59e0b;
    }
    .card-icon {
      width: 56px;
      height: 56px;
      border-radius: 14px;
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 28px;
      background: rgba(59, 130, 246, 0.14);
      border: 1px solid rgba(59, 130, 246, 0.3);
    }
    .hub-card.banner-card .card-icon {
      background: rgba(245, 158, 11, 0.14);
      border-color: rgba(245, 158, 11, 0.35);
    }
    .card-title {
      font-size: 22px;
      font-weight: 900;
      letter-spacing: 0.4px;
    }
    .card-desc {
      font-size: 13px;
      color: #cbd5e1;
      line-height: 1.55;
      flex: 1;
    }
    .card-tags {
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
    }
    .card-tag {
      font-size: 10.5px;
      font-weight: 700;
      padding: 4px 10px;
      border-radius: 6px;
      background: rgba(255, 255, 255, 0.06);
      border: 1px solid rgba(255, 255, 255, 0.12);
      color: #e2e8f0;
    }
    .card-cta {
      display: inline-flex;
      align-items: center;
      justify-content: space-between;
      margin-top: 6px;
      padding: 12px 16px;
      border-radius: 10px;
      font-size: 13px;
      font-weight: 800;
      background: #2563eb;
      color: #ffffff;
    }
    .hub-card.banner-card .card-cta {
      background: #d97706;
    }
    .hub-footer {
      font-size: 12px;
      color: #64748b;
      text-align: center;
    }
  </style>
</head>
<body>
  <div class="hub-container">
    <header class="hub-header">
      <img id="hub-logo" class="hub-logo" alt="Arena Juvenal">
      <span class="hub-pill">Central de Criação Gráfica</span>
      <h1 class="hub-title">ARENA <span>JUVENAL</span></h1>
      <p class="hub-sub">Escolha qual estúdio deseja abrir para editar medidas, preços, visual e exportar o PDF pronto para gráfica.</p>
    </header>

    <main class="hub-grid">
      <a class="hub-card" href="/cardapio">
        <div class="card-icon">📋</div>
        <div class="card-title">Studio de Cardápios</div>
        <p class="card-desc">
          Editor completo do cardápio Frente e Verso (A3, A4 ou medida personalizada), com sincronização via Google Sheets, numeração automática e geração de PDF para gráfica.
        </p>
        <div class="card-tags">
          <span class="card-tag">Frente & Verso</span>
          <span class="card-tag">Google Sheets</span>
          <span class="card-tag">PDF p/ Gráfica</span>
        </div>
        <div class="card-cta">
          <span>Abrir Studio de Cardápios</span>
          <span>→</span>
        </div>
      </a>

      <a class="hub-card banner-card" href="/banner">
        <div class="card-icon">🖼️</div>
        <div class="card-title">Studio de Banners</div>
        <p class="card-desc">
          Crie banners de parede em grande formato (horizontal ou vertical), escolha o tamanho em centímetros, importe categorias do cardápio e exporte o PDF com sangria e marcas de corte.
        </p>
        <div class="card-tags">
          <span class="card-tag">Horizontal & Vertical</span>
          <span class="card-tag">Modelos Prontos</span>
          <span class="card-tag">Importa do Cardápio</span>
        </div>
        <div class="card-cta">
          <span>Abrir Studio de Banners</span>
          <span>→</span>
        </div>
      </a>
    </main>

    <footer class="hub-footer">
      Arena Juvenal • Studio Local de Cardápios & Banners
    </footer>
  </div>

  <script>
    (async function() {
      try {
        const res = await fetch('/api/data');
        if (!res.ok) return;
        const data = await res.json();
        const logo = data && data.assets && data.assets.logo;
        if (logo) {
          const img = document.getElementById('hub-logo');
          img.src = logo;
          img.style.display = 'block';
        }
      } catch (e) {}
    })();
  </script>
</body>
</html>
"""


BANNER_STUDIO_HTML = r"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Arena Juvenal — Studio de Banners</title>
  <link href="https://fonts.googleapis.com/css2?family=Montserrat:wght@400;500;600;700;800;900&display=swap" rel="stylesheet">
  <style>
    *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
    :root {
      --ui-bg: #0b1120;
      --ui-panel: #111827;
      --ui-border: #1f2937;
      --ui-accent: #f59e0b;
      --ui-text: #f8fafc;
      --ui-muted: #94a3b8;
    }
    body {
      font-family: 'Montserrat', sans-serif;
      background: var(--ui-bg);
      color: var(--ui-text);
      height: 100vh;
      overflow: hidden;
      display: flex;
      flex-direction: column;
    }

    /* TOPBAR */
    .app-topbar {
      height: 58px;
      background: #0f172a;
      border-bottom: 1px solid var(--ui-border);
      padding: 0 18px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      flex-shrink: 0;
      z-index: 20;
    }
    .app-brand {
      display: flex;
      align-items: center;
      gap: 12px;
    }
    .app-brand img {
      width: 34px;
      height: 34px;
      object-fit: contain;
      border-radius: 50%;
    }
    .app-brand-title {
      font-size: 14px;
      font-weight: 900;
      letter-spacing: 0.6px;
      color: #ffffff;
    }
    .app-brand-sub {
      font-size: 10.5px;
      color: var(--ui-muted);
      font-weight: 600;
    }
    .app-actions {
      display: flex;
      align-items: center;
      gap: 8px;
      flex-wrap: wrap;
    }
    .btn {
      font-family: inherit;
      font-size: 12px;
      font-weight: 700;
      padding: 8px 13px;
      border-radius: 7px;
      border: 1px solid #334155;
      background: #1e293b;
      color: #f8fafc;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      gap: 6px;
      text-decoration: none;
      transition: all 0.15s ease;
    }
    .btn:hover { background: #334155; border-color: #475569; }
    .btn-primary {
      background: #d97706;
      border-color: #f59e0b;
      color: #ffffff;
    }
    .btn-primary:hover { background: #b45309; }
    .btn-sm { padding: 5px 10px; font-size: 11px; }
    .btn-icon { padding: 4px 8px; font-size: 11px; }
    .btn-danger { background: #7f1d1d; border-color: #991b1b; }
    .btn-danger:hover { background: #991b1b; }

    /* WORKSPACE */
    .app-workspace {
      flex: 1;
      display: flex;
      min-height: 0;
      overflow: hidden;
    }
    .editor-sidebar {
      width: 420px;
      background: var(--ui-panel);
      border-right: 1px solid var(--ui-border);
      display: flex;
      flex-direction: column;
      flex-shrink: 0;
    }
    .editor-nav {
      display: flex;
      flex-wrap: wrap;
      gap: 5px;
      padding: 10px 12px;
      background: #0f172a;
      border-bottom: 1px solid var(--ui-border);
    }
    .nav-tab {
      font-family: inherit;
      font-size: 11px;
      font-weight: 700;
      padding: 6px 10px;
      border-radius: 6px;
      border: 1px solid transparent;
      background: #1e293b;
      color: #cbd5e1;
      cursor: pointer;
    }
    .nav-tab:hover { background: #334155; color: #ffffff; }
    .nav-tab.active {
      background: #d97706;
      color: #ffffff;
      border-color: #f59e0b;
    }
    .editor-body {
      flex: 1;
      overflow-y: auto;
      padding: 14px;
      display: flex;
      flex-direction: column;
      gap: 12px;
    }
    .editor-section-title {
      font-size: 12px;
      font-weight: 800;
      text-transform: uppercase;
      letter-spacing: 0.8px;
      color: #fbbf24;
      display: flex;
      align-items: center;
      justify-content: space-between;
      border-bottom: 1px solid #1e293b;
      padding-bottom: 6px;
    }
    .form-card {
      background: #172133;
      border: 1px solid #243249;
      border-radius: 10px;
      padding: 12px;
      display: flex;
      flex-direction: column;
      gap: 10px;
    }
    .form-row {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 10px;
    }
    .field-group {
      display: flex;
      flex-direction: column;
      gap: 4px;
    }
    .field-group label {
      font-size: 10.5px;
      font-weight: 700;
      color: #94a3b8;
      text-transform: uppercase;
      letter-spacing: 0.4px;
    }
    .field-input, .field-select {
      font-family: inherit;
      font-size: 12.5px;
      font-weight: 600;
      padding: 7px 10px;
      border-radius: 6px;
      border: 1px solid #334155;
      background: #0f172a;
      color: #f8fafc;
      width: 100%;
    }
    .field-input:focus, .field-select:focus {
      outline: none;
      border-color: #f59e0b;
    }
    .checkbox-row {
      display: flex;
      align-items: center;
      gap: 8px;
      font-size: 12px;
      font-weight: 600;
      color: #e2e8f0;
      cursor: pointer;
    }
    .item-editor-card {
      background: #172133;
      border: 1px solid #243249;
      border-radius: 8px;
      padding: 10px;
      display: flex;
      flex-direction: column;
      gap: 6px;
    }
    .item-editor-top {
      display: grid;
      grid-template-columns: 1fr 96px auto;
      gap: 6px;
      align-items: center;
    }
    .item-actions { display: flex; gap: 4px; }
    .template-grid {
      display: grid;
      grid-template-columns: 1fr;
      gap: 8px;
    }
    .template-btn {
      text-align: left;
      padding: 12px;
      border-radius: 9px;
      border: 1px solid #334155;
      background: #0f172a;
      color: #f8fafc;
      cursor: pointer;
      display: flex;
      flex-direction: column;
      gap: 4px;
    }
    .template-btn:hover { border-color: #f59e0b; background: #1e293b; }
    .template-btn.active { border-color: #f59e0b; background: rgba(245, 158, 11, 0.14); }
    .template-btn strong { font-size: 12.5px; color: #fbbf24; }
    .template-btn span { font-size: 11px; color: #cbd5e1; line-height: 1.4; }

    /* BIBLIOTECA DE BANNERS SALVOS (RODAPÉ DO MENU LATERAL) */
    .saved-library-panel {
      border-top: 2px solid #1e293b;
      background: #0d1526;
      padding: 10px 12px 12px;
      display: flex;
      flex-direction: column;
      gap: 8px;
      flex-shrink: 0;
      max-height: 235px;
    }
    .saved-library-header {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 6px;
    }
    .saved-library-title {
      font-size: 11.5px;
      font-weight: 800;
      text-transform: uppercase;
      letter-spacing: 0.6px;
      color: #fbbf24;
    }
    .saved-library-actions {
      display: flex;
      gap: 5px;
    }
    .saved-library-list {
      overflow-y: auto;
      display: flex;
      flex-direction: column;
      gap: 6px;
      padding-right: 2px;
    }
    .saved-banner-row {
      background: #162238;
      border: 1px solid #263957;
      border-radius: 8px;
      padding: 7px 9px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      transition: border-color 0.15s ease;
    }
    .saved-banner-row.active {
      border-color: #f59e0b;
      background: rgba(245, 158, 11, 0.12);
    }
    .saved-banner-info {
      min-width: 0;
      flex: 1;
      cursor: pointer;
    }
    .saved-banner-name {
      font-size: 11.5px;
      font-weight: 800;
      color: #f8fafc;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }
    .saved-banner-meta {
      font-size: 10px;
      color: #94a3b8;
      font-weight: 600;
    }
    .saved-banner-btns {
      display: flex;
      gap: 4px;
      flex-shrink: 0;
    }
    .saved-empty {
      font-size: 11px;
      color: #94a3b8;
      text-align: center;
      padding: 10px 6px;
      border: 1px dashed #334155;
      border-radius: 8px;
      line-height: 1.45;
    }

    /* PREVIEW STAGE */
    .preview-stage {
      flex: 1;
      background: #090e1a;
      display: flex;
      flex-direction: column;
      min-width: 0;
    }
    .preview-toolbar {
      height: 44px;
      background: #0f172a;
      border-bottom: 1px solid var(--ui-border);
      padding: 0 18px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      font-size: 12px;
      flex-shrink: 0;
    }
    .preview-toolbar-controls {
      display: flex;
      align-items: center;
      gap: 10px;
    }
    .badge-spec {
      background: rgba(245, 158, 11, 0.15);
      border: 1px solid rgba(245, 158, 11, 0.4);
      color: #fde68a;
      padding: 3px 10px;
      border-radius: 6px;
      font-weight: 700;
      font-size: 11.5px;
    }
    .preview-scroll {
      flex: 1;
      overflow: auto;
      padding: 28px;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: flex-start;
      gap: 12px;
    }
    .page-label {
      font-size: 12px;
      font-weight: 800;
      color: #94a3b8;
      text-transform: uppercase;
      letter-spacing: 0.8px;
    }
    .scale-container {
      position: relative;
      box-shadow: 0 24px 64px rgba(0, 0, 0, 0.65);
      overflow: hidden;
      flex-shrink: 0;
    }

    /* BANNER CANVAS (1200x800 base em 100% — escalado dinamicamente) */
    .banner-sheet {
      position: relative;
      transform-origin: top left;
      font-family: 'Montserrat', sans-serif;
      color: #ffffff;
      overflow: hidden;
    }
    .crop-mark {
      position: absolute;
      background: rgba(255, 255, 255, 0.85);
      z-index: 10;
      pointer-events: none;
    }
    .banner-trim-box {
      position: absolute;
      display: flex;
      flex-direction: column;
      padding: calc(28px * var(--s, 1)) calc(34px * var(--s, 1));
      gap: calc(16px * var(--s, 1));
    }
    .banner-frame {
      flex: 1;
      display: flex;
      flex-direction: column;
      gap: calc(16px * var(--s, 1));
      border: calc(2px * var(--s, 1)) solid rgba(71, 108, 155, 0.65);
      border-radius: calc(14px * var(--s, 1));
      padding: calc(22px * var(--s, 1)) calc(28px * var(--s, 1));
      min-height: 0;
    }
    .b-header {
      display: flex;
      align-items: center;
      justify-content: space-between;
      border-bottom: calc(3.5px * var(--s, 1)) solid var(--accent-color, #f59e0b);
      padding-bottom: calc(12px * var(--s, 1));
      flex-shrink: 0;
    }
    .b-brand {
      display: flex;
      align-items: center;
      gap: calc(14px * var(--s, 1));
    }
    .b-logo {
      width: calc(56px * var(--s, 1));
      height: calc(56px * var(--s, 1));
      object-fit: contain;
    }
    .b-brand-name {
      font-size: calc(32px * var(--s, 1));
      font-weight: 900;
      letter-spacing: calc(1px * var(--s, 1));
      text-transform: uppercase;
      line-height: 1;
    }
    .b-brand-name span { color: var(--accent-color, #f59e0b); }
    .b-badge {
      font-size: calc(16px * var(--s, 1) * var(--f-scale, 1));
      font-weight: 900;
      text-transform: uppercase;
      letter-spacing: calc(0.8px * var(--s, 1));
      padding: calc(8px * var(--s, 1)) calc(18px * var(--s, 1));
      border-radius: calc(8px * var(--s, 1));
      background: var(--accent-color, #f59e0b);
      color: #081526;
    }

    .b-hero {
      text-align: center;
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: calc(6px * var(--s, 1));
      flex-shrink: 0;
    }
    .b-headline {
      font-size: calc(62px * var(--s, 1) * var(--f-scale, 1));
      font-weight: 900;
      text-transform: uppercase;
      line-height: 1.04;
      letter-spacing: calc(1px * var(--s, 1));
    }
    .b-headline.md { font-size: calc(46px * var(--s, 1) * var(--f-scale, 1)); }
    .b-subheadline {
      font-size: calc(22px * var(--s, 1) * var(--f-scale, 1));
      font-weight: 700;
      color: var(--accent-color, #f59e0b);
      line-height: 1.25;
    }

    .b-body {
      flex: 1;
      display: flex;
      gap: calc(22px * var(--s, 1));
      min-height: 0;
    }
    .b-body.vertical { flex-direction: column; }

    .b-card {
      background: var(--bg-card, #0e2038);
      border: calc(1.5px * var(--s, 1)) solid rgba(71, 108, 155, 0.7);
      border-top: calc(4px * var(--s, 1)) solid var(--accent-color, #f59e0b);
      border-radius: calc(12px * var(--s, 1));
      padding: calc(18px * var(--s, 1)) calc(24px * var(--s, 1));
      min-height: 0;
    }
    .b-price-box {
      flex: 0 0 36%;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      text-align: center;
      gap: calc(8px * var(--s, 1));
      border-color: var(--accent-color, #f59e0b);
    }
    .b-body.vertical .b-price-box {
      flex: 0 0 auto;
      padding: calc(18px * var(--s, 1)) calc(24px * var(--s, 1));
    }
    .b-price-label {
      font-size: calc(15px * var(--s, 1) * var(--f-scale, 1));
      font-weight: 800;
      text-transform: uppercase;
      letter-spacing: calc(1px * var(--s, 1));
      color: #cbd5e1;
    }
    .b-price-value {
      font-size: calc(64px * var(--s, 1) * var(--f-scale, 1));
      font-weight: 900;
      color: var(--accent-color, #f59e0b);
      line-height: 1;
    }

    .b-items-box {
      flex: 1;
      display: flex;
      flex-direction: column;
      justify-content: center;
      overflow: hidden;
    }
    .b-items-grid {
      display: grid;
      grid-template-columns: 1fr;
      column-gap: calc(32px * var(--s, 1));
      row-gap: calc(var(--line-gap, 7) * 1.7px * var(--s, 1));
    }
    .b-items-grid.cols-2 { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    .b-item {
      display: flex;
      flex-direction: column;
      gap: calc(3px * var(--s, 1));
    }
    .b-item-row {
      display: flex;
      align-items: baseline;
      gap: calc(8px * var(--s, 1));
    }
    .b-item-name {
      font-size: calc(21px * var(--s, 1) * var(--f-scale, 1));
      font-weight: 800;
      text-transform: uppercase;
      color: #ffffff;
    }
    .b-item-dots {
      flex: 1;
      border-bottom: calc(2px * var(--s, 1)) dotted rgba(148, 163, 184, 0.45);
      margin-bottom: calc(4px * var(--s, 1));
      min-width: calc(12px * var(--s, 1));
    }
    .b-item-price {
      font-size: calc(22px * var(--s, 1) * var(--f-scale, 1));
      font-weight: 900;
      color: var(--price-color, #ffffff);
      white-space: nowrap;
    }
    .b-item-desc {
      font-size: calc(13.5px * var(--s, 1) * var(--f-scale, 1));
      color: #cbd5e1;
      font-weight: 500;
    }

    .b-cards-grid {
      flex: 1;
      display: grid;
      gap: calc(var(--line-gap, 7) * 2.2px * var(--s, 1));
      align-content: stretch;
    }
    .b-big-card {
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      text-align: center;
      gap: calc(10px * var(--s, 1));
    }
    .b-big-card-title {
      font-size: calc(22px * var(--s, 1) * var(--f-scale, 1));
      font-weight: 900;
      text-transform: uppercase;
    }
    .b-big-card-price {
      font-size: calc(44px * var(--s, 1) * var(--f-scale, 1));
      font-weight: 900;
      color: var(--accent-color, #f59e0b);
      line-height: 1;
    }
    .b-big-card-desc {
      font-size: calc(13px * var(--s, 1) * var(--f-scale, 1));
      color: #cbd5e1;
    }

    .b-notice-wrap {
      flex: 1;
      min-height: 0;
      display: flex;
      align-items: stretch;
      gap: calc(20px * var(--s, 1));
    }
    .b-notice-wrap.icon-right { flex-direction: row; }
    .b-notice-wrap.icon-left { flex-direction: row-reverse; }
    .b-notice-wrap.icon-top { flex-direction: column-reverse; }
    .b-notice-icon-card {
      flex: 0 0 32%;
      background: #ffffff;
      border: calc(2.5px * var(--s, 1)) solid var(--accent-color, #f59e0b);
      border-radius: calc(16px * var(--s, 1));
      padding: calc(18px * var(--s, 1));
      display: flex;
      align-items: center;
      justify-content: center;
      min-height: 0;
    }
    .b-notice-wrap.icon-top .b-notice-icon-card {
      flex: 0 0 36%;
      width: 100%;
    }
    .b-notice-icon-card svg, .b-notice-icon-card img {
      width: calc(220px * var(--s, 1));
      height: calc(220px * var(--s, 1));
      max-width: 100%;
      max-height: 100%;
      object-fit: contain;
    }
    .b-notice-box {
      flex: 1;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      text-align: center;
      gap: calc(var(--line-gap, 7) * 2px * var(--s, 1));
      border-color: var(--accent-color, #f59e0b);
      padding: calc(24px * var(--s, 1)) calc(36px * var(--s, 1));
    }
    .b-notice-box.align-left {
      align-items: flex-start;
      text-align: left;
    }
    .b-notice-line {
      font-size: calc(30px * var(--s, 1) * var(--f-scale, 1));
      font-weight: 900;
      text-transform: uppercase;
      color: #ffffff;
      line-height: 1.25;
    }
    .b-notice-line.bullet {
      color: var(--price-color, #ffffff);
      background: rgba(255, 255, 255, 0.07);
      border: calc(1.5px * var(--s, 1)) solid rgba(255, 255, 255, 0.22);
      padding: calc(10px * var(--s, 1)) calc(28px * var(--s, 1));
      border-radius: calc(10px * var(--s, 1));
    }
    .b-notice-highlight {
      margin-top: calc(8px * var(--s, 1));
      font-size: calc(22px * var(--s, 1) * var(--f-scale, 1));
      font-weight: 900;
      text-transform: uppercase;
      color: var(--accent-color, #f59e0b);
      line-height: 1.25;
    }

    .b-footer {
      display: flex;
      align-items: center;
      justify-content: space-between;
      flex-wrap: wrap;
      gap: calc(12px * var(--s, 1));
      padding: calc(12px * var(--s, 1)) calc(20px * var(--s, 1));
      flex-shrink: 0;
    }
    .b-footer-item {
      font-size: calc(15px * var(--s, 1));
      font-weight: 800;
      text-transform: uppercase;
      display: flex;
      gap: calc(6px * var(--s, 1));
    }
    .b-footer-lbl { color: #94a3b8; }
    .b-footer-val { color: var(--price-color, #ffffff); }
    .b-footer-note { color: var(--accent-color, #f59e0b); }

    /* ============================================================
       LAYOUT PLACA DE SINALIZAÇÃO (ESTILO AVISO CLÁSSICO)
       ============================================================ */
    .placa-wrap { width: 100%; height: 100%; padding: calc(28px * var(--s)); box-sizing: border-box; }
    .placa-border {
      width: 100%; height: 100%;
      border: calc(10px * var(--s)) solid var(--sign-color, #3b82c4);
      border-radius: calc(32px * var(--s));
      padding: calc(26px * var(--s));
      display: flex; flex-direction: column; justify-content: space-between;
      box-sizing: border-box;
    }
    .placa-header {
      background: var(--sign-color, #3b82c4);
      color: var(--sign-header-fg, #ffffff);
      border-radius: calc(22px * var(--s));
      padding: calc(14px * var(--s)) calc(24px * var(--s));
      font-weight: 900;
      font-size: clamp(22px, calc(64px * var(--s)), 76px);
      line-height: 1.05;
      text-align: center;
      text-transform: uppercase;
      letter-spacing: 0.03em;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
      flex-shrink: 0;
    }
    .placa-body {
      flex: 1; display: flex; align-items: center; justify-content: center;
      gap: calc(24px * var(--s)); padding: calc(16px * var(--s)) 0; min-height: 0;
    }
    .placa-body.pos-right { flex-direction: row; }
    .placa-body.pos-left { flex-direction: row-reverse; }
    .placa-body.pos-top { flex-direction: column-reverse; }
    .placa-text-col {
      flex: 1; display: flex; flex-direction: column; justify-content: center;
      gap: calc(14px * var(--s)); min-width: 0;
    }
    .placa-msg {
      font-weight: 900;
      font-size: calc(56px * var(--s) * var(--f-scale, 1));
      line-height: calc(1.04 + (var(--line-gap, 7) * 0.015));
      text-transform: uppercase;
      white-space: pre-line;
      word-break: break-word;
    }
    .placa-sub {
      font-weight: 700;
      font-size: calc(24px * var(--s) * var(--f-scale, 1));
      line-height: 1.25;
      text-transform: uppercase;
      opacity: 0.85;
    }
    .placa-icon-col {
      flex: 0 0 42%; display: flex; align-items: center; justify-content: center;
      max-height: 100%;
    }
    .placa-body.pos-top .placa-icon-col { flex: 0 0 40%; width: 100%; }
    .placa-icon-col svg, .placa-icon-col img {
      width: calc(290px * var(--s) * var(--icon-scale, 1));
      height: calc(290px * var(--s) * var(--icon-scale, 1));
      max-width: 100%; max-height: 100%; object-fit: contain;
    }
    .placa-footer-brand {
      text-align: center; font-weight: 800;
      font-size: calc(18px * var(--s));
      letter-spacing: 0.12em; opacity: 0.6; text-transform: uppercase;
    }
    .swatch-row {
      display: flex;
      gap: 6px;
      flex-wrap: wrap;
    }
    .swatch-btn {
      width: 28px;
      height: 28px;
      border-radius: 6px;
      border: 2px solid rgba(255,255,255,0.25);
      cursor: pointer;
    }
    .swatch-btn.active {
      border-color: #ffffff;
      box-shadow: 0 0 0 2px #f59e0b;
    }

    .toast-msg {
      position: fixed;
      bottom: 20px;
      right: 24px;
      background: #0f172a;
      border: 1px solid #f59e0b;
      color: #ffffff;
      padding: 12px 18px;
      border-radius: 10px;
      font-size: 13px;
      font-weight: 700;
      box-shadow: 0 12px 30px rgba(0,0,0,0.45);
      opacity: 0;
      pointer-events: none;
      transform: translateY(12px);
      transition: all 0.25s ease;
      z-index: 999;
    }
    .toast-msg.show { opacity: 1; transform: translateY(0); }

    .pdf-modal-backdrop {
      position: fixed;
      inset: 0;
      background: rgba(2, 6, 23, 0.85);
      backdrop-filter: blur(4px);
      z-index: 10000;
      display: none;
      align-items: center;
      justify-content: center;
      padding: 18px;
    }
    .pdf-modal-backdrop.open { display: flex; }
    .pdf-modal {
      width: min(1320px, 96vw);
      height: 92vh;
      background: #0f172a;
      border: 1px solid #334155;
      border-radius: 12px;
      display: flex;
      flex-direction: column;
      overflow: hidden;
      box-shadow: 0 25px 60px rgba(0,0,0,0.65);
    }
    .pdf-modal-header {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      padding: 12px 18px;
      background: #090e1a;
      border-bottom: 1px solid #1e293b;
      flex-shrink: 0;
    }
    .pdf-modal-title {
      font-size: 14px;
      font-weight: 800;
      color: #f8fafc;
      display: flex;
      align-items: center;
      gap: 8px;
    }
    .pdf-modal-sub {
      font-size: 11px;
      color: #94a3b8;
      font-weight: 500;
    }
    .pdf-modal-actions {
      display: flex;
      align-items: center;
      gap: 8px;
    }
    .pdf-modal-body {
      flex: 1;
      background: #1e293b;
      position: relative;
      display: flex;
      align-items: center;
      justify-content: center;
    }
    .pdf-modal-frame {
      width: 100%;
      height: 100%;
      border: none;
      background: #334155;
    }
    .pdf-modal-loading {
      position: absolute;
      inset: 0;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      gap: 10px;
      color: #e2e8f0;
      font-size: 14px;
      font-weight: 700;
      background: rgba(15, 23, 42, 0.9);
    }
  </style>
</head>
<body>

  <!-- BARRA SUPERIOR -->
  <div class="app-topbar">
    <div class="app-brand">
      <a class="btn btn-sm" href="/" title="Voltar para a tela inicial">← Início</a>
      <img id="topbar-logo" src="" alt="Arena Juvenal" style="display:none;">
      <div>
        <div class="app-brand-title">ARENA JUVENAL — STUDIO DE BANNERS</div>
        <div class="app-brand-sub">Criação de Banners de Parede & PDF para Gráfica (Qualquer Medida)</div>
      </div>
    </div>
    <div class="app-actions">
      <a class="btn" href="/cardapio" title="Ir para o Studio de Cardápios">📋 Ir p/ Cardápio</a>
      <button class="btn" onclick="exportJSON()">💾 Backup (.json)</button>
      <label class="btn" style="cursor:pointer;">
        📂 Importar JSON
        <input type="file" accept=".json" style="display:none" onchange="importJSON(event)">
      </label>
      <button class="btn" onclick="saveToServer()">✔️ Salvar Banner</button>
      <button class="btn" onclick="previewBannerPDF()" style="border-color:#38bdf8;color:#7dd3fc;" title="Visualizar como o PDF ficará antes de baixar">👁️ Visualizar PDF</button>
      <button class="btn btn-primary" onclick="generateBannerPDF()">🖨️ Gerar PDF para Gráfica</button>
    </div>
  </div>

  <div class="app-workspace">
    <!-- SIDEBAR -->
    <aside class="editor-sidebar">
      <div class="editor-nav">
        <button class="nav-tab active" onclick="switchTab('format')">📐 Formato & Gráfica</button>
        <button class="nav-tab" onclick="switchTab('templates')">🖼️ Modelos & Importar</button>
        <button class="nav-tab" onclick="switchTab('content')">✏️ Conteúdo & Itens</button>
        <button class="nav-tab" onclick="switchTab('style')">🎨 Visual & Marca</button>
      </div>
      <div class="editor-body" id="editor-content"></div>

      <!-- BIBLIOTECA DE BANNERS PRONTOS (MENU INFERIOR) -->
      <div class="saved-library-panel">
        <div class="saved-library-header">
          <span class="saved-library-title" id="saved-library-title">📚 Banners Salvos (0)</span>
          <div class="saved-library-actions">
            <button class="btn btn-sm" id="btn-update-saved" style="display:none;border-color:#22c55e;color:#4ade80;" onclick="updateActiveLibraryBanner()" title="Atualizar este banner salvo">💾 Atualizar</button>
            <button class="btn btn-sm btn-primary" onclick="saveNewToLibrary()" title="Salvar o banner atual como um novo modelo pronto">➕ Salvar Novo</button>
          </div>
        </div>
        <div class="saved-library-list" id="saved-library-list"></div>
      </div>
    </aside>

    <!-- PREVIEW -->
    <main class="preview-stage">
      <div class="preview-toolbar">
        <div class="preview-toolbar-controls">
          <span>Medida Final p/ Gráfica:</span>
          <span class="badge-spec" id="spec-badge">120 × 80 cm (1200×800mm + 5mm sangria)</span>
        </div>
        <div class="preview-toolbar-controls">
          <label>Zoom:</label>
          <input type="range" id="zoom-slider" min="0.25" max="1.2" step="0.05" value="0.65" oninput="updateZoom(this.value)">
          <span id="zoom-label">65%</span>
        </div>
      </div>

      <div class="preview-scroll">
        <div class="page-label" id="banner-orientation-label">Banner de Parede — Visualização ao Vivo</div>
        <div class="scale-container" id="scale-banner">
          <div class="banner-sheet" id="sheet-banner"></div>
        </div>
      </div>
    </main>
  </div>

  <div class="toast-msg" id="toast"></div>

  <!-- MODAL DE PRÉ-VISUALIZAÇÃO DO PDF -->
  <div class="pdf-modal-backdrop" id="pdf-preview-modal" onclick="if(event.target===this) closePdfPreviewModal()">
    <div class="pdf-modal">
      <div class="pdf-modal-header">
        <div>
          <div class="pdf-modal-title">👁️ Pré-visualização do PDF — Banner</div>
          <div class="pdf-modal-sub" id="pdf-modal-subtitle">Verifique o layout, sangria e textos antes de baixar o arquivo final.</div>
        </div>
        <div class="pdf-modal-actions">
          <button class="btn" id="btn-pdf-newtab" onclick="openPreviewedPdfNewTab()" title="Abrir PDF em uma nova aba">↗️ Nova Aba</button>
          <button class="btn btn-primary" id="btn-pdf-download" onclick="downloadPreviewedPdf()" title="Baixar este PDF">⬇️ Baixar PDF</button>
          <button class="btn" onclick="closePdfPreviewModal()" title="Fechar visualização (ESC)">✕ Fechar</button>
        </div>
      </div>
      <div class="pdf-modal-body">
        <div class="pdf-modal-loading" id="pdf-modal-loading">⏳ Renderizando PDF de alta resolução para visualização...</div>
        <iframe class="pdf-modal-frame" id="pdf-modal-frame" title="Pré-visualização do PDF do Banner"></iframe>
      </div>
    </div>
  </div>

  <script>
    let STATE = __INITIAL_BANNER_DATA__;
    let SAVED_BANNERS = [];
    let activeSavedId = null;
    let currentTab = 'format';
    let currentZoom = 0.65;

    function showToast(msg) {
      const el = document.getElementById('toast');
      el.textContent = msg;
      el.classList.add('show');
      clearTimeout(el._timer);
      el._timer = setTimeout(() => el.classList.remove('show'), 3200);
    }

    async function init() {
      try {
        const res = await fetch('/api/banner/data');
        if (res.ok) {
          STATE = await res.json();
        }
      } catch (e) {}

      await loadLibrary();

      if (STATE.assets && STATE.assets.logo) {
        const logoImg = document.getElementById('topbar-logo');
        logoImg.src = STATE.assets.logo;
        logoImg.style.display = 'block';
      }
      renderSidebar();
      renderPreview();
    }

    async function loadLibrary() {
      try {
        const res = await fetch('/api/banner/library');
        if (res.ok) {
          const body = await res.json();
          SAVED_BANNERS = body.items || [];
        }
      } catch (e) {
        SAVED_BANNERS = [];
      }
      renderLibrary();
    }

    function renderLibrary() {
      const titleEl = document.getElementById('saved-library-title');
      const listEl = document.getElementById('saved-library-list');
      const btnUpd = document.getElementById('btn-update-saved');
      if (!titleEl || !listEl) return;

      titleEl.textContent = `📚 Banners Salvos (${SAVED_BANNERS.length})`;
      if (btnUpd) {
        btnUpd.style.display = activeSavedId ? 'inline-flex' : 'none';
      }

      if (SAVED_BANNERS.length === 0) {
        listEl.innerHTML = `<div class="saved-empty">Nenhum banner salvo ainda.<br>Clique em <b>➕ Salvar Novo</b> para guardar seus banners prontos sem perder nenhum!</div>`;
        return;
      }

      listEl.innerHTML = SAVED_BANNERS.map(item => `
        <div class="saved-banner-row ${item.id === activeSavedId ? 'active' : ''}">
          <div class="saved-banner-info" onclick="openSavedBanner('${item.id}')" title="Clique para abrir este banner">
            <div class="saved-banner-name">${item.title || 'Banner'}</div>
            <div class="saved-banner-meta">${item.size_label || ''} • ${item.updated_at || ''}</div>
          </div>
          <div class="saved-banner-btns">
            <button class="btn btn-icon" onclick="openSavedBanner('${item.id}')" title="Abrir banner">📂</button>
            <button class="btn btn-icon" onclick="duplicateSavedBanner('${item.id}')" title="Duplicar banner">📄</button>
            <button class="btn btn-icon btn-danger" onclick="deleteSavedBanner('${item.id}')" title="Remover da biblioteca">✕</button>
          </div>
        </div>
      `).join('');
    }

    async function saveNewToLibrary() {
      const defaultName = (STATE.content && STATE.content.headline) ? STATE.content.headline : 'Banner Arena Juvenal';
      const title = prompt('Nome para salvar este banner pronto:', defaultName);
      if (title === null) return;
      const cleanTitle = title.trim() || defaultName;
      try {
        const res = await fetch('/api/banner/library', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ title: cleanTitle, data: STATE })
        });
        if (res.ok) {
          const body = await res.json();
          SAVED_BANNERS = body.items || [];
          activeSavedId = body.saved ? body.saved.id : null;
          renderLibrary();
          showToast(`📚 Banner "${cleanTitle}" salvo na biblioteca!`);
        } else {
          showToast('❌ Erro ao salvar na biblioteca.');
        }
      } catch (e) {
        showToast('❌ Falha de conexão ao salvar banner.');
      }
    }

    async function updateActiveLibraryBanner() {
      if (!activeSavedId) return saveNewToLibrary();
      const existing = SAVED_BANNERS.find(b => b.id === activeSavedId);
      const title = existing ? existing.title : ((STATE.content && STATE.content.headline) || 'Banner');
      try {
        const res = await fetch('/api/banner/library', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ id: activeSavedId, title, data: STATE })
        });
        if (res.ok) {
          const body = await res.json();
          SAVED_BANNERS = body.items || [];
          renderLibrary();
          showToast(`💾 Banner "${title}" atualizado!`);
        }
      } catch (e) {
        showToast('❌ Falha ao atualizar banner.');
      }
    }

    function openSavedBanner(id) {
      const found = SAVED_BANNERS.find(b => b.id === id);
      if (!found || !found.data) return;
      STATE = JSON.parse(JSON.stringify(found.data));
      activeSavedId = found.id;
      renderSidebar();
      renderPreview();
      renderLibrary();
      persistLocal();
      showToast(`📂 Banner "${found.title}" carregado!`);
    }

    async function duplicateSavedBanner(id) {
      const found = SAVED_BANNERS.find(b => b.id === id);
      if (!found || !found.data) return;
      const copyTitle = `${found.title} (Cópia)`;
      try {
        const res = await fetch('/api/banner/library', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ title: copyTitle, data: found.data })
        });
        if (res.ok) {
          const body = await res.json();
          SAVED_BANNERS = body.items || [];
          activeSavedId = body.saved ? body.saved.id : activeSavedId;
          renderLibrary();
          showToast(`📄 Cópia "${copyTitle}" criada!`);
        }
      } catch (e) {
        showToast('❌ Falha ao duplicar banner.');
      }
    }

    async function deleteSavedBanner(id) {
      const found = SAVED_BANNERS.find(b => b.id === id);
      if (!found) return;
      if (!confirm(`Remover o banner "${found.title}" da biblioteca?`)) return;
      try {
        const res = await fetch(`/api/banner/library/${encodeURIComponent(id)}`, { method: 'DELETE' });
        if (res.ok) {
          const body = await res.json();
          SAVED_BANNERS = body.items || [];
          if (activeSavedId === id) activeSavedId = null;
          renderLibrary();
          showToast(`🗑️ Banner "${found.title}" removido.`);
        }
      } catch (e) {
        showToast('❌ Falha ao remover banner.');
      }
    }

    function persistLocal() {
      try {
        localStorage.setItem('arena_juvenal_banner_v1', JSON.stringify(STATE));
      } catch (e) {}
    }

    async function saveToServer() {
      persistLocal();
      try {
        const res = await fetch('/api/banner/data', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(STATE)
        });
        if (res.ok) {
          showToast('✔️ Banner salvo com sucesso!');
        } else {
          showToast('⚠️ Erro ao salvar no servidor.');
        }
      } catch (e) {
        showToast('⚠️ Servidor offline — salvo localmente.');
      }
    }

    let currentPreviewPdfUrl = null;
    let currentPreviewPdfFilename = 'Banner_Arena_Juvenal_Grafica.pdf';

    function closePdfPreviewModal() {
      const modal = document.getElementById('pdf-preview-modal');
      const frame = document.getElementById('pdf-modal-frame');
      if (modal) modal.classList.remove('open');
      if (frame) frame.src = 'about:blank';
      if (currentPreviewPdfUrl) {
        URL.revokeObjectURL(currentPreviewPdfUrl);
        currentPreviewPdfUrl = null;
      }
    }

    function openPreviewedPdfNewTab() {
      if (currentPreviewPdfUrl) {
        window.open(currentPreviewPdfUrl, '_blank');
      }
    }

    function downloadPreviewedPdf() {
      if (!currentPreviewPdfUrl) return;
      const a = document.createElement('a');
      a.href = currentPreviewPdfUrl;
      a.download = currentPreviewPdfFilename;
      a.click();
      showToast('🖨️ PDF do Banner baixado com sucesso!');
    }

    document.addEventListener('keydown', (e) => {
      if (e.key === 'Escape') {
        const modal = document.getElementById('pdf-preview-modal');
        if (modal && modal.classList.contains('open')) {
          closePdfPreviewModal();
        }
      }
    });

    async function previewBannerPDF() {
      const modal = document.getElementById('pdf-preview-modal');
      const frame = document.getElementById('pdf-modal-frame');
      const loading = document.getElementById('pdf-modal-loading');
      const subtitle = document.getElementById('pdf-modal-subtitle');
      const s = STATE.settings;
      const wCm = Math.round(s.width_mm / 10);
      const hCm = Math.round(s.height_mm / 10);
      currentPreviewPdfFilename = `Banner_Arena_Juvenal_${wCm}x${hCm}cm_Grafica.pdf`;

      if (subtitle) {
        subtitle.textContent = `${wCm}×${hCm} cm (${s.width_mm}×${s.height_mm}mm) — Conferência fiel do PDF antes da exportação.`;
      }
      if (currentPreviewPdfUrl) {
        URL.revokeObjectURL(currentPreviewPdfUrl);
        currentPreviewPdfUrl = null;
      }
      if (frame) frame.src = 'about:blank';
      if (loading) loading.style.display = 'flex';
      if (modal) modal.classList.add('open');

      try {
        const res = await fetch('/api/banner/preview-pdf', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(STATE)
        });
        if (res.ok) {
          const blob = await res.blob();
          currentPreviewPdfUrl = URL.createObjectURL(blob);
          if (frame) frame.src = currentPreviewPdfUrl;
          if (loading) loading.style.display = 'none';
          return;
        }
        const err = await res.json().catch(() => ({}));
        closePdfPreviewModal();
        showToast('❌ Erro ao visualizar PDF: ' + (err.error || res.status));
      } catch (e) {
        closePdfPreviewModal();
        showToast('❌ Falha de conexão ao gerar visualização do PDF.');
      }
    }

    async function generateBannerPDF() {
      showToast('⏳ Gerando PDF de alta resolução para gráfica...');
      try {
        const res = await fetch('/api/banner/export-pdf', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(STATE)
        });
        if (res.ok) {
          const blob = await res.blob();
          const url = URL.createObjectURL(blob);
          const a = document.createElement('a');
          const s = STATE.settings;
          a.href = url;
          a.download = `Banner_Arena_Juvenal_${Math.round(s.width_mm/10)}x${Math.round(s.height_mm/10)}cm_Grafica.pdf`;
          a.click();
          URL.revokeObjectURL(url);
          showToast('🖨️ PDF do Banner pronto! Download iniciado.');
        } else {
          const err = await res.json().catch(() => ({}));
          showToast('❌ Erro ao gerar PDF: ' + (err.error || res.status));
        }
      } catch (e) {
        showToast('❌ Falha de conexão ao gerar PDF.');
      }
    }

    function exportJSON() {
      const blob = new Blob([JSON.stringify(STATE, null, 2)], { type: 'application/json' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = 'banner_arena_juvenal_backup.json';
      a.click();
      URL.revokeObjectURL(url);
      showToast('💾 Backup do banner baixado!');
    }

    function importJSON(event) {
      const file = event.target.files[0];
      if (!file) return;
      const reader = new FileReader();
      reader.onload = (e) => {
        try {
          STATE = JSON.parse(e.target.result);
          renderSidebar();
          renderPreview();
          saveToServer();
          showToast('📂 Backup do banner importado!');
        } catch (err) {
          showToast('❌ Arquivo JSON inválido.');
        }
      };
      reader.readAsText(file);
    }

    function switchTab(tab) {
      currentTab = tab;
      document.querySelectorAll('.nav-tab').forEach(btn => {
        btn.classList.toggle('active', (btn.getAttribute('onclick') || '').includes(`'${tab}'`));
      });
      renderSidebar();
    }

    function updateZoom(val) {
      currentZoom = parseFloat(val);
      document.getElementById('zoom-label').textContent = Math.round(currentZoom * 100) + '%';
      applyScale();
    }

    function applyPreset(preset) {
      const s = STATE.settings;
      s.preset = preset;
      const map = {
        A3: [420, 297, 3],
        A4: [297, 210, 3],
        BANNER: [1790, 1100, 5],
        TV: [508, 286, 0],
        PLACA_30x20: [300, 200, 3],
        PLACA_40x30: [400, 300, 3],
        PLACA_A4: [297, 210, 3],
        BANNER_179x110: [1790, 1100, 5],
        BANNER_120x80: [1200, 800, 5],
        BANNER_200x100: [2000, 1000, 5],
        BANNER_80x120: [800, 1200, 5],
        BANNER_100x150: [1000, 1500, 5],
        BANNER_60x90: [600, 900, 3],
      };
      if (map[preset]) {
        s.width_mm = map[preset][0];
        s.height_mm = map[preset][1];
        s.bleed_mm = map[preset][2];
        if (preset === 'TV') {
          s.show_crop_marks = false;
        }
      }
      renderSidebar();
      renderPreview();
      persistLocal();
    }

    function swapOrientation() {
      const s = STATE.settings;
      const tmp = s.width_mm;
      s.width_mm = s.height_mm;
      s.height_mm = tmp;
      s.preset = 'CUSTOM';
      renderSidebar();
      renderPreview();
      persistLocal();
    }

    function applyTheme(theme) {
      const s = STATE.settings;
      if (theme === 'navy_gold') {
        s.bg_primary = '#081526'; s.bg_card = '#0e2038'; s.accent_color = '#f59e0b'; s.price_color = '#ffffff';
      } else if (theme === 'navy_white') {
        s.bg_primary = '#081526'; s.bg_card = '#0e2038'; s.accent_color = '#ffffff'; s.price_color = '#ffffff';
      } else if (theme === 'dark_gold') {
        s.bg_primary = '#0f0f12'; s.bg_card = '#1a1a22'; s.accent_color = '#fbbf24'; s.price_color = '#fde68a';
      } else if (theme === 'arena_green') {
        s.bg_primary = '#062019'; s.bg_card = '#0b3328'; s.accent_color = '#22c55e'; s.price_color = '#ffffff';
      } else if (theme === 'fire_red') {
        s.bg_primary = '#22090d'; s.bg_card = '#360e15'; s.accent_color = '#ef4444'; s.price_color = '#fde047';
      }
      renderSidebar();
      renderPreview();
      persistLocal();
    }

    function backupAndSwapLayoutTexts(prevLayout, nextLayout) {
      const isCommercial = (l) => ['promo', 'tabela', 'almoco'].includes(l);
      const isNotice = (l) => ['aviso', 'placa'].includes(l);
      if (isCommercial(prevLayout) && isNotice(nextLayout)) {
        STATE._promo_backup = {
          badge: STATE.content.badge || '',
          headline: STATE.content.headline || '',
          subheadline: STATE.content.subheadline || '',
          footer_note: STATE.content.footer_note || '',
        };
        if (STATE._aviso_backup) {
          STATE.content.badge = STATE._aviso_backup.badge;
          STATE.content.headline = STATE._aviso_backup.headline;
          STATE.content.subheadline = STATE._aviso_backup.subheadline;
          STATE.content.footer_note = STATE._aviso_backup.footer_note;
        }
      } else if (isNotice(prevLayout) && isCommercial(nextLayout)) {
        STATE._aviso_backup = {
          badge: STATE.content.badge || '',
          headline: STATE.content.headline || '',
          subheadline: STATE.content.subheadline || '',
          footer_note: STATE.content.footer_note || '',
        };
        if (STATE._promo_backup) {
          STATE.content.badge = STATE._promo_backup.badge;
          STATE.content.headline = STATE._promo_backup.headline;
          STATE.content.subheadline = STATE._promo_backup.subheadline;
          STATE.content.footer_note = STATE._promo_backup.footer_note;
        }
      }
    }

    function setLayout(layout) {
      const prevLayout = STATE.settings.layout || 'promo';
      backupAndSwapLayoutTexts(prevLayout, layout);
      STATE.settings.layout = layout;
      if (layout === 'aviso' && !(STATE.content.body_text || '').trim()) {
        STATE.content.badge = 'AVISO IMPORTANTE';
        STATE.content.headline = 'PROIBIDO CONSUMIR MARMITA NO LOCAL';
        STATE.content.subheadline = 'Para consumo em nossas mesas, servimos exclusivamente:';
        STATE.content.body_text = '• Buffet Livre\n• Lanches e Porções\n• Bebidas em Geral';
        STATE.content.highlight_note = 'Marmitas são exclusivas para retirada ou delivery. Agradecemos a compreensão!';
        if (!STATE.content.sign_icon) STATE.content.sign_icon = 'proibido_marmita';
        if (!STATE.settings.notice_icon_pos) STATE.settings.notice_icon_pos = 'right';
      }
      if (layout === 'placa') {
        if (!STATE.settings.sign_color) STATE.settings.sign_color = '#3b82c4';
        if (STATE.content.sign_header === undefined) STATE.content.sign_header = 'AVISO';
        if (!STATE.content.sign_icon) STATE.content.sign_icon = 'proibido_comer_beber';
        if (!(STATE.content.body_text || '').trim()) {
          STATE.content.body_text = 'PROIBIDO\nCOMER E\nBEBER NESTE\nLOCAL';
        }
      }
      renderSidebar();
      renderPreview();
      persistLocal();
    }

    function loadPlacaPreset() {
      const prevLayout = STATE.settings.layout || 'promo';
      backupAndSwapLayoutTexts(prevLayout, 'placa');
      STATE.settings.layout = 'placa';
      STATE.settings.preset = 'PLACA_30x20';
      STATE.settings.width_mm = 300;
      STATE.settings.height_mm = 200;
      STATE.settings.bleed_mm = 3;
      STATE.settings.sign_color = '#3b82c4';
      STATE.settings.show_logo = false;
      STATE.settings.font_scale = 1.0;
      STATE.content.sign_header = 'AVISO';
      STATE.content.sign_icon = 'proibido_comer_beber';
      STATE.content.body_text = 'PROIBIDO\nCOMER E\nBEBER NESTE\nLOCAL';
      STATE.content.subheadline = '';
      switchTab('content');
      renderPreview();
      persistLocal();
      showToast('🪧 Placa "Proibido Comer e Beber" carregada! Edite o texto, cor ou ícone como quiser.');
    }

    function loadNoticePreset() {
      const prevLayout = STATE.settings.layout || 'promo';
      backupAndSwapLayoutTexts(prevLayout, 'aviso');
      STATE.settings.layout = 'aviso';
      STATE.settings.notice_icon_pos = STATE.settings.notice_icon_pos || 'right';
      STATE.settings.notice_text_align = STATE.settings.notice_text_align || 'left';
      STATE.content.badge = 'AVISO IMPORTANTE';
      STATE.content.headline = 'PROIBIDO CONSUMIR MARMITA NO LOCAL';
      STATE.content.subheadline = 'Para consumo em nossas mesas, servimos exclusivamente:';
      STATE.content.body_text = '• Buffet Livre\n• Lanches e Porções\n• Bebidas em Geral';
      STATE.content.highlight_note = 'Marmitas são exclusivas para retirada ou delivery. Agradecemos a compreensão!';
      STATE.content.sign_icon = 'proibido_marmita';
      switchTab('content');
      renderPreview();
      persistLocal();
      showToast('📢 Modelo de aviso carregado! Edite o texto livre como quiser.');
    }

    async function importFromCardapio(sectionKey) {
      if (!sectionKey) return;
      try {
        const res = await fetch('/api/data');
        if (!res.ok) throw new Error('Falha ao ler cardápio');
        const cData = await res.json();
        const sectionTitles = {
          porcoes: ['PORÇÕES DA ARENA', 'Porções quentinhas preparadas na hora'],
          combos: ['COMBOS DA ARENA', 'Lanche + Batata + Refrigerante'],
          dog_salsicha: ['DOG SALSICHA', 'Duplo Salsicha na Chapa'],
          xdog_hamburguer: ['X DOG HAMBÚRGUER', 'Hambúrguer Artesanal 160g'],
          almoco: ['ALMOÇO NA ARENA', cData.meta?.lunch_subtitle || 'Segunda a Sábado das 11:00 às 14:00'],
          crepes: ['CREPE SUÍÇO', 'Salgados e Doces feitos na hora'],
          sucos: ['SUCOS NATURAIS', 'Copo 400ml e Jarra 2L'],
          cervejas_drinks: ['CERVEJAS & DRINKS', 'Sempre trincando de gelada'],
          bebidas_sem_alcool: ['BEBIDAS', 'Lata, 600ml e 2 Litros'],
        };
        const arr = cData[sectionKey] || [];
        STATE.items = arr.map(it => ({
          name: it.name || '',
          price: it.price || '',
          desc: it.desc || ''
        }));
        if (sectionTitles[sectionKey]) {
          STATE.content.headline = sectionTitles[sectionKey][0];
          STATE.content.subheadline = sectionTitles[sectionKey][1];
        }
        if (sectionKey === 'almoco') {
          STATE.settings.layout = 'almoco';
          STATE.content.show_price_badge = false;
        } else {
          STATE.settings.layout = 'tabela';
          STATE.content.show_price_badge = false;
        }
        renderSidebar();
        renderPreview();
        persistLocal();
        showToast(`📥 ${arr.length} itens importados do Cardápio!`);
      } catch (e) {
        showToast('❌ Erro ao importar do cardápio.');
      }
    }

    function addItem() {
      STATE.items.push({ name: 'NOVO ITEM', price: 'R$ 0,00', desc: '' });
      renderSidebar();
      renderPreview();
      persistLocal();
    }

    function updateItem(idx, field, val) {
      STATE.items[idx][field] = val;
      renderPreview();
      persistLocal();
    }

    function moveItem(idx, dir) {
      const target = idx + dir;
      if (target < 0 || target >= STATE.items.length) return;
      const tmp = STATE.items[idx];
      STATE.items[idx] = STATE.items[target];
      STATE.items[target] = tmp;
      renderSidebar();
      renderPreview();
      persistLocal();
    }

    function removeItem(idx) {
      STATE.items.splice(idx, 1);
      renderSidebar();
      renderPreview();
      persistLocal();
    }

    function renderSidebar() {
      const box = document.getElementById('editor-content');
      const s = STATE.settings;
      const c = STATE.content;
      const m = STATE.meta;

      if (currentTab === 'format') {
        box.innerHTML = `
          <div class="editor-section-title"><span>📐 Tamanho do Banner & Gráfica</span></div>
          <div class="form-card">
            <div class="field-group">
              <label>Formato Predefinido</label>
              <select class="field-select" onchange="applyPreset(this.value)">
                <option value="A3" ${s.preset === 'A3' ? 'selected' : ''}>Cardápio / Banner A3 Horizontal (420 × 297 mm)</option>
                <option value="A4" ${s.preset === 'A4' ? 'selected' : ''}>Cardápio / Banner A4 Horizontal (297 × 210 mm)</option>
                <option value="BANNER" ${s.preset === 'BANNER' || s.preset === 'BANNER_179x110' ? 'selected' : ''}>Banner Grande Formato (179 × 110 cm / 1790 × 1100 mm)</option>
                <option value="TV" ${s.preset === 'TV' ? 'selected' : ''}>TV / Menu Digital 16:9 (508 × 286 mm)</option>
                <option value="BANNER_120x80" ${s.preset === 'BANNER_120x80' ? 'selected' : ''}>Banner Parede 120 × 80 cm (1200 × 800 mm)</option>
                <option value="BANNER_200x100" ${s.preset === 'BANNER_200x100' ? 'selected' : ''}>Faixa / Banner 200 × 100 cm (2000 × 1000 mm)</option>
                <option value="BANNER_80x120" ${s.preset === 'BANNER_80x120' ? 'selected' : ''}>Banner Parede 80 × 120 cm Vertical (800 × 1200 mm)</option>
                <option value="BANNER_100x150" ${s.preset === 'BANNER_100x150' ? 'selected' : ''}>Banner Parede 100 × 150 cm Vertical (1000 × 1500 mm)</option>
                <option value="BANNER_60x90" ${s.preset === 'BANNER_60x90' ? 'selected' : ''}>Banner Compacto 60 × 90 cm Vertical (600 × 900 mm)</option>
                <option value="PLACA_30x20" ${s.preset === 'PLACA_30x20' ? 'selected' : ''}>🪧 Placa de Aviso 30 × 20 cm (300 × 200 mm)</option>
                <option value="PLACA_40x30" ${s.preset === 'PLACA_40x30' ? 'selected' : ''}>🪧 Placa de Aviso 40 × 30 cm (400 × 300 mm)</option>
                <option value="PLACA_A4" ${s.preset === 'PLACA_A4' ? 'selected' : ''}>🪧 Placa A4 Horizontal (297 × 210 mm)</option>
                <option value="CUSTOM" ${s.preset === 'CUSTOM' ? 'selected' : ''}>Medida Personalizada (Qualquer tamanho)</option>
              </select>
            </div>
            <div class="form-row">
              <div class="field-group">
                <label>Largura (mm) — ${(s.width_mm / 10).toFixed(1)} cm</label>
                <input type="number" class="field-input" value="${s.width_mm}" oninput="STATE.settings.preset='CUSTOM'; STATE.settings.width_mm=parseFloat(this.value)||420; this.previousElementSibling.textContent='Largura (mm) — ' + (STATE.settings.width_mm / 10).toFixed(1) + ' cm'; renderPreview(); persistLocal();">
              </div>
              <div class="field-group">
                <label>Altura (mm) — ${(s.height_mm / 10).toFixed(1)} cm</label>
                <input type="number" class="field-input" value="${s.height_mm}" oninput="STATE.settings.preset='CUSTOM'; STATE.settings.height_mm=parseFloat(this.value)||297; this.previousElementSibling.textContent='Altura (mm) — ' + (STATE.settings.height_mm / 10).toFixed(1) + ' cm'; renderPreview(); persistLocal();">
              </div>
            </div>
            <div class="form-row">
              <div class="field-group">
                <label>Sangria para Gráfica (mm)</label>
                <select class="field-select" onchange="STATE.settings.bleed_mm=parseFloat(this.value); renderPreview(); persistLocal();">
                  <option value="0" ${s.bleed_mm == 0 ? 'selected' : ''}>0 mm (Tamanho Seco)</option>
                  <option value="3" ${s.bleed_mm == 3 ? 'selected' : ''}>3 mm (Padrão Gráfica A3/A4)</option>
                  <option value="5" ${s.bleed_mm == 5 ? 'selected' : ''}>5 mm (Sangria Ampla / Banner)</option>
                  <option value="10" ${s.bleed_mm == 10 ? 'selected' : ''}>10 mm (Acabamento Ilhós)</option>
                </select>
              </div>
              <div class="field-group">
                <label>Marcas de Corte nos Cantos</label>
                <select class="field-select" onchange="STATE.settings.show_crop_marks=(this.value==='true'); renderPreview(); persistLocal();">
                  <option value="true" ${s.show_crop_marks ? 'selected' : ''}>Exibir Marcas de Corte</option>
                  <option value="false" ${!s.show_crop_marks ? 'selected' : ''}>Ocultar Marcas de Corte</option>
                </select>
              </div>
            </div>
            <div class="form-row">
              <div class="field-group">
                <label>Tamanho das Fontes (${Math.round((s.font_scale || 1.0)*100)}%)</label>
                <input type="range" min="0.70" max="1.40" step="0.02" value="${s.font_scale || 1.0}" oninput="STATE.settings.font_scale=parseFloat(this.value); renderPreview(); persistLocal(); this.previousElementSibling.textContent='Tamanho das Fontes (' + Math.round(this.value*100) + '%)';">
              </div>
              <div class="field-group">
                <label>Espaço entre Linhas (${s.line_gap ?? 7}px)</label>
                <input type="range" min="2" max="16" step="1" value="${s.line_gap ?? 7}" oninput="STATE.settings.line_gap=parseInt(this.value); renderPreview(); persistLocal(); this.previousElementSibling.textContent='Espaço entre Linhas (' + this.value + 'px)';">
              </div>
            </div>
            <button class="btn btn-sm" onclick="swapOrientation()">🔄 Inverter Orientação (Horizontal ↔ Vertical)</button>
          </div>
        `;
        return;
      }

      if (currentTab === 'templates') {
        box.innerHTML = `
          <div class="editor-section-title"><span>🖼️ Escolha o Estilo do Banner</span></div>
          <div class="template-grid">
            <button class="template-btn ${s.layout === 'promo' ? 'active' : ''}" onclick="setLayout('promo')">
              <strong>🔥 Oferta / Promoção em Destaque</strong>
              <span>Título gigante + bloco de preço chamativo ("A partir de R$ ...") + lista de destaques ao lado.</span>
            </button>
            <button class="template-btn ${s.layout === 'tabela' ? 'active' : ''}" onclick="setLayout('tabela')">
              <strong>📋 Tabela de Parede (Lista de Preços)</strong>
              <span>Ideal para colocar uma categoria inteira na parede (Porções, Combos, Bebidas, Crepes) em 1 ou 2 colunas.</span>
            </button>
            <button class="template-btn ${s.layout === 'almoco' ? 'active' : ''}" onclick="setLayout('almoco')">
              <strong>🍽️ Cards Grandes (Almoço / Destaques)</strong>
              <span>Cada item aparece em um card grande com preço gigante — ótimo para Buffet, Marmitas P/M/G e promoções.</span>
            </button>
            <button class="template-btn ${s.layout === 'aviso' ? 'active' : ''}" onclick="setLayout('aviso')">
              <strong>📢 Aviso / Texto Livre (Comunicado de Parede)</strong>
              <span>Escreva livremente avisos, regras do local, comunicados ou mensagens personalizadas sem precisar de tabela de preços.</span>
            </button>
            <button class="template-btn ${s.layout === 'placa' ? 'active' : ''}" onclick="setLayout('placa')">
              <strong>🪧 Placa de Sinalização (Estilo Aviso Clássico)</strong>
              <span>Placa branca com borda e faixa superior (ex: AVISO), mensagem em destaque à esquerda e pictograma de proibição à direita.</span>
            </button>
          </div>

          <div class="form-card" style="margin-top:4px;">
            <button class="btn btn-sm" style="border-color:#38bdf8;color:#7dd3fc;" onclick="loadPlacaPreset()">🪧 Criar Placa Pronta ("Proibido Comer e Beber")</button>
            <button class="btn btn-sm" style="border-color:#f59e0b;color:#fde68a;" onclick="loadNoticePreset()">📢 Criar Aviso Pronto (Ex: Proibido Marmita no Local)</button>
          </div>

          <div class="editor-section-title" style="margin-top:8px;"><span>📥 Importar Seção do Cardápio</span></div>
          <div class="form-card">
            <div class="field-group">
              <label>Puxar itens e preços direto do Cardápio atual</label>
              <select class="field-select" onchange="importFromCardapio(this.value); this.value='';">
                <option value="">-- Selecione uma categoria para importar --</option>
                <option value="porcoes">🍟 Porções</option>
                <option value="combos">🔥 Combos da Arena</option>
                <option value="dog_salsicha">🌭 Dog Salsicha</option>
                <option value="xdog_hamburguer">🍔 X Dog Hambúrguer</option>
                <option value="almoco">🍽️ Almoço (Buffet / PF / Marmitas)</option>
                <option value="crepes">🥞 Crepe Suíço</option>
                <option value="sucos">🧃 Sucos Naturais</option>
                <option value="cervejas_drinks">🍺 Cervejas & Drinks</option>
                <option value="bebidas_sem_alcool">🥤 Bebidas Sem Álcool</option>
              </select>
            </div>
          </div>
        `;
        return;
      }

      if (currentTab === 'content') {
        if (s.layout === 'placa') {
          const signColor = s.sign_color || '#3b82c4';
          const signIcon = c.sign_icon || 'proibido_comer_beber';
          const iconPos = s.sign_icon_pos || 'right';
          const iconScale = s.sign_icon_scale || 1.0;
          const textAlign = s.sign_text_align || 'center';
          const placaTheme = s.placa_theme || 'light';
          const swatches = [
            ['#3b82c4', 'Azul Aviso'],
            ['#c81e1e', 'Vermelho Proibido'],
            ['#eab308', 'Amarelo Atenção'],
            ['#16a34a', 'Verde Informativo'],
            ['#081526', 'Azul Navy Arena'],
          ];
          box.innerHTML = `
            <div class="editor-section-title"><span>🪧 Configurar Placa & Aviso</span></div>
            <div class="form-card">
              <div class="form-row">
                <div class="field-group">
                  <label>Faixa Superior (deixe vazio p/ ocultar)</label>
                  <input class="field-input" value="${c.sign_header ?? 'AVISO'}" placeholder="Ex: AVISO, ATENÇÃO, REGRAS" oninput="STATE.content.sign_header=this.value; renderPreview(); persistLocal();">
                </div>
                <div class="field-group">
                  <label>Fundo da Placa</label>
                  <select class="field-select" onchange="STATE.settings.placa_theme=this.value; renderPreview(); persistLocal();">
                    <option value="light" ${placaTheme === 'light' ? 'selected' : ''}>⬜ Fundo Branco (Clássica)</option>
                    <option value="dark" ${placaTheme === 'dark' ? 'selected' : ''}>🟦 Fundo Escuro Arena</option>
                  </select>
                </div>
              </div>

              <div class="field-group">
                <label>Cor da Faixa e da Borda</label>
                <div style="display:flex;align-items:center;gap:10px;justify-content:space-between;">
                  <div class="swatch-row">
                    ${swatches.map(([hex, lbl]) => `
                      <button type="button" class="swatch-btn ${signColor.toLowerCase() === hex ? 'active' : ''}" style="background:${hex};" title="${lbl}" onclick="STATE.settings.sign_color='${hex}'; renderSidebar(); renderPreview(); persistLocal();"></button>
                    `).join('')}
                  </div>
                  <input type="color" class="field-input" style="width:52px;height:32px;padding:2px;" value="${signColor}" oninput="STATE.settings.sign_color=this.value; renderPreview(); persistLocal();">
                </div>
              </div>

              <div class="field-group">
                <label>Ícone / Pictograma</label>
                <select class="field-select" onchange="STATE.content.sign_icon=this.value; renderSidebar(); renderPreview(); persistLocal();">
                  <option value="proibido_comer_beber" ${signIcon === 'proibido_comer_beber' ? 'selected' : ''}>🚫 Proibido Comer e Beber (Copo + Lanche)</option>
                  <option value="proibido_marmita" ${signIcon === 'proibido_marmita' ? 'selected' : ''}>🚫 Proibido Marmita / Alimentos de Fora</option>
                  <option value="proibido_bebida_externa" ${signIcon === 'proibido_bebida_externa' ? 'selected' : ''}>🚫 Proibido Bebida Externa (Garrafa + Lata)</option>
                  <option value="proibido_vidro" ${signIcon === 'proibido_vidro' ? 'selected' : ''}>🚫 Proibido Garrafa / Copo de Vidro</option>
                  <option value="proibido_fumar" ${signIcon === 'proibido_fumar' ? 'selected' : ''}>🚭 Proibido Fumar</option>
                  <option value="proibido_som_alto" ${signIcon === 'proibido_som_alto' ? 'selected' : ''}>🔇 Proibido Som Alto / Caixa de Som</option>
                  <option value="proibido_pets" ${signIcon === 'proibido_pets' ? 'selected' : ''}>🐕‍🦺 Proibido Animais / Pets</option>
                  <option value="atencao" ${signIcon === 'atencao' ? 'selected' : ''}>⚠️ Triângulo de Atenção</option>
                  <option value="info" ${signIcon === 'info' ? 'selected' : ''}>ℹ️ Informação Geral</option>
                  <option value="wifi" ${signIcon === 'wifi' ? 'selected' : ''}>📶 Wi-Fi Liberado</option>
                  <option value="permitido_check" ${signIcon === 'permitido_check' ? 'selected' : ''}>✅ Permitido / Autorizado</option>
                  <option value="custom" ${signIcon === 'custom' ? 'selected' : ''}>🖼️ Imagem / Ícone Personalizado (Upload)</option>
                  <option value="nenhum" ${signIcon === 'nenhum' ? 'selected' : ''}>Sem ícone (somente texto)</option>
                </select>
              </div>

              ${signIcon === 'custom' ? `
                <div class="field-group">
                  <label>Enviar Imagem / Ícone (PNG transparente ou JPG)</label>
                  <input type="file" accept="image/*" class="field-input" onchange="handleCustomSignIconUpload(this)">
                </div>
              ` : ''}

              <div class="form-row">
                <div class="field-group">
                  <label>Posição do Ícone</label>
                  <select class="field-select" onchange="STATE.settings.sign_icon_pos=this.value; renderPreview(); persistLocal();">
                    <option value="right" ${iconPos === 'right' ? 'selected' : ''}>➡️ À Direita</option>
                    <option value="left" ${iconPos === 'left' ? 'selected' : ''}>⬅️ À Esquerda</option>
                    <option value="top" ${iconPos === 'top' ? 'selected' : ''}>⬆️ Acima do Texto</option>
                    <option value="none" ${iconPos === 'none' ? 'selected' : ''}>🚫 Ocultar Ícone</option>
                  </select>
                </div>
                <div class="field-group">
                  <label>Alinhamento do Texto</label>
                  <select class="field-select" onchange="STATE.settings.sign_text_align=this.value; renderPreview(); persistLocal();">
                    <option value="center" ${textAlign === 'center' ? 'selected' : ''}>Centralizado</option>
                    <option value="left" ${textAlign === 'left' ? 'selected' : ''}>Alinhado à Esquerda</option>
                  </select>
                </div>
              </div>

              <div class="field-group">
                <label>Tamanho do Ícone (${Math.round(iconScale * 100)}%)</label>
                <input type="range" min="0.55" max="1.35" step="0.05" value="${iconScale}" oninput="STATE.settings.sign_icon_scale=parseFloat(this.value); renderPreview(); persistLocal(); this.previousElementSibling.textContent='Tamanho do Ícone (' + Math.round(this.value*100) + '%)';">
              </div>

              <div class="field-group">
                <label>Mensagem Principal da Placa (use Enter para quebrar linhas)</label>
                <textarea class="field-input" rows="4" style="resize:vertical;line-height:1.4;font-weight:700;" placeholder="PROIBIDO&#10;O CONSUMO DE&#10;MARMITA&#10;NESTE LOCAL" oninput="STATE.content.body_text=this.value; renderPreview(); persistLocal();">${c.body_text || ''}</textarea>
              </div>
              <div class="field-group">
                <label>Subtexto / Observação Abaixo (opcional)</label>
                <input class="field-input" value="${c.subheadline || ''}" placeholder="Ex: Agradecemos a compreensão" oninput="STATE.content.subheadline=this.value; renderPreview(); persistLocal();">
              </div>
              <label class="checkbox-row">
                <input type="checkbox" ${s.show_logo ? 'checked' : ''} onchange="STATE.settings.show_logo=this.checked; renderPreview(); persistLocal();">
                Exibir assinatura discreta da Arena no rodapé
              </label>
            </div>
          `;
          return;
        }

        let itemsHtml = (STATE.items || []).map((it, idx) => `
          <div class="item-editor-card">
            <div class="item-editor-top">
              <input class="field-input" value="${it.name || ''}" placeholder="Nome do item" oninput="updateItem(${idx}, 'name', this.value)">
              <input class="field-input" value="${it.price || ''}" placeholder="R$ 0,00" oninput="updateItem(${idx}, 'price', this.value)">
              <div class="item-actions">
                <button class="btn btn-icon" onclick="moveItem(${idx}, -1)" ${idx === 0 ? 'disabled style="opacity:0.35"' : ''}>↑</button>
                <button class="btn btn-icon" onclick="moveItem(${idx}, 1)" ${idx === STATE.items.length - 1 ? 'disabled style="opacity:0.35"' : ''}>↓</button>
                <button class="btn btn-icon btn-danger" onclick="removeItem(${idx})">✕</button>
              </div>
            </div>
            <input class="field-input" style="font-size:11.5px;color:#cbd5e1;" value="${it.desc || ''}" placeholder="Descrição (opcional)" oninput="updateItem(${idx}, 'desc', this.value)">
          </div>
        `).join('');

        box.innerHTML = `
          <div class="editor-section-title"><span>✏️ Textos Principais do Banner</span></div>
          <div class="form-card">
            <div class="field-group">
              <label>Selo Superior Direito (Badge)</label>
              <input class="field-input" value="${c.badge || ''}" placeholder="Ex: NOVIDADE NA ARENA" oninput="STATE.content.badge=this.value; renderPreview(); persistLocal();">
            </div>
            <div class="field-group">
              <label>Título Principal (Headline)</label>
              <input class="field-input" value="${c.headline || ''}" placeholder="Ex: COMBOS DA ARENA" oninput="STATE.content.headline=this.value; renderPreview(); persistLocal();">
            </div>
            <div class="field-group">
              <label>Subtítulo / Chamada</label>
              <input class="field-input" value="${c.subheadline || ''}" placeholder="Ex: Lanche + Batata + Refrigerante" oninput="STATE.content.subheadline=this.value; renderPreview(); persistLocal();">
            </div>
            ${s.layout === 'aviso' ? `
              <div class="field-group">
                <label>Ícone / Pictograma do Aviso</label>
                <select class="field-select" onchange="STATE.content.sign_icon=this.value; renderSidebar(); renderPreview(); persistLocal();">
                  <option value="nenhum" ${(!c.sign_icon || c.sign_icon === 'nenhum') ? 'selected' : ''}>Sem ícone (somente texto)</option>
                  <option value="proibido_marmita" ${c.sign_icon === 'proibido_marmita' ? 'selected' : ''}>🚫 Proibido Marmita / Alimentos de Fora</option>
                  <option value="proibido_comer_beber" ${c.sign_icon === 'proibido_comer_beber' ? 'selected' : ''}>🚫 Proibido Comer e Beber (Copo + Lanche)</option>
                  <option value="proibido_bebida_externa" ${c.sign_icon === 'proibido_bebida_externa' ? 'selected' : ''}>🚫 Proibido Bebida Externa (Garrafa + Lata)</option>
                  <option value="proibido_vidro" ${c.sign_icon === 'proibido_vidro' ? 'selected' : ''}>🚫 Proibido Garrafa / Copo de Vidro</option>
                  <option value="proibido_fumar" ${c.sign_icon === 'proibido_fumar' ? 'selected' : ''}>🚭 Proibido Fumar</option>
                  <option value="proibido_som_alto" ${c.sign_icon === 'proibido_som_alto' ? 'selected' : ''}>🔇 Proibido Som Alto / Caixa de Som</option>
                  <option value="proibido_pets" ${c.sign_icon === 'proibido_pets' ? 'selected' : ''}>🐕‍🦺 Proibido Animais / Pets</option>
                  <option value="atencao" ${c.sign_icon === 'atencao' ? 'selected' : ''}>⚠️ Triângulo de Atenção</option>
                  <option value="info" ${c.sign_icon === 'info' ? 'selected' : ''}>ℹ️ Informação Geral</option>
                  <option value="wifi" ${c.sign_icon === 'wifi' ? 'selected' : ''}>📶 Wi-Fi Liberado</option>
                  <option value="permitido_check" ${c.sign_icon === 'permitido_check' ? 'selected' : ''}>✅ Permitido / Autorizado</option>
                  <option value="custom" ${c.sign_icon === 'custom' ? 'selected' : ''}>🖼️ Imagem / Ícone Personalizado (Upload)</option>
                </select>
              </div>
              ${c.sign_icon === 'custom' ? `
                <div class="field-group">
                  <label>Enviar Imagem / Ícone (PNG transparente ou JPG)</label>
                  <input type="file" accept="image/*" class="field-input" onchange="handleCustomSignIconUpload(this)">
                </div>
              ` : ''}
              <div class="form-row">
                <div class="field-group">
                  <label>Posição do Ícone</label>
                  <select class="field-select" onchange="STATE.settings.notice_icon_pos=this.value; renderPreview(); persistLocal();">
                    <option value="right" ${(s.notice_icon_pos || 'right') === 'right' ? 'selected' : ''}>➡️ À Direita</option>
                    <option value="left" ${s.notice_icon_pos === 'left' ? 'selected' : ''}>⬅️ À Esquerda</option>
                    <option value="top" ${s.notice_icon_pos === 'top' ? 'selected' : ''}>⬆️ Acima do Texto</option>
                    <option value="none" ${s.notice_icon_pos === 'none' ? 'selected' : ''}>🚫 Ocultar Ícone</option>
                  </select>
                </div>
                <div class="field-group">
                  <label>Alinhamento do Texto</label>
                  <select class="field-select" onchange="STATE.settings.notice_text_align=this.value; renderPreview(); persistLocal();">
                    <option value="center" ${(s.notice_text_align || 'center') === 'center' ? 'selected' : ''}>Centralizado</option>
                    <option value="left" ${s.notice_text_align === 'left' ? 'selected' : ''}>Alinhado à Esquerda</option>
                  </select>
                </div>
              </div>
              <div class="field-group">
                <label>Texto Livre do Aviso (1 frase ou tópico por linha)</label>
                <textarea class="field-input" rows="5" style="resize:vertical;line-height:1.45;" placeholder="Digite aqui suas escritas... Use • no início da linha para destacar tópicos" oninput="STATE.content.body_text=this.value; renderPreview(); persistLocal();">${c.body_text || ''}</textarea>
              </div>
              <div class="field-group">
                <label>Frase de Destaque Final (opcional)</label>
                <input class="field-input" value="${c.highlight_note || ''}" placeholder="Ex: Agradecemos a compreensão!" oninput="STATE.content.highlight_note=this.value; renderPreview(); persistLocal();">
              </div>
            ` : `
              <label class="checkbox-row">
                <input type="checkbox" ${c.show_price_badge ? 'checked' : ''} onchange="STATE.content.show_price_badge=this.checked; renderPreview(); persistLocal();">
                Exibir bloco de Preço em Destaque (no modelo Oferta)
              </label>
              <div class="form-row">
                <div class="field-group">
                  <label>Rótulo do Preço</label>
                  <input class="field-input" value="${c.price_label || ''}" placeholder="A PARTIR DE" oninput="STATE.content.price_label=this.value; renderPreview(); persistLocal();">
                </div>
                <div class="field-group">
                  <label>Valor em Destaque</label>
                  <input class="field-input" value="${c.price_value || ''}" placeholder="R$ 30,00" oninput="STATE.content.price_value=this.value; renderPreview(); persistLocal();">
                </div>
              </div>
            `}
            <div class="field-group">
              <label>Aviso no Rodapé</label>
              <input class="field-input" value="${c.footer_note || ''}" placeholder="Ex: PEÇA NO BALCÃO" oninput="STATE.content.footer_note=this.value; renderPreview(); persistLocal();">
            </div>
          </div>

          ${s.layout === 'aviso' ? '' : `
            <div class="editor-section-title">
              <span>📋 Itens do Banner (${STATE.items.length})</span>
              <button class="btn btn-sm btn-primary" onclick="addItem()">+ Novo Item</button>
            </div>
            ${itemsHtml}
          `}
        `;
        return;
      }

      if (currentTab === 'style') {
        box.innerHTML = `
          <div class="editor-section-title"><span>🎨 Cores & Tema</span></div>
          <div class="form-card">
            <div class="field-group">
              <label>Tema Rápido</label>
              <select class="field-select" onchange="applyTheme(this.value)">
                <option value="">-- Aplicar paleta pronta --</option>
                <option value="navy_gold">Azul Navy + Dourado (Destaque Parede)</option>
                <option value="navy_white">Azul Navy + Branco (Oficial Cardápio)</option>
                <option value="dark_gold">Preto Premium + Dourado</option>
                <option value="arena_green">Verde Arena + Branco</option>
                <option value="fire_red">Vermelho Promoção + Amarelo</option>
              </select>
            </div>
            <div class="form-row">
              <div class="field-group">
                <label>Fundo Principal</label>
                <input type="color" class="field-input" style="height:38px;padding:3px;" value="${s.bg_primary}" oninput="STATE.settings.bg_primary=this.value; renderPreview(); persistLocal();">
              </div>
              <div class="field-group">
                <label>Fundo dos Cards</label>
                <input type="color" class="field-input" style="height:38px;padding:3px;" value="${s.bg_card}" oninput="STATE.settings.bg_card=this.value; renderPreview(); persistLocal();">
              </div>
            </div>
            <div class="form-row">
              <div class="field-group">
                <label>Cor de Destaque</label>
                <input type="color" class="field-input" style="height:38px;padding:3px;" value="${s.accent_color}" oninput="STATE.settings.accent_color=this.value; renderPreview(); persistLocal();">
              </div>
              <div class="field-group">
                <label>Cor dos Preços</label>
                <input type="color" class="field-input" style="height:38px;padding:3px;" value="${s.price_color}" oninput="STATE.settings.price_color=this.value; renderPreview(); persistLocal();">
              </div>
            </div>
            <label class="checkbox-row">
              <input type="checkbox" ${s.show_logo ? 'checked' : ''} onchange="STATE.settings.show_logo=this.checked; renderPreview(); persistLocal();">
              Exibir Logo da Arena no cabeçalho
            </label>
            <label class="checkbox-row">
              <input type="checkbox" ${s.show_footer ? 'checked' : ''} onchange="STATE.settings.show_footer=this.checked; renderPreview(); persistLocal();">
              Exibir barra de contatos no rodapé
            </label>
          </div>

          <div class="editor-section-title"><span>🏷️ Marca & Contatos</span></div>
          <div class="form-card">
            <div class="form-row">
              <div class="field-group">
                <label>Marca Parte 1</label>
                <input class="field-input" value="${m.brand_main || ''}" oninput="STATE.meta.brand_main=this.value; renderPreview(); persistLocal();">
              </div>
              <div class="field-group">
                <label>Marca Parte 2 (Destaque)</label>
                <input class="field-input" value="${m.brand_accent || ''}" oninput="STATE.meta.brand_accent=this.value; renderPreview(); persistLocal();">
              </div>
            </div>
            <div class="field-group">
              <label>Delivery / WhatsApp</label>
              <input class="field-input" value="${m.delivery || ''}" oninput="STATE.meta.delivery=this.value; renderPreview(); persistLocal();">
            </div>
            <div class="form-row">
              <div class="field-group">
                <label>Instagram</label>
                <input class="field-input" value="${m.instagram || ''}" oninput="STATE.meta.instagram=this.value; renderPreview(); persistLocal();">
              </div>
              <div class="field-group">
                <label>Wi-Fi</label>
                <input class="field-input" value="${m.wifi || ''}" oninput="STATE.meta.wifi=this.value; renderPreview(); persistLocal();">
              </div>
            </div>
          </div>
        `;
      }
    }

    function applyScale() {
      const s = STATE.settings;
      const w_mm = Number(s.width_mm) || 1200;
      const h_mm = Number(s.height_mm) || 800;
      const bleed_mm = Number(s.bleed_mm) || 0;
      const total_w_mm = w_mm + bleed_mm * 2;
      const total_h_mm = h_mm + bleed_mm * 2;

      // Base de visualização: lado maior ~ 1200px em 100% de zoom
      const pxPerMm = 1200 / Math.max(total_w_mm, total_h_mm);
      const sheetW = Math.round(total_w_mm * pxPerMm);
      const sheetH = Math.round(total_h_mm * pxPerMm);
      const bleedPx = Math.round(bleed_mm * pxPerMm);
      const refScale = Math.min(sheetW - bleedPx * 2, sheetH - bleedPx * 2) / 760;

      const sheet = document.getElementById('sheet-banner');
      const container = document.getElementById('scale-banner');

      sheet.style.width = sheetW + 'px';
      sheet.style.height = sheetH + 'px';
      const placaTheme = s.placa_theme || 'light';
      sheet.style.background = s.layout === 'placa' ? (placaTheme === 'dark' ? '#081526' : '#ffffff') : s.bg_primary;
      sheet.style.setProperty('--s', String(refScale));
      sheet.style.setProperty('--f-scale', String(s.font_scale || 1.0));
      sheet.style.setProperty('--line-gap', String(s.line_gap ?? 7));
      sheet.style.setProperty('--icon-scale', String(s.sign_icon_scale || 1.0));
      sheet.style.setProperty('--bg-card', s.bg_card);
      sheet.style.setProperty('--accent-color', s.accent_color);
      sheet.style.setProperty('--price-color', s.price_color);
      const signHex = s.sign_color || '#3b82c4';
      sheet.style.setProperty('--sign-color', signHex);
      const r = parseInt(signHex.slice(1,3), 16) || 0;
      const g = parseInt(signHex.slice(3,5), 16) || 0;
      const b = parseInt(signHex.slice(5,7), 16) || 0;
      const signLum = 0.299 * r + 0.587 * g + 0.114 * b;
      sheet.style.setProperty('--sign-header-fg', signLum > 175 ? '#0f172a' : '#ffffff');
      sheet.style.transform = `scale(${currentZoom})`;

      container.style.width = Math.round(sheetW * currentZoom) + 'px';
      container.style.height = Math.round(sheetH * currentZoom) + 'px';

      const trim = sheet.querySelector('.banner-trim-box');
      if (trim) {
        trim.style.top = bleedPx + 'px';
        trim.style.left = bleedPx + 'px';
        trim.style.right = bleedPx + 'px';
        trim.style.bottom = bleedPx + 'px';
      }

      const orient = w_mm >= h_mm ? 'Horizontal' : 'Vertical';
      const fmtCm = (v) => (v % 10 === 0 ? (v / 10).toFixed(0) : (v / 10).toFixed(1));
      document.getElementById('spec-badge').textContent =
        `${fmtCm(w_mm)} × ${fmtCm(h_mm)} cm (${orient} • ${w_mm}×${h_mm}mm + ${bleed_mm}mm sangria)`;
      document.getElementById('banner-orientation-label').textContent =
        `Banner de Parede ${orient} — ${fmtCm(w_mm)} × ${fmtCm(h_mm)} cm`;
    }

    function renderCropMarksHTML() {
      const s = STATE.settings;
      if (!s.show_crop_marks || !s.bleed_mm) return '';
      return `
        <div class="crop-mark" style="top:0;left:8px;width:1px;height:14px;"></div>
        <div class="crop-mark" style="top:8px;left:0;width:14px;height:1px;"></div>
        <div class="crop-mark" style="top:0;right:8px;width:1px;height:14px;"></div>
        <div class="crop-mark" style="top:8px;right:0;width:14px;height:1px;"></div>
        <div class="crop-mark" style="bottom:0;left:8px;width:1px;height:14px;"></div>
        <div class="crop-mark" style="bottom:8px;left:0;width:14px;height:1px;"></div>
        <div class="crop-mark" style="bottom:0;right:8px;width:1px;height:14px;"></div>
        <div class="crop-mark" style="bottom:8px;right:0;width:14px;height:1px;"></div>
      `;
    }

    function renderItemHTML(it) {
      return `
        <div class="b-item">
          <div class="b-item-row">
            <span class="b-item-name">${it.name || ''}</span>
            ${it.price ? `<span class="b-item-dots"></span><span class="b-item-price">${it.price}</span>` : ''}
          </div>
          ${it.desc ? `<div class="b-item-desc">${it.desc}</div>` : ''}
        </div>
      `;
    }

    function handleCustomSignIconUpload(input) {
      const file = input.files && input.files[0];
      if (!file) return;
      const reader = new FileReader();
      reader.onload = (e) => {
        if (!STATE.assets) STATE.assets = {};
        STATE.assets.sign_custom_icon = e.target.result;
        STATE.content.sign_icon = 'custom';
        renderPreview();
        persistLocal();
        showToast('🖼️ Ícone personalizado carregado!');
      };
      reader.readAsDataURL(file);
    }

    function renderPlacaIconSVG(iconType) {
      if (iconType === 'custom' && STATE.assets && STATE.assets.sign_custom_icon) {
        return `<img src="${STATE.assets.sign_custom_icon}" alt="Ícone">`;
      }
      const ring = `
        <circle cx="100" cy="100" r="84" fill="none" stroke="#b91c1c" stroke-width="19"/>
        <line x1="40" y1="40" x2="160" y2="160" stroke="#b91c1c" stroke-width="19" stroke-linecap="butt"/>
      `;
      const icons = {
        proibido_comer_beber: `<svg viewBox="0 0 200 200">
          <path d="M70 72 L74 50 L94 46" fill="none" stroke="#0f172a" stroke-width="7.5" stroke-linecap="round" stroke-linejoin="round"/>
          <rect x="46" y="70" width="50" height="12" rx="4" fill="#0f172a"/>
          <polygon points="50,83 92,83 87,150 55,150" fill="#0f172a"/>
          <path d="M106 112 A26 18 0 0 1 158 112 Z" fill="#0f172a"/>
          <rect x="102" y="102" width="60" height="13" rx="6" fill="#0f172a"/>
          <rect x="106" y="120" width="52" height="22" rx="6" fill="#0f172a"/>
          ${ring}</svg>`,
        proibido_marmita: `<svg viewBox="0 0 200 200">
          <rect x="45" y="56" width="4" height="36" rx="2" fill="#0f172a"/>
          <rect x="51" y="56" width="4" height="36" rx="2" fill="#0f172a"/>
          <rect x="57" y="56" width="4" height="36" rx="2" fill="#0f172a"/>
          <rect x="45" y="88" width="16" height="12" rx="4" fill="#0f172a"/>
          <rect x="49" y="98" width="8" height="50" rx="3" fill="#0f172a"/>
          <rect x="66" y="70" width="68" height="10" rx="5" fill="#0f172a"/>
          <rect x="70" y="86" width="60" height="54" rx="9" fill="#0f172a"/>
          <rect x="78" y="94" width="44" height="38" rx="5" fill="#ffffff"/>
          <rect x="86" y="102" width="28" height="22" rx="4" fill="#0f172a"/>
          <rect x="143" y="56" width="10" height="52" rx="4" fill="#0f172a"/>
          <rect x="144" y="102" width="8" height="46" rx="3" fill="#0f172a"/>
          ${ring}</svg>`,
        proibido_bebida_externa: `<svg viewBox="0 0 200 200">
          <rect x="66" y="48" width="16" height="26" rx="3" fill="#0f172a"/>
          <rect x="56" y="72" width="36" height="80" rx="8" fill="#0f172a"/>
          <rect x="106" y="88" width="38" height="64" rx="6" fill="#0f172a"/>
          <rect x="110" y="82" width="30" height="8" rx="3" fill="#0f172a"/>
          ${ring}</svg>`,
        proibido_vidro: `<svg viewBox="0 0 200 200">
          <rect x="88" y="44" width="24" height="32" rx="3" fill="#0f172a"/>
          <polygon points="88,74 112,74 124,96 76,96" fill="#0f172a"/>
          <rect x="76" y="92" width="48" height="64" rx="7" fill="#0f172a"/>
          ${ring}</svg>`,
        proibido_fumar: `<svg viewBox="0 0 200 200">
          <rect x="40" y="106" width="96" height="20" rx="3" fill="#0f172a"/>
          <rect x="142" y="106" width="12" height="20" fill="#0f172a"/>
          <rect x="158" y="106" width="6" height="20" fill="#0f172a"/>
          <path d="M144 98 C144 82, 132 80, 134 64" fill="none" stroke="#0f172a" stroke-width="5" stroke-linecap="round"/>
          <path d="M158 96 C158 76, 146 74, 150 56" fill="none" stroke="#0f172a" stroke-width="5" stroke-linecap="round"/>
          ${ring}</svg>`,
        proibido_som_alto: `<svg viewBox="0 0 200 200">
          <rect x="52" y="60" width="60" height="84" rx="6" fill="#0f172a"/>
          <circle cx="82" cy="82" r="12" fill="#ffffff"/>
          <circle cx="82" cy="118" r="18" fill="#ffffff"/>
          <circle cx="82" cy="118" r="8" fill="#0f172a"/>
          <path d="M122 82 A28 28 0 0 1 122 122" fill="none" stroke="#0f172a" stroke-width="7" stroke-linecap="round"/>
          <path d="M134 68 A44 44 0 0 1 134 136" fill="none" stroke="#0f172a" stroke-width="7" stroke-linecap="round"/>
          ${ring}</svg>`,
        proibido_pets: `<svg viewBox="0 0 200 200">
          <ellipse cx="100" cy="122" rx="28" ry="22" fill="#0f172a"/>
          <ellipse cx="62" cy="80" rx="11" ry="14" fill="#0f172a"/>
          <ellipse cx="86" cy="64" rx="11" ry="14" fill="#0f172a"/>
          <ellipse cx="114" cy="64" rx="11" ry="14" fill="#0f172a"/>
          <ellipse cx="138" cy="80" rx="11" ry="14" fill="#0f172a"/>
          ${ring}</svg>`,
        atencao: `<svg viewBox="0 0 200 200">
          <polygon points="100,20 180,172 20,172" fill="#eab308" stroke="#0f172a" stroke-width="11" stroke-linejoin="round"/>
          <rect x="91" y="68" width="18" height="56" rx="6" fill="#0f172a"/>
          <circle cx="100" cy="144" r="10" fill="#0f172a"/></svg>`,
        info: `<svg viewBox="0 0 200 200">
          <circle cx="100" cy="100" r="84" fill="#2563eb"/>
          <circle cx="100" cy="58" r="12" fill="#ffffff"/>
          <rect x="88" y="84" width="24" height="68" rx="8" fill="#ffffff"/></svg>`,
        wifi: `<svg viewBox="0 0 200 200">
          <circle cx="100" cy="100" r="84" fill="#2563eb"/>
          <path d="M52 84 A68 68 0 0 1 148 84" fill="none" stroke="#ffffff" stroke-width="11" stroke-linecap="round"/>
          <path d="M68 104 A45 45 0 0 1 132 104" fill="none" stroke="#ffffff" stroke-width="11" stroke-linecap="round"/>
          <path d="M84 124 A22 22 0 0 1 116 124" fill="none" stroke="#ffffff" stroke-width="11" stroke-linecap="round"/>
          <circle cx="100" cy="142" r="9" fill="#ffffff"/></svg>`,
        permitido_check: `<svg viewBox="0 0 200 200">
          <circle cx="100" cy="100" r="84" fill="#16a34a"/>
          <polyline points="60,104 90,134 144,70" fill="none" stroke="#ffffff" stroke-width="17" stroke-linecap="round" stroke-linejoin="round"/></svg>`,
      };
      return icons[iconType] || '';
    }

    function renderPreview() {
      const s = STATE.settings;
      const c = STATE.content;
      const m = STATE.meta;
      const items = STATE.items || [];
      const isLandscape = (Number(s.width_mm) || 1200) >= (Number(s.height_mm) || 800);
      const layout = s.layout || 'promo';

      if (layout === 'placa') {
        const iconType = c.sign_icon || 'proibido_comer_beber';
        const iconPos = s.sign_icon_pos || (isLandscape ? 'right' : 'top');
        const textAlign = s.sign_text_align || 'center';
        const placaTheme = s.placa_theme || 'light';
        const hasIcon = iconType && iconType !== 'nenhum' && iconPos !== 'none';
        const headerTxt = (c.sign_header ?? 'AVISO').trim();
        const msgTxt = c.body_text || 'PROIBIDO\nO CONSUMO DE\nMARMITA\nNESTE LOCAL';
        const sheet = document.getElementById('sheet-banner');
        sheet.innerHTML = `
          ${renderCropMarksHTML()}
          <div class="banner-trim-box">
            <div class="placa-wrap" style="background:${placaTheme === 'dark' ? '#081526' : '#ffffff'};color:${placaTheme === 'dark' ? '#ffffff' : '#0f172a'};">
              <div class="placa-border">
                ${headerTxt ? `<div class="placa-header">${headerTxt}</div>` : ''}
                <div class="placa-body pos-${iconPos}">
                  <div class="placa-text-col" style="text-align:${textAlign};">
                    <div class="placa-msg">${msgTxt}</div>
                    ${c.subheadline ? `<div class="placa-sub">${c.subheadline}</div>` : ''}
                  </div>
                  ${hasIcon ? `<div class="placa-icon-col">${renderPlacaIconSVG(iconType)}</div>` : ''}
                </div>
                ${s.show_logo ? `<div class="placa-footer-brand">${m.brand_main || 'ARENA'} ${m.brand_accent || 'JUVENAL'}</div>` : ''}
              </div>
            </div>
          </div>
        `;
        applyScale();
        sheet.style.background = placaTheme === 'dark' ? '#081526' : '#ffffff';
        sheet.style.setProperty('--icon-scale', String(s.sign_icon_scale || 1.0));
        return;
      }

      let bodyHTML = '';
      if (layout === 'promo') {
        const twoCol = !c.show_price_badge && isLandscape && items.length > 5;
        bodyHTML = `
          <div class="b-hero">
            ${c.headline ? `<div class="b-headline">${c.headline}</div>` : ''}
            ${c.subheadline ? `<div class="b-subheadline">${c.subheadline}</div>` : ''}
          </div>
          <div class="b-body ${isLandscape ? '' : 'vertical'}">
            ${c.show_price_badge && c.price_value ? `
              <div class="b-card b-price-box">
                ${c.price_label ? `<div class="b-price-label">${c.price_label}</div>` : ''}
                <div class="b-price-value">${c.price_value}</div>
              </div>
            ` : ''}
            ${items.length > 0 ? `
              <div class="b-card b-items-box">
                <div class="b-items-grid ${twoCol ? 'cols-2' : ''}">
                  ${items.map(renderItemHTML).join('')}
                </div>
              </div>
            ` : ''}
          </div>
        `;
      } else if (layout === 'almoco') {
        const cols = Math.min(Math.max(items.length, 1), isLandscape ? 3 : 2);
        bodyHTML = `
          <div class="b-hero">
            ${c.headline ? `<div class="b-headline">${c.headline}</div>` : ''}
            ${c.subheadline ? `<div class="b-subheadline">${c.subheadline}</div>` : ''}
          </div>
          <div class="b-cards-grid" style="grid-template-columns: repeat(${cols}, minmax(0, 1fr));">
            ${items.map(it => `
              <div class="b-card b-big-card">
                <div class="b-big-card-title">${it.name || ''}</div>
                ${it.price ? `<div class="b-big-card-price">${it.price}</div>` : ''}
                ${it.desc ? `<div class="b-big-card-desc">${it.desc}</div>` : ''}
              </div>
            `).join('')}
          </div>
        `;
      } else if (layout === 'aviso') {
        const headlineUpper = String(c.headline || '').trim().toUpperCase();
        const lines = String(c.body_text || '')
          .split('\n')
          .map(ln => ln.trim())
          .filter(ln => ln && ln.toUpperCase() !== headlineUpper);
        const iconType = c.sign_icon || 'nenhum';
        const iconPos = s.notice_icon_pos || 'right';
        const textAlign = s.notice_text_align || 'center';
        const hasIcon = iconType && iconType !== 'nenhum' && iconPos !== 'none' && (iconType !== 'custom' || !!(STATE.assets && STATE.assets.sign_custom_icon));
        bodyHTML = `
          <div class="b-hero">
            ${c.headline ? `<div class="b-headline" style="color:var(--accent-color, #f59e0b);">${c.headline}</div>` : ''}
            ${c.subheadline ? `<div class="b-subheadline" style="color:#ffffff;">${c.subheadline}</div>` : ''}
          </div>
          <div class="b-notice-wrap ${hasIcon ? 'icon-' + iconPos : ''}">
            <div class="b-card b-notice-box ${textAlign === 'left' ? 'align-left' : ''}">
              ${lines.map(ln => {
                const isBullet = ln.startsWith('•') || ln.startsWith('-');
                return `<div class="b-notice-line ${isBullet ? 'bullet' : ''}">${ln}</div>`;
              }).join('')}
              ${c.highlight_note ? `<div class="b-notice-highlight">${c.highlight_note}</div>` : ''}
            </div>
            ${hasIcon ? `<div class="b-notice-icon-card">${renderPlacaIconSVG(iconType)}</div>` : ''}
          </div>
        `;
      } else {
        const twoCol = isLandscape && items.length > 6;
        bodyHTML = `
          <div class="b-hero">
            ${c.headline ? `<div class="b-headline md">${c.headline}</div>` : ''}
            ${c.subheadline ? `<div class="b-subheadline">${c.subheadline}</div>` : ''}
          </div>
          <div class="b-card b-items-box">
            <div class="b-items-grid ${twoCol ? 'cols-2' : ''}">
              ${items.map(renderItemHTML).join('')}
            </div>
          </div>
        `;
      }

      const footerHTML = s.show_footer ? `
        <div class="b-card b-footer">
          ${m.delivery ? `<div class="b-footer-item"><span class="b-footer-lbl">Delivery:</span><span class="b-footer-val">${m.delivery}</span></div>` : ''}
          ${m.instagram ? `<div class="b-footer-item"><span class="b-footer-lbl">Instagram:</span><span class="b-footer-val">${m.instagram}</span></div>` : ''}
          ${m.wifi ? `<div class="b-footer-item"><span class="b-footer-lbl">Wi-Fi:</span><span class="b-footer-val">${m.wifi}</span></div>` : ''}
          ${c.footer_note ? `<div class="b-footer-item"><span class="b-footer-note">${c.footer_note}</span></div>` : ''}
        </div>
      ` : '';

      document.getElementById('sheet-banner').innerHTML = `
        ${renderCropMarksHTML()}
        <div class="banner-trim-box">
          <div class="banner-frame">
            <header class="b-header">
              <div class="b-brand">
                ${s.show_logo && STATE.assets && STATE.assets.logo ? `<img class="b-logo" src="${STATE.assets.logo}" alt="Logo">` : ''}
                <div class="b-brand-name">${m.brand_main || 'ARENA'} <span>${m.brand_accent || 'JUVENAL'}</span></div>
              </div>
              ${c.badge ? `<div class="b-badge">${c.badge}</div>` : ''}
            </header>
            ${bodyHTML}
            ${footerHTML}
          </div>
        </div>
      `;

      applyScale();
    }

    init();
  </script>
</body>
</html>
"""


def build_all():
    cardapio_data = {}
    if os.path.exists("cardapio_data.json"):
        with open("cardapio_data.json", "r", encoding="utf-8") as f:
            cardapio_data = json.load(f)

    if os.path.exists("banner_data.json"):
        with open("banner_data.json", "r", encoding="utf-8") as f:
            banner_data = json.load(f)
    else:
        banner_data = get_default_banner_data(cardapio_data)
        with open("banner_data.json", "w", encoding="utf-8") as f:
            json.dump(banner_data, f, ensure_ascii=False, indent=2)

    with open("studio_home.html", "w", encoding="utf-8") as f:
        f.write(HOME_HTML)

    banner_html = BANNER_STUDIO_HTML.replace(
        "__INITIAL_BANNER_DATA__", json.dumps(banner_data, ensure_ascii=False)
    )
    with open("sistema_banner.html", "w", encoding="utf-8") as f:
        f.write(banner_html)

    print("studio_home.html and sistema_banner.html created successfully!")


if __name__ == "__main__":
    build_all()
