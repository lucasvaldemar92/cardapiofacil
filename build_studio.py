import json
import os

with open("cardapio_data.json", "r", encoding="utf-8") as f:
    initial_data = json.load(f)

initial_data_json = json.dumps(initial_data, ensure_ascii=False)

studio_html = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Arena Juvenal — Studio Gerador de Cardápios (Gráfica & PDF)</title>
  <style id="dynamic-page-style">
    @page {
      size: 426mm 303mm;
      margin: 0;
    }
  </style>
  <style>
    :root {
      --ui-bg: #0b1120;
      --ui-panel: #111827;
      --ui-card: #1e293b;
      --ui-border: #334155;
      --ui-text: #f8fafc;
      --ui-muted: #94a3b8;
      --ui-accent: #22c55e;
      --ui-accent-hover: #16a34a;
    }

    * {
      box-sizing: border-box;
      margin: 0;
      padding: 0;
      -webkit-print-color-adjust: exact !important;
      print-color-adjust: exact !important;
    }

    body {
      font-family: 'Segoe UI', system-ui, -apple-system, sans-serif;
      background-color: var(--ui-bg);
      color: var(--ui-text);
      height: 100vh;
      overflow: hidden;
      display: flex;
      flex-direction: column;
    }

    /* =========================================================================
       TOP BAR DA APLICAÇÃO
       ========================================================================= */
    .app-topbar {
      height: 60px;
      background: #090e1a;
      border-bottom: 1px solid var(--ui-border);
      display: flex;
      align-items: center;
      justify-content: space-between;
      padding: 0 20px;
      flex-shrink: 0;
      z-index: 20;
    }

    .app-brand {
      display: flex;
      align-items: center;
      gap: 12px;
    }

    .app-brand img {
      width: 38px;
      height: 38px;
      border-radius: 50%;
      border: 2px solid var(--ui-accent);
    }

    .app-brand-title {
      font-size: 17px;
      font-weight: 800;
      letter-spacing: 0.5px;
      color: #fff;
    }

    .app-brand-sub {
      font-size: 12px;
      color: var(--ui-accent);
      font-weight: 600;
    }

    .app-actions {
      display: flex;
      align-items: center;
      gap: 10px;
    }

    .btn {
      display: inline-flex;
      align-items: center;
      gap: 7px;
      padding: 8px 15px;
      border-radius: 7px;
      font-size: 13px;
      font-weight: 700;
      cursor: pointer;
      border: 1px solid var(--ui-border);
      background: var(--ui-card);
      color: var(--ui-text);
      transition: all 0.15s ease;
    }

    .btn:hover {
      background: #283548;
      border-color: #475569;
    }

    .btn-primary {
      background: linear-gradient(135deg, #22c55e 0%, #15803d 100%);
      border-color: #22c55e;
      color: #ffffff;
      box-shadow: 0 2px 10px rgba(34, 197, 94, 0.3);
    }

    .btn-primary:hover {
      background: linear-gradient(135deg, #16a34a 0%, #14532d 100%);
      border-color: #4ade80;
    }

    .btn-sm {
      padding: 5px 10px;
      font-size: 12px;
    }

    .btn-danger {
      background: rgba(239, 68, 68, 0.15);
      border-color: rgba(239, 68, 68, 0.4);
      color: #fca5a5;
    }

    .btn-danger:hover {
      background: rgba(239, 68, 68, 0.3);
    }

    /* =========================================================================
       WORKSPACE PRINCIPAL (SIDEBAR EDITOR + PREVIEW AO VIVO)
       ========================================================================= */
    .app-workspace {
      display: flex;
      flex: 1;
      min-height: 0;
      overflow: hidden;
    }

    .editor-sidebar {
      width: 470px;
      background: var(--ui-panel);
      border-right: 1px solid var(--ui-border);
      display: flex;
      flex-direction: column;
      flex-shrink: 0;
      min-height: 0;
    }

    .editor-nav {
      display: flex;
      flex-wrap: wrap;
      gap: 4px;
      padding: 10px 12px;
      background: #0d1322;
      border-bottom: 1px solid var(--ui-border);
    }

    .nav-tab {
      padding: 6px 10px;
      font-size: 11.5px;
      font-weight: 700;
      border-radius: 6px;
      background: transparent;
      color: var(--ui-muted);
      border: 1px solid transparent;
      cursor: pointer;
      transition: all 0.15s;
    }

    .nav-tab:hover {
      color: #fff;
      background: rgba(255, 255, 255, 0.05);
    }

    .nav-tab.active {
      background: rgba(34, 197, 94, 0.15);
      color: #4ade80;
      border-color: rgba(34, 197, 94, 0.4);
    }

    .editor-body {
      flex: 1;
      overflow-y: auto;
      padding: 16px;
      display: flex;
      flex-direction: column;
      gap: 14px;
    }

    .editor-section-title {
      font-size: 14px;
      font-weight: 800;
      text-transform: uppercase;
      letter-spacing: 0.6px;
      color: #4ade80;
      margin-bottom: 4px;
      display: flex;
      justify-content: space-between;
      align-items: center;
    }

    .form-card {
      background: var(--ui-card);
      border: 1px solid var(--ui-border);
      border-radius: 8px;
      padding: 12px;
      display: flex;
      flex-direction: column;
      gap: 10px;
    }

    .form-grid-2 {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 10px;
    }

    .form-grid-3 {
      display: grid;
      grid-template-columns: 1fr 1fr 1fr;
      gap: 8px;
    }

    .field-group {
      display: flex;
      flex-direction: column;
      gap: 4px;
    }

    .field-group label {
      font-size: 11px;
      font-weight: 700;
      color: var(--ui-muted);
      text-transform: uppercase;
    }

    .field-input, .field-select {
      background: #0f172a;
      border: 1px solid #334155;
      color: #fff;
      padding: 7px 10px;
      border-radius: 6px;
      font-size: 13px;
      font-family: inherit;
      width: 100%;
    }

    .field-input:focus, .field-select:focus {
      outline: none;
      border-color: var(--ui-accent);
    }

    .item-editor-card {
      background: #162032;
      border: 1px solid #293548;
      border-radius: 7px;
      padding: 9px 10px;
      display: flex;
      flex-direction: column;
      gap: 6px;
    }

    .item-editor-top {
      display: grid;
      grid-template-columns: 52px 1fr 88px auto;
      gap: 6px;
      align-items: center;
    }

    .item-editor-top.no-num {
      grid-template-columns: 1fr 110px auto;
    }

    .item-actions {
      display: flex;
      gap: 3px;
      align-items: center;
    }

    .btn-icon {
      padding: 5px 7px;
      font-size: 11px;
      line-height: 1;
    }

    /* =========================================================================
       ÁREA DE PREVIEW AO VIVO
       ========================================================================= */
    .preview-stage {
      flex: 1;
      background: radial-gradient(circle at center, #1e293b 0%, #090d16 100%);
      display: flex;
      flex-direction: column;
      overflow: hidden;
      position: relative;
    }

    .preview-toolbar {
      height: 46px;
      background: rgba(15, 23, 42, 0.85);
      backdrop-filter: blur(8px);
      border-bottom: 1px solid var(--ui-border);
      display: flex;
      align-items: center;
      justify-content: space-between;
      padding: 0 20px;
      font-size: 12.5px;
      color: var(--ui-muted);
      flex-shrink: 0;
    }

    .preview-toolbar-controls {
      display: flex;
      align-items: center;
      gap: 12px;
    }

    .badge-spec {
      background: rgba(34, 197, 94, 0.14);
      color: #4ade80;
      border: 1px solid rgba(34, 197, 94, 0.35);
      padding: 3px 9px;
      border-radius: 999px;
      font-weight: 700;
      font-size: 11.5px;
    }

    .preview-scroll {
      flex: 1;
      overflow: auto;
      padding: 32px;
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 36px;
    }

    .page-wrapper {
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 8px;
    }

    .page-label {
      font-size: 12px;
      font-weight: 800;
      text-transform: uppercase;
      letter-spacing: 1px;
      color: #94a3b8;
      background: rgba(15, 23, 42, 0.9);
      padding: 4px 12px;
      border-radius: 999px;
      border: 1px solid #334155;
    }

    .scale-container {
      transform-origin: top center;
      box-shadow: 0 25px 60px rgba(0, 0, 0, 0.75), 0 0 0 1px rgba(255, 255, 255, 0.08);
      transition: width 0.2s, height 0.2s;
    }

    /* =========================================================================
       ESTILO DO CARDÁPIO (DARK PREMIUM ESPORTIVO - ESCALÁVEL EM MM)
       ========================================================================= */
    .menu-sheet {
      position: relative;
      width: calc((var(--w-mm, 420) + var(--bleed-mm, 3) * 2) * 1mm);
      height: calc((var(--h-mm, 297) + var(--bleed-mm, 3) * 2) * 1mm);
      padding: calc(var(--bleed-mm, 3) * 1mm);
      background-color: var(--bg-primary, #060d18);
      background-image:
        radial-gradient(circle at 12% 8%, rgba(34, 197, 94, 0.09) 0%, transparent 40%),
        radial-gradient(circle at 88% 92%, rgba(56, 189, 248, 0.07) 0%, transparent 42%);
      color: #ffffff;
      font-family: 'Segoe UI', Arial, sans-serif;
      overflow: hidden;
      page-break-after: always;
      break-after: page;
    }

    .menu-sheet:last-child {
      page-break-after: auto;
      break-after: auto;
    }

    /* Área útil interna (Trim Box) */
    .menu-trim-box {
      width: 100%;
      height: 100%;
      padding: calc(8.5mm * var(--s, 1)) calc(12.5mm * var(--s, 1)) calc(6.5mm * var(--s, 1)) calc(12.5mm * var(--s, 1));
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      position: relative;
      z-index: 2;
    }

    /* Marcas de Corte Profissionais nos 4 cantos */
    .crop-marks {
      position: absolute;
      inset: 0;
      pointer-events: none;
      z-index: 10;
    }

    .crop-mark {
      position: absolute;
      width: calc(var(--bleed-mm, 3) * 1mm + 4mm);
      height: calc(var(--bleed-mm, 3) * 1mm + 4mm);
    }

    .crop-mark::before, .crop-mark::after {
      content: "";
      position: absolute;
      background: rgba(255, 255, 255, 0.55);
    }

    /* Top-Left */
    .crop-tl { top: 0; left: 0; }
    .crop-tl::before { top: calc(var(--bleed-mm, 3) * 1mm); left: 0; width: calc(var(--bleed-mm, 3) * 1mm - 0.8mm); height: 0.25mm; }
    .crop-tl::after  { left: calc(var(--bleed-mm, 3) * 1mm); top: 0; height: calc(var(--bleed-mm, 3) * 1mm - 0.8mm); width: 0.25mm; }

    /* Top-Right */
    .crop-tr { top: 0; right: 0; }
    .crop-tr::before { top: calc(var(--bleed-mm, 3) * 1mm); right: 0; width: calc(var(--bleed-mm, 3) * 1mm - 0.8mm); height: 0.25mm; }
    .crop-tr::after  { right: calc(var(--bleed-mm, 3) * 1mm); top: 0; height: calc(var(--bleed-mm, 3) * 1mm - 0.8mm); width: 0.25mm; }

    /* Bottom-Left */
    .crop-bl { bottom: 0; left: 0; }
    .crop-bl::before { bottom: calc(var(--bleed-mm, 3) * 1mm); left: 0; width: calc(var(--bleed-mm, 3) * 1mm - 0.8mm); height: 0.25mm; }
    .crop-bl::after  { left: calc(var(--bleed-mm, 3) * 1mm); bottom: 0; height: calc(var(--bleed-mm, 3) * 1mm - 0.8mm); width: 0.25mm; }

    /* Bottom-Right */
    .crop-br { bottom: 0; right: 0; }
    .crop-br::before { bottom: calc(var(--bleed-mm, 3) * 1mm); right: 0; width: calc(var(--bleed-mm, 3) * 1mm - 0.8mm); height: 0.25mm; }
    .crop-br::after  { right: calc(var(--bleed-mm, 3) * 1mm); bottom: 0; height: calc(var(--bleed-mm, 3) * 1mm - 0.8mm); width: 0.25mm; }

    /* Cabeçalho do Cardápio (Editorial Limpo) */
    .menu-header {
      display: flex;
      justify-content: space-between;
      align-items: flex-end;
      padding-bottom: calc(8px * var(--s, 1));
      margin-bottom: calc(10px * var(--s, 1));
      border-bottom: calc(2.5px * var(--s, 1)) solid var(--accent-color, #f59e0b);
      position: relative;
      flex-shrink: 0;
    }

    .menu-brand-wrap {
      display: flex;
      align-items: center;
      gap: calc(12px * var(--s, 1));
    }

    .menu-logo {
      width: calc(44px * var(--s, 1));
      height: calc(44px * var(--s, 1));
      border-radius: 50%;
      border: calc(2px * var(--s, 1)) solid var(--accent-color, #f59e0b);
      object-fit: cover;
      background: #071936;
    }

    .menu-brand-text {
      display: flex;
      flex-direction: column;
      align-items: flex-start;
      gap: calc(3px * var(--s, 1));
    }

    .menu-brand-title {
      font-size: calc(31px * var(--s, 1) * var(--f-scale, 1));
      font-weight: 900;
      letter-spacing: calc(1.8px * var(--s, 1));
      text-transform: uppercase;
      color: #ffffff;
      line-height: 1;
    }

    .menu-brand-title span {
      color: #ffffff;
    }

    .menu-brand-badge {
      font-size: calc(11.5px * var(--s, 1) * var(--f-scale, 1));
      font-weight: 800;
      text-transform: uppercase;
      letter-spacing: calc(2.2px * var(--s, 1));
      color: var(--accent-color, #f59e0b);
      background: transparent;
      border: none;
      padding: 0;
      line-height: 1;
    }

    .menu-contacts {
      display: flex;
      flex-direction: column;
      gap: calc(4px * var(--s, 1));
      align-items: flex-end;
    }

    .contact-pill {
      display: flex;
      align-items: baseline;
      gap: calc(6px * var(--s, 1));
      background: transparent;
      border: none;
      padding: 0;
      font-size: calc(14px * var(--s, 1) * var(--f-scale, 1));
      font-weight: 800;
      color: #ffffff;
      line-height: 1.15;
    }

    .contact-pill .label {
      color: var(--accent-color, #f59e0b);
      font-weight: 900;
      font-size: calc(13px * var(--s, 1) * var(--f-scale, 1));
      text-transform: uppercase;
      letter-spacing: calc(0.6px * var(--s, 1));
    }

    .contact-pill .val {
      color: #f8fafc;
      font-weight: 800;
    }

    /* Faixas Superiores e Inferiores (Porções / Adicionais / Almoço / Conectividade) */
    .menu-band-card {
      background: transparent;
      border-radius: 0;
      padding: 0;
      border: none;
      margin-bottom: calc(10px * var(--s, 1));
      flex-shrink: 0;
      box-shadow: none;
    }

    .menu-band-card.bottom-band {
      margin-top: calc(8px * var(--s, 1));
      margin-bottom: calc(6px * var(--s, 1));
    }

    .menu-band-card.lunch-highlight-bar {
      background: var(--bg-card, #122036);
      border: calc(1.5px * var(--s, 1)) solid var(--accent-color, #f59e0b);
      border-radius: calc(4px * var(--s, 1));
      padding: calc(7px * var(--s, 1)) calc(14px * var(--s, 1));
      margin-bottom: calc(10px * var(--s, 1));
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: calc(16px * var(--s, 1));
    }

    .lunch-bar-title {
      display: inline-flex;
      align-items: baseline;
      gap: calc(6px * var(--s, 1));
      white-space: nowrap;
      flex-shrink: 0;
    }

    .lunch-bar-title .l-main {
      font-size: calc(13.5px * var(--s, 1) * var(--f-scale, 1));
      font-weight: 900;
      color: var(--accent-color, #f59e0b);
      text-transform: uppercase;
      letter-spacing: calc(0.8px * var(--s, 1));
    }

    .lunch-bar-title .l-sub {
      font-size: calc(11.5px * var(--s, 1) * var(--f-scale, 1));
      font-weight: 700;
      color: #cbd5e1;
      text-transform: uppercase;
    }

    .lunch-bar-items {
      display: flex;
      align-items: center;
      justify-content: space-between;
      flex: 1;
      gap: calc(14px * var(--s, 1));
      flex-wrap: nowrap;
    }

    .lunch-bar-item {
      display: inline-flex;
      align-items: baseline;
      gap: calc(6px * var(--s, 1));
      white-space: nowrap;
    }

    .lunch-bar-item .m-name {
      font-size: calc(13px * var(--s, 1) * var(--f-scale, 1));
      font-weight: 800;
      color: #ffffff;
    }

    .lunch-bar-item .m-price {
      font-size: calc(13.5px * var(--s, 1) * var(--f-scale, 1));
      font-weight: 900;
      color: var(--price-color, #fbbf24);
    }

    .menu-band-card.connectivity-bar {
      background: var(--bg-card, #122036);
      border-top: 1px solid #243b5e;
      border-bottom: 1px solid #243b5e;
      padding: calc(7px * var(--s, 1)) calc(14px * var(--s, 1));
      display: flex;
      align-items: center;
      margin-top: calc(8px * var(--s, 1));
      margin-bottom: calc(5px * var(--s, 1));
    }

    .connectivity-bar-items {
      width: 100%;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: calc(20px * var(--s, 1));
    }

    .connectivity-bar-item {
      display: inline-flex;
      align-items: center;
      gap: calc(6px * var(--s, 1));
      white-space: nowrap;
      line-height: 1;
    }

    .connectivity-bar-item .c-label {
      font-size: calc(12px * var(--s, 1) * var(--f-scale, 1));
      font-weight: 800;
      color: var(--accent-color, #f59e0b);
      text-transform: uppercase;
      letter-spacing: calc(0.5px * var(--s, 1));
    }

    .connectivity-bar-item .c-val {
      font-size: calc(13px * var(--s, 1) * var(--f-scale, 1));
      font-weight: 800;
      color: #f8fafc;
      text-transform: uppercase;
    }

    .band-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      background: var(--bg-card, #122036);
      border-bottom: 1px solid #243b5e;
      padding: calc(5px * var(--s, 1)) calc(10px * var(--s, 1));
      margin-bottom: calc(6px * var(--s, 1));
      border-radius: calc(3px * var(--s, 1));
    }

    .band-title-wrap {
      display: flex;
      align-items: center;
      gap: calc(8px * var(--s, 1));
    }

    .band-marker {
      width: calc(4px * var(--s, 1));
      height: calc(15px * var(--s, 1));
      background: var(--accent-color, #f59e0b);
      border-radius: calc(1.5px * var(--s, 1));
      display: inline-block;
      flex-shrink: 0;
    }

    .band-title {
      font-size: calc(14.5px * var(--s, 1) * var(--f-scale, 1));
      font-weight: 900;
      text-transform: uppercase;
      color: #ffffff;
      letter-spacing: calc(1px * var(--s, 1));
    }

    .band-subtitle {
      font-size: calc(12px * var(--s, 1) * var(--f-scale, 1));
      font-weight: 800;
      color: #cbd5e1;
      background: transparent;
      padding: 0;
      border: none;
      text-transform: uppercase;
      letter-spacing: calc(0.6px * var(--s, 1));
    }

    .grid-4col {
      display: grid;
      grid-template-columns: repeat(4, minmax(0, 1fr));
      column-gap: calc(26px * var(--s, 1));
      row-gap: calc(4px * var(--s, 1));
    }

    .grid-3col-band {
      display: grid;
      grid-template-columns: repeat(3, minmax(0, 1fr));
      column-gap: calc(24px * var(--s, 1));
      row-gap: calc(4px * var(--s, 1));
    }

    .menu-band-card.combos-band {
      margin-top: 0;
      margin-bottom: calc(10px * var(--s, 1));
    }

    .grid-3col-combos {
      display: grid;
      grid-template-columns: repeat(3, minmax(0, 1fr));
      column-gap: calc(24px * var(--s, 1));
      align-items: start;
      padding: 0 calc(4px * var(--s, 1));
    }

    .grid-4col-adds {
      display: grid;
      grid-template-columns: repeat(4, minmax(0, 1fr));
      column-gap: calc(24px * var(--s, 1));
      align-items: start;
      padding: 0 calc(4px * var(--s, 1));
    }

    .combos-col {
      display: flex;
      flex-direction: column;
      gap: calc(3.5px * var(--s, 1));
      min-width: 0;
      overflow: hidden;
    }

    .col-items.col-items-stacked {
      flex: 0 0 auto;
    }

    .col-header.sub-section-header {
      margin-top: calc(14px * var(--s, 1));
      margin-bottom: calc(7px * var(--s, 1));
    }

    .col-header.sub-section-header.combos-sub-header {
      margin-top: calc(10px * var(--s, 1));
      margin-bottom: calc(6px * var(--s, 1));
    }

    .col-title-group {
      display: flex;
      align-items: baseline;
      gap: calc(7px * var(--s, 1));
      min-width: 0;
      flex-wrap: nowrap;
    }

    .col-inline-sub {
      font-size: calc(10.5px * var(--s, 1) * var(--f-scale, 1));
      font-weight: 700;
      text-transform: uppercase;
      color: #94a3b8;
      background: transparent;
      border: none;
      padding: 0;
      white-space: nowrap;
      letter-spacing: calc(0.4px * var(--s, 1));
    }

    /* 3 Colunas Principais (Editorial Limpo sem caixas pesadas) */
    .menu-columns-3 {
      display: grid;
      grid-template-columns: repeat(3, minmax(0, 1fr));
      gap: calc(20px * var(--s, 1));
      flex: 1;
      min-height: 0;
    }

    .menu-col-card {
      background: transparent;
      border-radius: 0;
      padding: 0;
      border: none;
      height: 100%;
      min-width: 0;
      overflow: hidden;
      display: flex;
      flex-direction: column;
      box-shadow: none;
    }

    .col-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      background: var(--bg-card, #122036);
      border-bottom: 1px solid #243b5e;
      padding: calc(5px * var(--s, 1)) calc(10px * var(--s, 1));
      margin-bottom: calc(7px * var(--s, 1));
      border-radius: calc(3px * var(--s, 1));
      flex-shrink: 0;
    }

    .col-title {
      font-size: calc(14.5px * var(--s, 1) * var(--f-scale, 1));
      font-weight: 900;
      text-transform: uppercase;
      color: #ffffff;
      letter-spacing: calc(0.9px * var(--s, 1));
      display: flex;
      align-items: center;
      gap: calc(8px * var(--s, 1));
      white-space: nowrap;
    }

    .col-count {
      font-size: calc(11px * var(--s, 1) * var(--f-scale, 1));
      font-weight: 800;
      color: #cbd5e1;
      background: transparent;
      padding: 0;
      text-transform: uppercase;
      letter-spacing: calc(0.5px * var(--s, 1));
      white-space: nowrap;
    }

    .col-items {
      display: flex;
      flex-direction: column;
      justify-content: flex-start;
      flex: 1;
      gap: calc(var(--line-gap, 7) * 1px * var(--s, 1));
      padding: 0 calc(4px * var(--s, 1));
    }

    .col-items.compact-list {
      gap: calc(2.2px * var(--s, 1));
    }

    .m-item {
      display: flex;
      flex-direction: column;
      justify-content: center;
      min-width: 0;
    }

    .m-row {
      display: flex;
      justify-content: space-between;
      align-items: baseline;
      gap: calc(4px * var(--s, 1));
      width: 100%;
      min-width: 0;
      font-size: calc(14px * var(--s, 1) * var(--f-scale, 1));
    }

    .adds-band .m-row {
      font-size: calc(13.2px * var(--s, 1) * var(--f-scale, 1));
    }

    .compact-list .m-row {
      font-size: calc(12.2px * var(--s, 1) * var(--f-scale, 1));
    }

    .m-left {
      display: flex;
      align-items: baseline;
      min-width: 0;
      flex: 0 1 auto;
    }

    .m-num {
      display: inline-block;
      color: #ffffff;
      font-weight: 900;
      font-size: calc(13.6px * var(--s, 1) * var(--f-scale, 1));
      margin-right: calc(5px * var(--s, 1));
      flex-shrink: 0;
      font-variant-numeric: tabular-nums;
    }

    .m-name {
      font-weight: 800;
      color: #ffffff;
      text-transform: uppercase;
      white-space: normal;
      overflow-wrap: break-word;
      line-height: 1.15;
    }

    .m-dots {
      flex: 1 0 calc(8px * var(--s, 1));
      border-bottom: 1px dashed rgba(148, 163, 184, 0.3);
      margin: 0 calc(6px * var(--s, 1));
      min-width: calc(6px * var(--s, 1));
    }

    .m-price {
      font-weight: 900;
      color: var(--price-color, #fbbf24);
      font-size: calc(14.4px * var(--s, 1) * var(--f-scale, 1));
      white-space: nowrap;
      flex-shrink: 0;
      font-variant-numeric: tabular-nums;
      display: inline-flex;
      justify-content: space-between;
      align-items: baseline;
      gap: calc(5px * var(--s, 1));
      min-width: calc(76px * var(--s, 1) * var(--f-scale, 1));
    }

    .m-price .p-cur {
      text-align: left;
      flex-shrink: 0;
    }

    .m-price .p-val {
      text-align: right;
      flex: 1;
    }

    .adds-band .m-price {
      font-size: calc(13.6px * var(--s, 1) * var(--f-scale, 1));
      min-width: calc(64px * var(--s, 1) * var(--f-scale, 1));
    }

    .compact-list .m-price {
      font-size: calc(12.8px * var(--s, 1) * var(--f-scale, 1));
      min-width: calc(66px * var(--s, 1) * var(--f-scale, 1));
    }

    .m-desc {
      font-size: calc(10.2px * var(--s, 1) * var(--f-scale, 1));
      color: #94a3b8;
      font-weight: 600;
      margin-top: calc(1px * var(--s, 1));
      line-height: 1.15;
      text-transform: uppercase;
      padding-left: calc(2px * var(--s, 1));
      white-space: normal;
    }

    /* Sub-bloco de Polpas e QR Code Wi-Fi na Coluna de Sucos */
    .polpas-box {
      background: rgba(18, 32, 54, 0.65);
      border: 1px solid #243b5e;
      border-radius: calc(4px * var(--s, 1));
      padding: calc(9px * var(--s, 1)) calc(12px * var(--s, 1));
      margin-top: calc(12px * var(--s, 1));
    }

    .polpas-title {
      font-size: calc(11.5px * var(--s, 1) * var(--f-scale, 1));
      font-weight: 900;
      color: var(--accent-color, #f59e0b);
      text-transform: uppercase;
      letter-spacing: calc(0.8px * var(--s, 1));
      margin-bottom: calc(7px * var(--s, 1));
      border-bottom: 1px solid #243b5e;
      padding-bottom: calc(4px * var(--s, 1));
    }

    .polpas-grid {
      display: grid;
      grid-template-columns: 1fr 1fr;
      column-gap: calc(14px * var(--s, 1));
      row-gap: calc(5px * var(--s, 1));
    }

    .polpa-item {
      font-size: calc(12px * var(--s, 1) * var(--f-scale, 1));
      font-weight: 700;
      color: #e2e8f0;
      display: flex;
      align-items: center;
    }

    .polpa-item::before {
      content: "•";
      color: var(--accent-color, #f59e0b);
      margin-right: calc(6px * var(--s, 1));
      font-size: calc(14px * var(--s, 1));
    }

    .wifi-qr-card {
      margin-top: calc(10px * var(--s, 1));
      background: rgba(6, 13, 24, 0.75);
      border: 1px solid #26436e;
      border-radius: calc(6px * var(--s, 1));
      padding: calc(8px * var(--s, 1)) calc(12px * var(--s, 1));
      display: flex;
      align-items: center;
      gap: calc(12px * var(--s, 1));
    }

    .wifi-qr-img {
      width: calc(66px * var(--s, 1));
      height: calc(66px * var(--s, 1));
      background: #ffffff;
      padding: calc(3px * var(--s, 1));
      border-radius: calc(6px * var(--s, 1));
      object-fit: contain;
      flex-shrink: 0;
    }

    .wifi-qr-info {
      display: flex;
      flex-direction: column;
      gap: calc(2px * var(--s, 1));
    }

    .wifi-qr-title {
      font-size: calc(12px * var(--s, 1) * var(--f-scale, 1));
      font-weight: 900;
      color: #ffffff;
      text-transform: uppercase;
    }

    .wifi-qr-net {
      font-size: calc(11.5px * var(--s, 1) * var(--f-scale, 1));
      font-weight: 900;
      color: #ffffff;
    }

    .wifi-qr-sub {
      font-size: calc(9.5px * var(--s, 1) * var(--f-scale, 1));
      color: #cbd5e1;
    }

    /* Rodapé da Página */
    .menu-footer {
      display: flex;
      justify-content: space-between;
      align-items: center;
      border-top: 1px solid #1e3458;
      padding-top: calc(5px * var(--s, 1));
      font-size: calc(11px * var(--s, 1) * var(--f-scale, 1));
      color: #94a3b8;
      flex-shrink: 0;
    }

    .menu-footer .footer-notice {
      color: var(--accent-color, #f59e0b);
      font-weight: 800;
    }

    .toast-msg {
      position: fixed;
      bottom: 20px;
      right: 20px;
      background: #15803d;
      color: #fff;
      padding: 12px 20px;
      border-radius: 8px;
      font-weight: 700;
      font-size: 13px;
      box-shadow: 0 10px 25px rgba(0,0,0,0.5);
      z-index: 9999;
      opacity: 0;
      transform: translateY(10px);
      transition: all 0.25s;
      pointer-events: none;
    }

    .toast-msg.show {
      opacity: 1;
      transform: translateY(0);
    }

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
    .pdf-modal-backdrop.open {
      display: flex;
    }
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

    /* =========================================================================
       MODO DE IMPRESSÃO / EXPORTAÇÃO PDF PARA GRÁFICA
       ========================================================================= */
    @media print {
      html, body {
        background: transparent !important;
        height: auto !important;
        overflow: visible !important;
        display: block !important;
      }
      .app-topbar, .editor-sidebar, .preview-toolbar, .page-label, .toast-msg, .pdf-modal-backdrop {
        display: none !important;
      }
      .app-workspace, .preview-stage, .preview-scroll, .page-wrapper {
        display: block !important;
        padding: 0 !important;
        margin: 0 !important;
        background: none !important;
        overflow: visible !important;
      }
      .scale-container {
        transform: none !important;
        width: auto !important;
        height: auto !important;
        box-shadow: none !important;
        margin: 0 !important;
      }
    }
  </style>
</head>
<body>

  <!-- BARRA SUPERIOR -->
  <div class="app-topbar">
    <div class="app-brand">
      <a class="btn btn-sm" href="/" style="text-decoration:none;" title="Voltar para a tela inicial">← Início</a>
      <img id="topbar-logo" src="" alt="Arena Juvenal">
      <div>
        <div class="app-brand-title">ARENA JUVENAL — STUDIO DE CARDÁPIOS</div>
        <div class="app-brand-sub">Editor Visual & Gerador PDF Vetorial para Gráfica (Qualquer Medida)</div>
      </div>
    </div>
    <div class="app-actions">
      <button class="btn" onclick="switchTab('sheet')" style="border-color:#22c55e;color:#4ade80;" title="Sincronizar com Google Sheets ou Planilha Excel/CSV">📊 Planilha / Sheets</button>
      <button class="btn" onclick="exportJSON()" title="Salvar cópia dos dados em arquivo JSON">💾 Baixar Backup (.json)</button>
      <label class="btn" style="cursor:pointer;" title="Carregar arquivo JSON">
        📂 Importar JSON
        <input type="file" accept=".json" style="display:none" onchange="importJSON(event)">
      </label>
      <button class="btn" onclick="saveToServer()">✔️ Salvar Alterações</button>
      <button class="btn" onclick="previewPrintPDF()" style="border-color:#38bdf8;color:#7dd3fc;" title="Visualizar como o PDF ficará antes de baixar">👁️ Visualizar PDF</button>
      <button class="btn btn-primary" onclick="generatePrintPDF()">🖨️ Gerar PDF para Gráfica</button>
    </div>
  </div>

  <!-- WORKSPACE -->
  <div class="app-workspace">
    <!-- SIDEBAR DE EDIÇÃO -->
    <aside class="editor-sidebar">
      <div class="editor-nav" id="editor-tabs">
        <button class="nav-tab active" onclick="switchTab('format')">📐 Formato & Gráfica</button>
        <button class="nav-tab" onclick="switchTab('style')">🎨 Visual & Marca</button>
        <button class="nav-tab" onclick="switchTab('sheet')">📊 Planilha & Google Sheets</button>
        <button class="nav-tab" onclick="switchTab('adicionais')">➕ Adicionais</button>
        <button class="nav-tab" onclick="switchTab('porcoes')">🍟 01-15 Porções</button>
        <button class="nav-tab" onclick="switchTab('combos')">🔥 14-22 Combos</button>
        <button class="nav-tab" onclick="switchTab('combos_duo')">👥 23-31 Combo Duo</button>
        <button class="nav-tab" onclick="switchTab('dog_salsicha')">🌭 34-42 Dog</button>
        <button class="nav-tab" onclick="switchTab('xdog_hamburguer')">🍔 43-53 X-Dog</button>
        <button class="nav-tab" onclick="switchTab('almoco')">🍽️ Almoço</button>
        <button class="nav-tab" onclick="switchTab('crepes')">🥞 54-68 Crepes</button>
        <button class="nav-tab" onclick="switchTab('sucos')">🧃 69-72 Sucos</button>
        <button class="nav-tab" onclick="switchTab('cervejas_drinks')">🍺 73-92 Cervejas</button>
        <button class="nav-tab" onclick="switchTab('bebidas_sem_alcool')">🥤 93-117 Bebidas</button>
      </div>

      <div class="editor-body" id="editor-content">
        <!-- Preenchido dinamicamente pelo JS -->
      </div>
    </aside>

    <!-- PALCO DE PREVIEW AO VIVO -->
    <main class="preview-stage">
      <div class="preview-toolbar">
        <div class="preview-toolbar-controls">
          <span>Medida Final p/ Gráfica:</span>
          <span class="badge-spec" id="spec-badge">A3 Horizontal (420×297mm + 3mm sangria = 426×303mm)</span>
        </div>
        <div class="preview-toolbar-controls">
          <label>Zoom do Preview:</label>
          <input type="range" id="zoom-slider" min="0.25" max="1.1" step="0.05" value="0.58" oninput="updateZoom(this.value)">
          <span id="zoom-label">58%</span>
        </div>
      </div>

      <div class="preview-scroll" id="preview-scroll">
        <!-- PÁGINA 1: FRENTE -->
        <div class="page-wrapper" id="wrapper-front">
          <div class="page-label">Página 1 — Frente do Cardápio (Porções, Combos da Arena, Dogs + Adicionais)</div>
          <div class="scale-container" id="scale-front">
            <div class="menu-sheet" id="sheet-front"></div>
          </div>
        </div>

        <!-- PÁGINA 2: VERSO -->
        <div class="page-wrapper" id="wrapper-back">
          <div class="page-label">Página 2 — Verso do Cardápio (Almoço, Crepes, Sucos, Bebidas + Conectividade)</div>
          <div class="scale-container" id="scale-back">
            <div class="menu-sheet" id="sheet-back"></div>
          </div>
        </div>
      </div>
    </main>
  </div>

  <div class="toast-msg" id="toast">Salvo com sucesso!</div>

  <!-- MODAL DE PRÉ-VISUALIZAÇÃO DO PDF -->
  <div class="pdf-modal-backdrop" id="pdf-preview-modal" onclick="if(event.target===this) closePdfPreviewModal()">
    <div class="pdf-modal">
      <div class="pdf-modal-header">
        <div>
          <div class="pdf-modal-title">👁️ Pré-visualização do PDF — Cardápio</div>
          <div class="pdf-modal-sub" id="pdf-modal-subtitle">Verifique o layout, cortes e textos antes de baixar o arquivo final.</div>
        </div>
        <div class="pdf-modal-actions">
          <button class="btn" id="btn-pdf-newtab" onclick="openPreviewedPdfNewTab()" title="Abrir PDF em uma nova aba">↗️ Nova Aba</button>
          <button class="btn btn-primary" id="btn-pdf-download" onclick="downloadPreviewedPdf()" title="Baixar este PDF">⬇️ Baixar PDF</button>
          <button class="btn" onclick="closePdfPreviewModal()" title="Fechar visualização (ESC)">✕ Fechar</button>
        </div>
      </div>
      <div class="pdf-modal-body">
        <div class="pdf-modal-loading" id="pdf-modal-loading">⏳ Renderizando PDF vetorial para visualização...</div>
        <iframe class="pdf-modal-frame" id="pdf-modal-frame" title="Pré-visualização do PDF"></iframe>
      </div>
    </div>
  </div>

  <script>
    // Dados iniciais carregados do banco JSON
    let STATE = __INITIAL_DATA__;
    let currentTab = 'format';
    let currentZoom = 0.58;

    // Inicializa se houver dados mais recentes salvos no navegador ou servidor
    async function initApp() {
      try {
        const res = await fetch('/api/data');
        if (res.ok) {
          STATE = await res.json();
        }
      } catch (e) {
        const saved = localStorage.getItem('arena_juvenal_cardapio_v3');
        if (saved) {
          try { STATE = JSON.parse(saved); } catch (_) {}
        }
      }
      document.getElementById('topbar-logo').src = STATE.assets.logo;
      resequenceAll();
      renderEditor();
      renderPreview();
    }

    function showToast(msg) {
      const t = document.getElementById('toast');
      t.textContent = msg;
      t.classList.add('show');
      setTimeout(() => t.classList.remove('show'), 2600);
    }

    function persistLocal() {
      localStorage.setItem('arena_juvenal_cardapio_v3', JSON.stringify(STATE));
    }

    async function saveToServer(silent = false) {
      persistLocal();
      try {
        const res = await fetch('/api/data', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(STATE)
        });
        if (res.ok && !silent) {
          showToast('✔️ Alterações salvas no projeto e HTML de impressão atualizado!');
          return;
        }
      } catch (e) {}
      if (!silent) showToast('✔️ Alterações salvas localmente!');
    }

    let currentPreviewPdfUrl = null;
    let currentPreviewPdfFilename = 'Cardapio_Arena_Juvenal.pdf';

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
      showToast('🖨️ PDF baixado com sucesso!');
    }

    document.addEventListener('keydown', (e) => {
      if (e.key === 'Escape') {
        const modal = document.getElementById('pdf-preview-modal');
        if (modal && modal.classList.contains('open')) {
          closePdfPreviewModal();
        }
      }
    });

    async function previewPrintPDF() {
      const modal = document.getElementById('pdf-preview-modal');
      const frame = document.getElementById('pdf-modal-frame');
      const loading = document.getElementById('pdf-modal-loading');
      const subtitle = document.getElementById('pdf-modal-subtitle');
      const presetName = STATE.settings.preset || 'Personalizado';
      currentPreviewPdfFilename = `Cardapio_Arena_Juvenal_${presetName}_${STATE.settings.width_mm}x${STATE.settings.height_mm}mm.pdf`;

      if (subtitle) {
        subtitle.textContent = `${presetName} (${STATE.settings.width_mm}×${STATE.settings.height_mm}mm) — Conferência fiel do PDF antes da exportação.`;
      }
      if (currentPreviewPdfUrl) {
        URL.revokeObjectURL(currentPreviewPdfUrl);
        currentPreviewPdfUrl = null;
      }
      if (frame) frame.src = 'about:blank';
      if (loading) loading.style.display = 'flex';
      if (modal) modal.classList.add('open');

      try {
        const res = await fetch('/api/preview-pdf', {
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

    async function generatePrintPDF() {
      await saveToServer(true);
      try {
        showToast('⏳ Gerando PDF vetorial de alta resolução para gráfica...');
        const res = await fetch('/api/export-pdf', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(STATE)
        });
        if (res.ok) {
          const blob = await res.blob();
          const url = URL.createObjectURL(blob);
          const a = document.createElement('a');
          const presetName = STATE.settings.preset || 'Personalizado';
          a.href = url;
          a.download = `Cardapio_Arena_Juvenal_${presetName}_${STATE.settings.width_mm}x${STATE.settings.height_mm}mm.pdf`;
          a.click();
          showToast('🖨️ PDF da Gráfica gerado e baixado com sucesso!');
          return;
        }
      } catch (e) {}
      // Fallback direto via impressão nativa do navegador
      window.print();
    }

    function exportJSON() {
      const blob = new Blob([JSON.stringify(STATE, null, 2)], { type: 'application/json' });
      const a = document.createElement('a');
      a.href = URL.createObjectURL(blob);
      a.download = 'cardapio_data.json';
      a.click();
      showToast('💾 Backup JSON exportado!');
    }

    function importJSON(event) {
      const file = event.target.files[0];
      if (!file) return;
      const reader = new FileReader();
      reader.onload = (e) => {
        try {
          const parsed = JSON.parse(e.target.result);
          STATE = parsed;
          persistLocal();
          renderEditor();
          renderPreview();
          showToast('📂 Cardápio carregado com sucesso!');
        } catch (err) {
          alert('Arquivo JSON inválido.');
        }
      };
      reader.readAsText(file);
    }

    // =========================================================================
    // INTEGRAÇÃO COM PLANILHA LOCAL (.CSV / EXCEL) & GOOGLE SHEETS ONLINE
    // =========================================================================
    function downloadSheetCSV() {
      // Se estiver rodando com servidor Python ativo, baixa direto da API
      window.open('/api/sheet/export-csv', '_blank');
      showToast('📊 Planilha CSV exportada com todos os itens do cardápio!');
    }

    async function copyAbaLanchesTSV() {
      try {
        const res = await fetch('/api/sheet/aba-lanches');
        const json = await res.json();
        if (json.tsv) {
          await navigator.clipboard.writeText(json.tsv);
          showToast('📋 Aba Lanches (20 fichas técnicas completas) copiada! Basta dar Ctrl+V na célula A1 da aba Lanches no Google Sheets.');
        }
      } catch (e) {
        alert('Erro ao copiar dados da aba Lanches.');
      }
    }

    function downloadAbaLanchesCSV() {
      window.open('/api/sheet/aba-lanches-csv', '_blank');
      showToast('📥 Arquivo aba_lanches_google_sheets.csv baixado!');
    }

    async function syncFromLocalSheet() {
      try {
        showToast('⏳ Lendo planilha_cardapio.csv da pasta do projeto...');
        const res = await fetch('/api/sheet/sync-local', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ current_data: STATE })
        });
        const json = await res.json();
        if (!res.ok) {
          alert(json.error || 'Erro ao sincronizar planilha local.');
          return;
        }
        STATE = json.data;
        resequenceAll();
        persistLocal();
        renderEditor();
        renderPreview();
        showToast(`✅ ${json.stats.total_rows_imported} itens sincronizados de planilha_cardapio.csv!`);
      } catch (err) {
        alert('Servidor local (Iniciar_Sistema_Cardapio.bat) precisa estar aberto para sincronizar direto da pasta.');
      }
    }

    async function uploadSheetCSV(event) {
      const file = event.target.files[0];
      if (!file) return;
      const text = await file.text();
      try {
        const res = await fetch('/api/sheet/upload-csv', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ csv_text: text, current_data: STATE })
        });
        const json = await res.json();
        if (!res.ok) {
          alert(json.error || 'Erro ao importar planilha.');
          return;
        }
        STATE = json.data;
        resequenceAll();
        persistLocal();
        renderEditor();
        renderPreview();
        showToast(`✅ Planilha "${file.name}" importada (${json.stats.total_rows_imported} itens)!`);
      } catch (err) {
        alert('Erro ao processar arquivo CSV.');
      }
      event.target.value = '';
    }

    let lastSyncLog = [];

    async function syncFromGoogleSheets(silent = false) {
      const defaultUrl = '';
      const url = (STATE.settings.google_sheet_url || defaultUrl).trim();
      STATE.settings.google_sheet_url = url;
      const priceMode = STATE.settings.google_price_mode || 'atual';
      const addNewItems = STATE.settings.google_add_new_items !== false;

      try {
        if (!silent) showToast('☁️ Conectando às abas da planilha do Google Sheets...');
        const res = await fetch('/api/sheet/sync-google', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            sheet_url: url,
            price_mode: priceMode,
            add_new_items: addNewItems,
            current_data: STATE
          })
        });
        const json = await res.json();
        if (!res.ok) {
          if (!silent) alert(json.error || 'Erro ao sincronizar com Google Sheets.');
          return;
        }
        STATE = json.data;
        lastSyncLog = json.stats.changes || [];
        resequenceAll();
        persistLocal();
        renderEditor();
        renderPreview();
        if (!silent) {
          const uCount = json.stats.updated_count ?? 0;
          const aCount = json.stats.added_count ?? 0;
          showToast(`☁️ Planilha sincronizada! (${uCount} preços atualizados, ${aCount} novos itens)`);
        }
      } catch (err) {
        if (!silent) alert('Erro de conexão ao acessar o Google Sheets.');
      }
    }

    let autoSyncTimer = null;
    function toggleAutoSyncGoogle(enabled) {
      STATE.settings.google_auto_sync = enabled;
      persistLocal();
      if (autoSyncTimer) {
        clearInterval(autoSyncTimer);
        autoSyncTimer = null;
      }
      if (enabled) {
        syncFromGoogleSheets(false);
        autoSyncTimer = setInterval(() => syncFromGoogleSheets(true), 15000);
        showToast('🔄 Auto-Sync ativado! Atualizando do Google Sheets a cada 15s.');
      } else {
        showToast('⏸️ Auto-Sync com Google Sheets pausado.');
      }
    }

    function switchTab(tab) {
      currentTab = tab;
      document.querySelectorAll('.nav-tab').forEach(btn => {
        btn.classList.toggle('active', btn.getAttribute('onclick').includes(`'${tab}'`));
      });
      renderEditor();
    }

    function updateZoom(val) {
      currentZoom = parseFloat(val);
      document.getElementById('zoom-label').textContent = Math.round(currentZoom * 100) + '%';
      applyScaleContainers();
    }

    function applyPreset(preset) {
      STATE.settings.preset = preset;
      if (preset === 'A3') {
        STATE.settings.width_mm = 420;
        STATE.settings.height_mm = 297;
        STATE.settings.bleed_mm = 3;
        currentZoom = 0.58;
      } else if (preset === 'A4') {
        STATE.settings.width_mm = 297;
        STATE.settings.height_mm = 210;
        STATE.settings.bleed_mm = 3;
        currentZoom = 0.78;
      } else if (preset === 'BANNER') {
        STATE.settings.width_mm = 1790;
        STATE.settings.height_mm = 1100;
        STATE.settings.bleed_mm = 5;
        currentZoom = 0.14;
      } else if (preset === 'TV') {
        STATE.settings.width_mm = 508;
        STATE.settings.height_mm = 286;
        STATE.settings.bleed_mm = 0;
        STATE.settings.show_crop_marks = false;
        currentZoom = 0.50;
      }
      document.getElementById('zoom-slider').value = currentZoom;
      document.getElementById('zoom-label').textContent = Math.round(currentZoom * 100) + '%';
      persistLocal();
      renderEditor();
      renderPreview();
    }

    function applyThemePreset(theme) {
      STATE.settings.theme = theme;
      if (theme === 'arena-white') {
        STATE.settings.bg_primary = '#081526';
        STATE.settings.bg_card = '#0e2038';
        STATE.settings.accent_color = '#ffffff';
        STATE.settings.price_color = '#ffffff';
      } else if (theme === 'arena-neon') {
        STATE.settings.bg_primary = '#060d18';
        STATE.settings.bg_card = '#0d1b30';
        STATE.settings.accent_color = '#22c55e';
        STATE.settings.price_color = '#4ade80';
      } else if (theme === 'arena-gold') {
        STATE.settings.bg_primary = '#0b1424';
        STATE.settings.bg_card = '#122036';
        STATE.settings.accent_color = '#f59e0b';
        STATE.settings.price_color = '#fbbf24';
      }
      persistLocal();
      renderEditor();
      renderPreview();
    }

    // =========================================================================
    // RENDERIZAÇÃO DO PAINEL DE EDIÇÃO LATERAL
    // =========================================================================
    function renderEditor() {
      const container = document.getElementById('editor-content');
      const s = STATE.settings;
      const m = STATE.meta;

      if (currentTab === 'format') {
        container.innerHTML = `
          <div class="editor-section-title">📐 Tamanho do Cardápio & Gráfica</div>
          <div class="form-card">
            <div class="field-group">
              <label>Formato Predefinido</label>
              <select class="field-select" onchange="applyPreset(this.value)">
                <option value="A3" ${s.preset === 'A3' ? 'selected' : ''}>Cardápio A3 Horizontal (420 × 297 mm)</option>
                <option value="A4" ${s.preset === 'A4' ? 'selected' : ''}>Cardápio A4 Horizontal (297 × 210 mm)</option>
                <option value="BANNER" ${s.preset === 'BANNER' ? 'selected' : ''}>Banner Grande Formato (179 × 110 cm / 1790 × 1100 mm)</option>
                <option value="TV" ${s.preset === 'TV' ? 'selected' : ''}>TV / Menu Digital 16:9 (508 × 286 mm)</option>
                <option value="CUSTOM" ${s.preset === 'CUSTOM' ? 'selected' : ''}>Medida Personalizada (Qualquer tamanho)</option>
              </select>
            </div>
            <div class="form-grid-2">
              <div class="field-group">
                <label>Largura (mm) — ${(s.width_mm / 10).toFixed(1)} cm</label>
                <input type="number" class="field-input" value="${s.width_mm}" oninput="STATE.settings.preset='CUSTOM'; STATE.settings.width_mm=parseFloat(this.value)||420; renderPreview(); persistLocal();">
              </div>
              <div class="field-group">
                <label>Altura (mm) — ${(s.height_mm / 10).toFixed(1)} cm</label>
                <input type="number" class="field-input" value="${s.height_mm}" oninput="STATE.settings.preset='CUSTOM'; STATE.settings.height_mm=parseFloat(this.value)||297; renderPreview(); persistLocal();">
              </div>
            </div>
            <div class="form-grid-2">
              <div class="field-group">
                <label>Sangria para Gráfica (mm)</label>
                <select class="field-select" onchange="STATE.settings.bleed_mm=parseFloat(this.value); renderPreview(); persistLocal();">
                  <option value="0" ${s.bleed_mm == 0 ? 'selected' : ''}>0 mm (Tamanho Seco)</option>
                  <option value="3" ${s.bleed_mm == 3 ? 'selected' : ''}>3 mm (Padrão Gráfica A3/A4)</option>
                  <option value="5" ${s.bleed_mm == 5 ? 'selected' : ''}>5 mm (Sangria Ampla / Banner)</option>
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
            <div class="form-grid-2">
              <div class="field-group">
                <label>Tamanho das Fontes (${Math.round((s.font_scale || 1.08)*100)}%)</label>
                <input type="range" min="0.85" max="1.25" step="0.02" value="${s.font_scale || 1.08}" oninput="STATE.settings.font_scale=parseFloat(this.value); renderPreview(); persistLocal(); this.previousElementSibling.textContent='Tamanho das Fontes (' + Math.round(this.value*100) + '%)';">
              </div>
              <div class="field-group">
                <label>Espaço entre Linhas (${s.line_gap ?? 7}px)</label>
                <input type="range" min="2" max="16" step="1" value="${s.line_gap ?? 7}" oninput="STATE.settings.line_gap=parseInt(this.value); renderPreview(); persistLocal(); this.previousElementSibling.textContent='Espaço entre Linhas (' + this.value + 'px)';">
              </div>
            </div>
          </div>

          <div class="editor-section-title">📞 Dados de Cabeçalho, Almoço e Rodapé</div>
          <div class="form-card">
            <div class="form-grid-2">
              <div class="field-group">
                <label>Telefone Delivery</label>
                <input class="field-input" value="${m.delivery}" oninput="STATE.meta.delivery=this.value; renderPreview(); persistLocal();">
              </div>
              <div class="field-group">
                <label>Instagram</label>
                <input class="field-input" value="${m.instagram}" oninput="STATE.meta.instagram=this.value; renderPreview(); persistLocal();">
              </div>
            </div>
            <div class="form-grid-2">
              <div class="field-group">
                <label>Nome da Rede Wi-Fi</label>
                <input class="field-input" value="${m.wifi}" oninput="STATE.meta.wifi=this.value; renderPreview(); persistLocal();">
              </div>
              <div class="field-group">
                <label>Formas de Pagamento</label>
                <input class="field-input" value="${m.payments}" oninput="STATE.meta.payments=this.value; renderPreview(); persistLocal();">
              </div>
            </div>
            <div class="field-group">
              <label>Subtítulo dos Combos</label>
              <input class="field-input" value="${m.combos_subtitle || 'Lanche + Batata 150g + Bebida / Porções'}" oninput="STATE.meta.combos_subtitle=this.value; renderPreview(); persistLocal();">
            </div>
            <div class="field-group">
              <label>Subtítulo do Almoço</label>
              <input class="field-input" value="${m.lunch_subtitle}" oninput="STATE.meta.lunch_subtitle=this.value; renderPreview(); persistLocal();">
            </div>
            <div class="field-group">
              <label>Subtítulo dos Crepes</label>
              <input class="field-input" value="${m.crepe_subtitle}" oninput="STATE.meta.crepe_subtitle=this.value; renderPreview(); persistLocal();">
            </div>
          </div>
        `;
        return;
      }

      if (currentTab === 'style') {
        container.innerHTML = `
          <div class="editor-section-title">🎨 Estilo Visual & Identidade</div>
          <div class="form-card">
            <div class="field-group">
              <label>Tema de Cores</label>
              <select class="field-select" onchange="applyThemePreset(this.value)">
                <option value="arena-gold" ${s.theme === 'arena-gold' ? 'selected' : ''}>✨ Editorial Arena (Azul Noturno & Dourado)</option>
                <option value="arena-white" ${s.theme === 'arena-white' ? 'selected' : ''}>Clássico Arena Juvenal (Azul Marinho & Branco)</option>
                <option value="arena-neon" ${s.theme === 'arena-neon' ? 'selected' : ''}>Dark Esportivo (Azul Marinho & Verde Arena)</option>
              </select>
            </div>
            <div class="form-grid-2">
              <div class="field-group">
                <label>Cor de Destaque (Bordas/Badges)</label>
                <input type="color" class="field-input" style="height:38px;padding:3px;" value="${s.accent_color}" oninput="STATE.settings.accent_color=this.value; renderPreview(); persistLocal();">
              </div>
              <div class="field-group">
                <label>Cor dos Preços</label>
                <input type="color" class="field-input" style="height:38px;padding:3px;" value="${s.price_color}" oninput="STATE.settings.price_color=this.value; renderPreview(); persistLocal();">
              </div>
            </div>
            <div class="form-grid-2">
              <div class="field-group">
                <label>Fundo Principal da Página</label>
                <input type="color" class="field-input" style="height:38px;padding:3px;" value="${s.bg_primary}" oninput="STATE.settings.bg_primary=this.value; renderPreview(); persistLocal();">
              </div>
              <div class="field-group">
                <label>Fundo dos Cards</label>
                <input type="color" class="field-input" style="height:38px;padding:3px;" value="${s.bg_card}" oninput="STATE.settings.bg_card=this.value; renderPreview(); persistLocal();">
              </div>
            </div>
            <div class="form-grid-2">
              <div class="field-group">
                <label>Logo Redonda no Cabeçalho</label>
                <select class="field-select" onchange="STATE.settings.show_logo=(this.value==='true'); renderPreview(); persistLocal();">
                  <option value="true" ${s.show_logo ? 'selected' : ''}>Exibir Logo Oficial</option>
                  <option value="false" ${!s.show_logo ? 'selected' : ''}>Ocultar Logo</option>
                </select>
              </div>
              <div class="field-group">
                <label>QR Code Wi-Fi no Verso</label>
                <select class="field-select" onchange="STATE.settings.show_qr_wifi=(this.value==='true'); renderPreview(); persistLocal();">
                  <option value="true" ${s.show_qr_wifi ? 'selected' : ''}>Exibir QR Code Wi-Fi</option>
                  <option value="false" ${!s.show_qr_wifi ? 'selected' : ''}>Ocultar QR Code Wi-Fi</option>
                </select>
              </div>
            </div>
          </div>
        `;
        return;
      }

      if (currentTab === 'sheet') {
        const defaultUrl = '';
        const gUrl = s.google_sheet_url || defaultUrl;
        STATE.settings.google_sheet_url = gUrl;
        const priceMode = s.google_price_mode || 'atual';
        const addNew = s.google_add_new_items !== false;
        const autoSync = !!s.google_auto_sync;
        const logHTML = lastSyncLog.length > 0
          ? `<div style="margin-top:8px;padding:10px;background:#090e1a;border:1px solid #1e293b;border-radius:6px;max-height:170px;overflow-y:auto;font-size:11.5px;color:#a7f3d0;line-height:1.5;">
               <div style="font-weight:800;color:#fff;margin-bottom:4px;">📋 Últimas alterações puxadas da planilha:</div>
               ${lastSyncLog.map(l => `<div>• ${l}</div>`).join('')}
             </div>`
          : '';

        container.innerHTML = `
          <div class="editor-section-title">☁️ Planilha Google Sheets Conectada (Multi-Abas)</div>
          <div class="form-card">
            <div class="field-group">
              <label>Link da sua Planilha (Fichas Técnicas & Preços Arena Juvenal)</label>
              <input class="field-input" value="${gUrl}" oninput="STATE.settings.google_sheet_url=this.value; persistLocal();">
            </div>
            <div class="form-grid-2">
              <div class="field-group">
                <label>Coluna de Preço (Aba Porções)</label>
                <select class="field-select" onchange="STATE.settings.google_price_mode=this.value; persistLocal();">
                  <option value="atual" ${priceMode === 'atual' ? 'selected' : ''}>Usar "Preço Venda Atual (R$)"</option>
                  <option value="sugerido" ${priceMode === 'sugerido' ? 'selected' : ''}>Usar "Preço Sugerido / Temporada (R$)"</option>
                </select>
              </div>
              <div class="field-group">
                <label>Itens Novos na Planilha</label>
                <select class="field-select" onchange="STATE.settings.google_add_new_items=(this.value==='true'); persistLocal();">
                  <option value="true" ${addNew ? 'selected' : ''}>Adicionar ao Cardápio Automaticamente</option>
                  <option value="false" ${!addNew ? 'selected' : ''}>Apenas Atualizar Preços Existentes</option>
                </select>
              </div>
            </div>
            <div style="font-size:11.5px;color:#94a3b8;line-height:1.45;margin-bottom:4px;">
              ✅ <strong>Abas monitoradas automaticamente pelo driver:</strong><br>
              • <code>Porcoes</code> • <code>Lanches</code> • <code>Ficha_Tecnica_Marmitas</code> • <code>Bebidas</code>
            </div>
            <div style="display:flex;gap:8px;flex-wrap:wrap;margin-top:4px;">
              <button class="btn btn-primary" style="flex:1;justify-content:center;" onclick="syncFromGoogleSheets(false)">☁️ Sincronizar Agora com Google Sheets</button>
              <a class="btn" href="${gUrl}" target="_blank" style="text-decoration:none;">↗️ Abrir Planilha</a>
            </div>
            <div class="field-group" style="margin-top:6px;">
              <label style="display:flex;align-items:center;gap:8px;cursor:pointer;color:#e2e8f0;font-size:12px;">
                <input type="checkbox" ${autoSync ? 'checked' : ''} onchange="toggleAutoSyncGoogle(this.checked)">
                🔄 Auto-Sync: Monitorar e atualizar cardápio a cada 15s automaticamente
              </label>
            </div>
            ${logHTML}
          </div>

          <div class="editor-section-title">🍔 Etapa 1: Exportar Todos os Lanches do Cardápio → Aba "Lanches"</div>
          <div class="form-card">
            <div style="font-size:11.5px;color:#cbd5e1;line-height:1.45;">
              Gera as <strong>20 Fichas Técnicas completas</strong> do cardápio (<strong>09 Dog Salsicha + 11 X Dog Hambúrguer</strong>) exatamente com as 9 colunas da sua aba <code>Lanches</code> (Insumos, Gramatura, Custo Unitário, Custo Total, Preço de Venda, CMV % e Margem Líquida):
            </div>
            <div style="display:flex;flex-direction:column;gap:8px;margin-top:6px;">
              <button class="btn btn-primary" onclick="copyAbaLanchesTSV()" style="justify-content:center;">📋 Copiar Aba "Lanches" Pronta (Colar c/ Ctrl+V na célula A1 do Google Sheets)</button>
              <button class="btn" onclick="downloadAbaLanchesCSV()" style="justify-content:center;">📥 Baixar Arquivo da Aba Lanches (aba_lanches_google_sheets.csv)</button>
            </div>
          </div>

          <div class="editor-section-title">💻 Opção 2: Planilha Local Completa (Excel / CSV)</div>
          <div class="form-card">
            <div style="font-size:11.5px;color:#94a3b8;line-height:1.45;">
              Você também pode editar todos os 91+ itens do cardápio no arquivo local <strong>planilha_cardapio.csv</strong> no Excel:
            </div>
            <div style="display:flex;flex-direction:column;gap:8px;margin-top:6px;">
              <button class="btn" onclick="downloadSheetCSV()" style="justify-content:center;">📥 1. Baixar Planilha Completa do Cardápio (.CSV p/ Excel)</button>
              <button class="btn btn-primary" onclick="syncFromLocalSheet()" style="justify-content:center;">🔄 2. Sincronizar do Arquivo Local (planilha_cardapio.csv)</button>
              <label class="btn" style="justify-content:center;cursor:pointer;">
                📂 Ou Selecionar Outra Planilha (.CSV) do Computador
                <input type="file" accept=".csv,.txt" style="display:none" onchange="uploadSheetCSV(event)">
              </label>
            </div>
          </div>
        `;
        return;
      }

      // Editor de listas de itens
      const cfg = SECTION_CONFIG[currentTab] || {
        icon: '📋',
        posLabel: '',
        titleKey: `${currentTab}_title`,
        defaultTitle: currentTab,
        subKey: `${currentTab}_subtitle`,
        defaultSub: '',
        subLabel: 'Subtítulo'
      };
      const curTitle = getMetaText(cfg.titleKey, cfg.defaultTitle);
      const curSub = getMetaText(cfg.subKey, cfg.defaultSub);
      const headerLabel = `${cfg.icon} ${curTitle.trim() || cfg.defaultTitle}${cfg.posLabel ? ` (${cfg.posLabel})` : ''}`;

      const list = getSectionList(currentTab);
      const hasNum = ['porcoes', 'dog_salsicha', 'xdog_hamburguer', 'crepes', 'sucos', 'cervejas_drinks', 'bebidas_sem_alcool', 'combos', 'combos_duo'].includes(currentTab);

      let html = `
        <div class="editor-section-title">
          <span id="active-section-title-text">${escAttr(headerLabel)}</span>
          <button class="btn btn-sm btn-primary" onclick="addItem('${currentTab}', ${hasNum})">+ Novo Item</button>
        </div>
        <div class="form-card" style="margin-bottom:4px;">
          <div class="form-grid-2">
            <div class="field-group">
              <label>✏️ Título no Cardápio</label>
              <input class="field-input" value="${escAttr(curTitle)}" placeholder="${escAttr(cfg.defaultTitle)}" oninput="updateSectionMeta('${currentTab}', '${cfg.titleKey}', this.value)">
            </div>
            <div class="field-group">
              <label>🏷️ ${cfg.subLabel}</label>
              <input class="field-input" value="${escAttr(curSub)}" placeholder="${escAttr(cfg.defaultSub || 'Opcional')}" oninput="updateSectionMeta('${currentTab}', '${cfg.subKey}', this.value)">
            </div>
          </div>
        </div>
      `;

      list.forEach((item, idx) => {
        if (hasNum) {
          html += `
            <div class="item-editor-card">
              <div class="item-editor-top">
                <input class="field-input" value="${escAttr(item.num || '')}" placeholder="Nº" title="Digite o novo número e pressione Enter para reposicionar na sequência" onchange="changeItemNumber('${currentTab}', ${idx}, this.value)">
                <input class="field-input" value="${escAttr(item.name || '')}" placeholder="Nome do item" oninput="updateItem('${currentTab}', ${idx}, 'name', this.value)">
                <input class="field-input" value="${escAttr(item.price || '')}" placeholder="Preço" oninput="updateItem('${currentTab}', ${idx}, 'price', this.value)">
                <div class="item-actions">
                  <button class="btn btn-icon" onclick="moveItem('${currentTab}', ${idx}, -1)" title="Subir na sequência" ${idx === 0 ? 'disabled style="opacity:0.35;cursor:default;"' : ''}>↑</button>
                  <button class="btn btn-icon" onclick="moveItem('${currentTab}', ${idx}, 1)" title="Descer na sequência" ${idx === list.length - 1 ? 'disabled style="opacity:0.35;cursor:default;"' : ''}>↓</button>
                  <button class="btn btn-icon" onclick="insertItemAfter('${currentTab}', ${idx})" title="Inserir novo item logo abaixo">+</button>
                  <button class="btn btn-icon btn-danger" onclick="removeItem('${currentTab}', ${idx})" title="Remover item">✕</button>
                </div>
              </div>
              <input class="field-input" style="font-size:11.5px;color:#cbd5e1;" value="${escAttr(item.desc || '')}" placeholder="Descrição / Ingredientes (opcional)" oninput="updateItem('${currentTab}', ${idx}, 'desc', this.value)">
            </div>
          `;
        } else {
          html += `
            <div class="item-editor-card">
              <div class="item-editor-top no-num">
                <input class="field-input" value="${escAttr(item.name || '')}" placeholder="Nome" oninput="updateItem('${currentTab}', ${idx}, 'name', this.value)">
                <input class="field-input" value="${escAttr(item.price || '')}" placeholder="Preço" oninput="updateItem('${currentTab}', ${idx}, 'price', this.value)">
                <div class="item-actions">
                  <button class="btn btn-icon" onclick="moveItem('${currentTab}', ${idx}, -1)" title="Subir" ${idx === 0 ? 'disabled style="opacity:0.35;cursor:default;"' : ''}>↑</button>
                  <button class="btn btn-icon" onclick="moveItem('${currentTab}', ${idx}, 1)" title="Descer" ${idx === list.length - 1 ? 'disabled style="opacity:0.35;cursor:default;"' : ''}>↓</button>
                  <button class="btn btn-icon btn-danger" onclick="removeItem('${currentTab}', ${idx})" title="Remover">✕</button>
                </div>
              </div>
            </div>
          `;
        }
      });

      if (currentTab === 'sucos') {
        html += `
          <div class="editor-section-title" style="margin-top:12px;">
            <span>🍓 Sabores Disponíveis (Polpas)</span>
          </div>
          <div class="form-card">
            <div class="field-group">
              <label>Sabores separados por vírgula</label>
              <input class="field-input" value="${STATE.polpas.join(', ')}" oninput="STATE.polpas = this.value.split(',').map(s=>s.trim()).filter(Boolean); renderPreview(); persistLocal();">
            </div>
          </div>
        `;
      }

      container.innerHTML = html;
    }

    const SECTION_CONFIG = {
      adicionais: {
        icon: '➕',
        posLabel: 'Faixa Inferior — Frente',
        titleKey: 'adicionais_title',
        defaultTitle: 'Adicionais',
        subKey: 'adicionais_subtitle',
        defaultSub: 'Turbine seu Lanche ou Porção',
        subLabel: 'Subtítulo da Seção'
      },
      porcoes: {
        icon: '🍟',
        posLabel: 'Topo da Frente',
        titleKey: 'porcoes_title',
        defaultTitle: 'Porções',
        subKey: 'porcoes_subtitle',
        defaultSub: '',
        subLabel: 'Subtítulo (vazio = numeração automática)'
      },
      combos: {
        icon: '🔥',
        posLabel: 'Coluna 1 Topo — Frente',
        titleKey: 'combos_title',
        defaultTitle: 'Combos da Arena',
        subKey: 'combos_inline_sub',
        defaultSub: 'Batata + Refrigerante Lata',
        subLabel: 'Etiqueta ao lado do Título'
      },
      combos_duo: {
        icon: '👥',
        posLabel: 'Coluna 1 Base — Frente',
        titleKey: 'combos_duo_title',
        defaultTitle: 'Combo Duo',
        subKey: 'combos_duo_inline_sub',
        defaultSub: '2 Batatas + 1 Refrigerante 600ml',
        subLabel: 'Etiqueta ao lado do Título'
      },
      dog_salsicha: {
        icon: '🌭',
        posLabel: 'Coluna 2 — Frente',
        titleKey: 'dog_salsicha_title',
        defaultTitle: 'Dog Salsicha',
        subKey: 'dog_salsicha_subtitle',
        defaultSub: 'Duplo Salsicha',
        subLabel: 'Subtítulo da Coluna'
      },
      xdog_hamburguer: {
        icon: '🍔',
        posLabel: 'Coluna 3 — Frente',
        titleKey: 'xdog_hamburguer_title',
        defaultTitle: 'X Dog Hambúrguer',
        subKey: 'xdog_hamburguer_subtitle',
        defaultSub: 'Burger 160g',
        subLabel: 'Subtítulo da Coluna'
      },
      almoco: {
        icon: '🍽️',
        posLabel: 'Topo do Verso',
        titleKey: 'lunch_title',
        defaultTitle: 'Almoço',
        subKey: 'lunch_subtitle',
        defaultSub: '(Segunda a Sábado das 11:00 às 14:00)',
        subLabel: 'Subtítulo / Horário'
      },
      crepes: {
        icon: '🥞',
        posLabel: 'Coluna 1 Topo — Verso',
        titleKey: 'crepe_title',
        defaultTitle: 'Crepe Suíço',
        subKey: 'crepe_subtitle',
        defaultSub: 'Salgados R$ 12,00  |  Doces R$ 14,00',
        subLabel: 'Subtítulo da Coluna'
      },
      sucos: {
        icon: '🧃',
        posLabel: 'Coluna 1 Base — Verso',
        titleKey: 'sucos_title',
        defaultTitle: 'Sucos Naturais',
        subKey: 'sucos_subtitle',
        defaultSub: 'Copo & Jarra',
        subLabel: 'Subtítulo da Seção'
      },
      cervejas_drinks: {
        icon: '🍺',
        posLabel: 'Coluna 2 — Verso',
        titleKey: 'cervejas_drinks_title',
        defaultTitle: 'Cervejas & Drinks',
        subKey: 'cervejas_drinks_subtitle',
        defaultSub: 'Geladas & Doses',
        subLabel: 'Subtítulo da Coluna'
      },
      bebidas_sem_alcool: {
        icon: '🥤',
        posLabel: 'Coluna 3 — Verso',
        titleKey: 'bebidas_sem_alcool_title',
        defaultTitle: 'Bebidas Sem Álcool',
        subKey: 'bebidas_sem_alcool_subtitle',
        defaultSub: 'Lata, 600ml & 2L',
        subLabel: 'Subtítulo da Coluna'
      }
    };

    function escAttr(val) {
      return String(val ?? '')
        .replace(/&/g, '&amp;')
        .replace(/"/g, '&quot;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;');
    }

    function getMetaText(key, fallback) {
      const m = STATE.meta || {};
      if (Object.prototype.hasOwnProperty.call(m, key) && m[key] !== null && m[key] !== undefined) {
        return String(m[key]);
      }
      return fallback;
    }

    function isDuoCombo(item) {
      if (!item) return false;
      if (item.group === 'duo') return true;
      if (item.group === 'indiv') return false;
      return String(item.name || '').toUpperCase().split(/\\s+/).includes('DUO');
    }

    function getSectionList(section) {
      if (section === 'combos') {
        return (STATE.combos || []).filter(c => !isDuoCombo(c));
      }
      if (section === 'combos_duo') {
        return (STATE.combos || []).filter(c => isDuoCombo(c));
      }
      return STATE[section] || [];
    }

    function setSectionList(section, newList) {
      if (section === 'combos') {
        const duo = (STATE.combos || []).filter(c => isDuoCombo(c));
        newList.forEach(it => { it.group = 'indiv'; });
        STATE.combos = [...newList, ...duo];
        return;
      }
      if (section === 'combos_duo') {
        const indiv = (STATE.combos || []).filter(c => !isDuoCombo(c));
        newList.forEach(it => { it.group = 'duo'; });
        STATE.combos = [...indiv, ...newList];
        return;
      }
      STATE[section] = newList;
    }

    let lastComputedRanges = {};

    function updateTabLabels() {
      const ranges = lastComputedRanges || {};
      const shortTitle = (sec, fallback) => {
        const cfg = SECTION_CONFIG[sec];
        const raw = cfg ? getMetaText(cfg.titleKey, cfg.defaultTitle).trim() : fallback;
        return raw || fallback;
      };
      const tabMeta = {
        adicionais: `➕ ${shortTitle('adicionais', 'Adicionais')}`,
        porcoes: `🍟 ${ranges.porcoes || '--'} ${shortTitle('porcoes', 'Porções')}`,
        combos: `🔥 ${ranges.combos || '--'} ${shortTitle('combos', 'Combos')}`,
        combos_duo: `👥 ${ranges.combos_duo || '--'} ${shortTitle('combos_duo', 'Combo Duo')}`,
        dog_salsicha: `🌭 ${ranges.dog_salsicha || '--'} ${shortTitle('dog_salsicha', 'Dog')}`,
        xdog_hamburguer: `🍔 ${ranges.xdog_hamburguer || '--'} ${shortTitle('xdog_hamburguer', 'X-Dog')}`,
        almoco: `🍽️ ${shortTitle('almoco', 'Almoço')}`,
        crepes: `🥞 ${ranges.crepes || '--'} ${shortTitle('crepes', 'Crepes')}`,
        sucos: `🧃 ${ranges.sucos || '--'} ${shortTitle('sucos', 'Sucos')}`,
        cervejas_drinks: `🍺 ${ranges.cervejas_drinks || '--'} ${shortTitle('cervejas_drinks', 'Cervejas')}`,
        bebidas_sem_alcool: `🥤 ${ranges.bebidas_sem_alcool || '--'} ${shortTitle('bebidas_sem_alcool', 'Bebidas')}`
      };
      document.querySelectorAll('.nav-tab').forEach(btn => {
        const onclick = btn.getAttribute('onclick') || '';
        Object.keys(tabMeta).forEach(sec => {
          if (onclick.includes(`switchTab('${sec}')`)) {
            btn.textContent = tabMeta[sec];
          }
        });
      });
    }

    function updateSectionMeta(section, metaKey, value) {
      if (!STATE.meta) STATE.meta = {};
      STATE.meta[metaKey] = value;
      const cfg = SECTION_CONFIG[section];
      if (cfg && metaKey === cfg.titleKey) {
        const titleEl = document.getElementById('active-section-title-text');
        if (titleEl) {
          const displayTitle = value.trim() || cfg.defaultTitle;
          titleEl.textContent = `${cfg.icon} ${displayTitle}${cfg.posLabel ? ` (${cfg.posLabel})` : ''}`;
        }
        updateTabLabels();
      }
      persistLocal();
      renderPreview();
    }

    const NUMBERED_SECTIONS = [
      'porcoes',
      'combos',
      'dog_salsicha',
      'xdog_hamburguer',
      'crepes',
      'sucos',
      'cervejas_drinks',
      'bebidas_sem_alcool'
    ];

    function resequenceAll() {
      // Mantém combos individuais seguidos de combos duo dentro de STATE.combos
      const allCombos = STATE.combos || [];
      const indivCombos = allCombos.filter(c => !isDuoCombo(c));
      const duoCombos = allCombos.filter(c => isDuoCombo(c));
      STATE.combos = [...indivCombos, ...duoCombos];

      let counter = 1;
      const ranges = {};
      NUMBERED_SECTIONS.forEach(sec => {
        if (sec === 'combos') {
          const indivStart = counter;
          indivCombos.forEach(it => {
            it.num = String(counter).padStart(2, '0');
            counter++;
          });
          const indivEnd = counter - 1;
          ranges.combos = indivCombos.length > 0
            ? `${String(indivStart).padStart(2, '0')}-${String(indivEnd).padStart(2, '0')}`
            : '--';

          const duoStart = counter;
          duoCombos.forEach(it => {
            it.num = String(counter).padStart(2, '0');
            counter++;
          });
          const duoEnd = counter - 1;
          ranges.combos_duo = duoCombos.length > 0
            ? `${String(duoStart).padStart(2, '0')}-${String(duoEnd).padStart(2, '0')}`
            : '--';
          return;
        }
        const arr = STATE[sec] || [];
        const start = counter;
        arr.forEach(it => {
          it.num = String(counter).padStart(2, '0');
          counter++;
        });
        const end = counter - 1;
        ranges[sec] = arr.length > 0
          ? `${String(start).padStart(2, '0')}-${String(end).padStart(2, '0')}`
          : '--';
      });

      lastComputedRanges = ranges;
      updateTabLabels();
    }

    function changeItemNumber(section, idx, newVal) {
      const arr = getSectionList(section);
      if (!arr || !arr[idx]) return;
      const parsed = parseInt(String(newVal).replace(/\\D/g, ''), 10);
      if (isNaN(parsed)) {
        resequenceAll();
        renderEditor();
        renderPreview();
        return;
      }

      // Descobre o número inicial atual desta seção
      resequenceAll();
      const refreshed = getSectionList(section);
      const secStartNum = parseInt(refreshed[0].num, 10);
      let targetIdx;
      if (parsed >= secStartNum) {
        targetIdx = parsed - secStartNum;
      } else {
        targetIdx = parsed - 1;
      }
      targetIdx = Math.max(0, Math.min(refreshed.length - 1, targetIdx));

      // Move o item para a posição correspondente e renumera toda a sequência sem duplicatas
      const [movedItem] = refreshed.splice(idx, 1);
      refreshed.splice(targetIdx, 0, movedItem);
      setSectionList(section, refreshed);

      resequenceAll();
      persistLocal();
      renderEditor();
      renderPreview();
      showToast(`🔢 Sequência atualizada automaticamente (item movido para #${movedItem.num})!`);
    }

    function moveItem(section, idx, dir) {
      const arr = getSectionList(section);
      const target = idx + dir;
      if (!arr || target < 0 || target >= arr.length) return;
      const temp = arr[idx];
      arr[idx] = arr[target];
      arr[target] = temp;
      setSectionList(section, arr);
      resequenceAll();
      persistLocal();
      renderEditor();
      renderPreview();
    }

    function insertItemAfter(section, idx) {
      const arr = getSectionList(section);
      const newItem = {
        num: '00',
        name: section === 'combos_duo' ? 'Novo Combo Duo' : 'Novo Produto',
        price: section === 'combos_duo' ? 'R$ 49,00' : 'R$ 10,00',
        desc: ''
      };
      if (section === 'combos') newItem.group = 'indiv';
      if (section === 'combos_duo') newItem.group = 'duo';
      arr.splice(idx + 1, 0, newItem);
      setSectionList(section, arr);
      resequenceAll();
      persistLocal();
      renderEditor();
      renderPreview();
      showToast(`➕ Produto #${newItem.num} inserido! Numeração seguinte recalculada.`);
    }

    function updateItem(section, idx, field, value) {
      const arr = getSectionList(section);
      if (!arr || !arr[idx]) return;
      arr[idx][field] = value;
      if (section === 'combos') arr[idx].group = 'indiv';
      if (section === 'combos_duo') arr[idx].group = 'duo';
      persistLocal();
      renderPreview();
    }

    function addItem(section, hasNum) {
      const arr = getSectionList(section);
      if (hasNum) {
        const newItem = {
          num: '00',
          name: section === 'combos_duo' ? 'Novo Combo Duo' : 'Novo Produto',
          price: section === 'combos_duo' ? 'R$ 49,00' : 'R$ 10,00',
          desc: ''
        };
        if (section === 'combos') newItem.group = 'indiv';
        if (section === 'combos_duo') newItem.group = 'duo';
        arr.push(newItem);
        setSectionList(section, arr);
        resequenceAll();
        showToast(`➕ Produto #${newItem.num} adicionado! Sequência atualizada automaticamente.`);
      } else {
        arr.push({ name: 'Novo Item', price: 'R$ 5,00' });
        setSectionList(section, arr);
      }
      persistLocal();
      renderEditor();
      renderPreview();
    }

    function removeItem(section, idx) {
      const arr = getSectionList(section);
      arr.splice(idx, 1);
      setSectionList(section, arr);
      resequenceAll();
      persistLocal();
      renderEditor();
      renderPreview();
      showToast('🗑️ Item removido e sequência renumerada automaticamente!');
    }

    // =========================================================================
    // RENDERIZAÇÃO DO CARDÁPIO (FRENTE & VERSO) COM AUTO-ESCALA MATEMÁTICA
    // =========================================================================
    function formatAlignedPriceHTML(rawPrice) {
      const str = String(rawPrice ?? '').trim();
      const match = str.match(/^([^0-9\\s]+\\$?)\\s*(.+)$/);
      if (match) {
        return `<span class="m-price"><span class="p-cur">${escAttr(match[1])}</span><span class="p-val">${escAttr(match[2])}</span></span>`;
      }
      return `<span class="m-price"><span class="p-val">${escAttr(str)}</span></span>`;
    }

    function renderItemBlock(item) {
      return `
        <div class="m-item">
          <div class="m-row">
            <div class="m-left">
              ${item.num ? `<span class="m-num">${item.num} -</span>` : ''}
              <span class="m-name">${item.name}</span>
            </div>
            <span class="m-dots"></span>
            ${formatAlignedPriceHTML(item.price)}
          </div>
          ${item.desc ? `<div class="m-desc">${item.desc}</div>` : ''}
        </div>
      `;
    }

    function renderHeaderHTML() {
      const m = STATE.meta;
      const s = STATE.settings;
      return `
        <header class="menu-header">
          <div class="menu-brand-wrap">
            ${s.show_logo && STATE.assets.logo ? `<img class="menu-logo" src="${STATE.assets.logo}" alt="Logo">` : ''}
            <div class="menu-brand-text">
              <div class="menu-brand-title">${m.brand_main} <span>${m.brand_accent}</span></div>
              <div class="menu-brand-badge">${m.tagline}</div>
            </div>
          </div>
          <div class="menu-contacts">
            <div class="contact-pill">
              <span class="label">Delivery:</span>
              <span class="val">${m.delivery}</span>
            </div>
            <div class="contact-pill">
              <span class="label">Instagram:</span>
              <span class="val">${m.instagram}</span>
            </div>
          </div>
        </header>
      `;
    }

    function renderCropMarksHTML() {
      const s = STATE.settings;
      if (!s.show_crop_marks || s.bleed_mm <= 0) return '';
      return `
        <div class="crop-marks">
          <div class="crop-mark crop-tl"></div>
          <div class="crop-mark crop-tr"></div>
          <div class="crop-mark crop-bl"></div>
          <div class="crop-mark crop-br"></div>
        </div>
      `;
    }

    function renderPreview() {
      const s = STATE.settings;
      const m = STATE.meta;

      const w = parseFloat(s.width_mm) || 420;
      const h = parseFloat(s.height_mm) || 297;
      const bleed = parseFloat(s.bleed_mm) || 0;
      const totalW = w + bleed * 2;
      const totalH = h + bleed * 2;

      // Escala proporcional baseada no A3 (420x297mm)
      const scaleFactor = Math.min(w / 420, h / 297);
      const fontScale = parseFloat(s.font_scale) || 1.0;

      // Atualiza @page CSS dinâmico para exportação PDF na medida exata
      document.getElementById('dynamic-page-style').innerHTML = `
        @page {
          size: ${totalW}mm ${totalH}mm;
          margin: 0;
        }
      `;

      // Atualiza badge de especificação
      document.getElementById('spec-badge').textContent =
        `${w}×${h}mm (${(w/10).toFixed(1)}×${(h/10).toFixed(1)}cm) + ${bleed}mm sangria = Final Gráfica: ${totalW}×${totalH}mm`;

      const cssVars = `
        --w-mm: ${w};
        --h-mm: ${h};
        --bleed-mm: ${bleed};
        --s: ${scaleFactor.toFixed(4)};
        --f-scale: ${fontScale.toFixed(3)};
        --line-gap: ${s.line_gap ?? 7};
        --accent-color: ${s.accent_color};
        --price-color: ${s.price_color};
        --bg-primary: ${s.bg_primary};
        --bg-card: ${s.bg_card};
      `;

      const sheetFront = document.getElementById('sheet-front');
      const sheetBack = document.getElementById('sheet-back');
      sheetFront.setAttribute('style', cssVars);
      sheetBack.setAttribute('style', cssVars);

      // Preenchimento dos Adicionais em 4 subcolunas compactas (layout editorial)
      const addsList = STATE.adicionais || [];
      const addsColCount = Math.min(4, Math.max(1, addsList.length));
      const addsBase = Math.floor(addsList.length / addsColCount);
      const addsRem = addsList.length % addsColCount;
      const addsCols = [];
      let addsOffset = 0;
      for (let c = 0; c < addsColCount; c++) {
        const count = addsBase + (c < addsRem ? 1 : 0);
        addsCols.push(addsList.slice(addsOffset, addsOffset + count));
        addsOffset += count;
      }
      const addsColsHTML = addsCols.map(col => `
        <div class="combos-col">
          ${col.map(ad => `
            <div class="m-row">
              <span class="m-name">${ad.name}</span>
              <span class="m-dots"></span>
              ${formatAlignedPriceHTML(ad.price)}
            </div>
          `).join('')}
        </div>
      `).join('');

      // Porções distribuídas em 3 colunas verticais alinhadas com Combos, Dog Salsicha e X Dog
      const porcoesList = STATE.porcoes || [];
      const porcoesPerCol = Math.max(1, Math.ceil(porcoesList.length / 3));
      const porcoesCols = [
        porcoesList.slice(0, porcoesPerCol),
        porcoesList.slice(porcoesPerCol, porcoesPerCol * 2),
        porcoesList.slice(porcoesPerCol * 2)
      ];
      const porcoesRange = porcoesList.length > 0
        ? `${porcoesList[0].num} — ${porcoesList[porcoesList.length - 1].num}`
        : '';
      const porcoesTitle = getMetaText('porcoes_title', 'Porções');
      const porcoesSub = getMetaText('porcoes_subtitle', '').trim() || porcoesRange;
      const porcoesBandHTML = porcoesList.length > 0 ? `
          <div class="menu-band-card combos-band">
            <div class="band-header">
              <div class="band-title-wrap">
                <span class="band-marker"></span>
                <h2 class="band-title">${escAttr(porcoesTitle)}</h2>
              </div>
              <span class="band-subtitle">${escAttr(porcoesSub)}</span>
            </div>
            <div class="grid-3col-combos">
              ${porcoesCols.map(col => `
                <div class="combos-col">
                  ${col.map(renderItemBlock).join('')}
                </div>
              `).join('')}
            </div>
          </div>
      ` : '';

      const combosList = STATE.combos || [];
      const combosIndiv = combosList.filter(c => !isDuoCombo(c));
      const combosDuo = combosList.filter(c => isDuoCombo(c));
      const combosIndivRange = combosIndiv.length > 0
        ? `${combosIndiv[0].num} — ${combosIndiv[combosIndiv.length - 1].num}`
        : '';
      const combosDuoRange = combosDuo.length > 0
        ? `${combosDuo[0].num} — ${combosDuo[combosDuo.length - 1].num}`
        : '';

      const combosTitle = getMetaText('combos_title', 'Combos da Arena');
      const combosInlineSub = getMetaText('combos_inline_sub', 'Batata + Refrigerante Lata').trim();
      const combosDuoTitle = getMetaText('combos_duo_title', 'Combo Duo');
      const combosDuoInlineSub = getMetaText('combos_duo_inline_sub', '2 Batatas + 1 Refrigerante 600ml').trim();
      const dogTitle = getMetaText('dog_salsicha_title', 'Dog Salsicha');
      const dogSub = getMetaText('dog_salsicha_subtitle', 'Duplo Salsicha');
      const xdogTitle = getMetaText('xdog_hamburguer_title', 'X Dog Hambúrguer');
      const xdogSub = getMetaText('xdog_hamburguer_subtitle', 'Burger 160g');
      const adicionaisTitle = getMetaText('adicionais_title', 'Adicionais');
      const adicionaisSub = getMetaText('adicionais_subtitle', 'Turbine seu Lanche ou Porção');

      const dogList = STATE.dog_salsicha || [];
      const dogRange = dogList.length > 0 ? `${dogList[0].num} — ${dogList[dogList.length - 1].num}` : '';
      const xdogList = STATE.xdog_hamburguer || [];
      const xdogRange = xdogList.length > 0 ? `${xdogList[0].num} — ${xdogList[xdogList.length - 1].num}` : '';

      // FRENTE
      sheetFront.innerHTML = `
        ${renderCropMarksHTML()}
        <div class="menu-trim-box">
          ${renderHeaderHTML()}

          ${porcoesBandHTML}

          <div class="menu-columns-3">
            <div class="menu-col-card">
              <div class="col-header">
                <div class="col-title-group">
                  <h2 class="col-title"><span class="band-marker"></span> ${escAttr(combosTitle)}</h2>
                  ${combosInlineSub ? `<span class="col-inline-sub">(${escAttr(combosInlineSub)})</span>` : ''}
                </div>
                <span class="col-count">${combosIndivRange || 'Combos'}</span>
              </div>
              <div class="col-items col-items-stacked">
                ${combosIndiv.map(renderItemBlock).join('')}
              </div>
              ${combosDuo.length > 0 ? `
                <div class="col-header sub-section-header combos-sub-header">
                  <div class="col-title-group">
                    <h2 class="col-title"><span class="band-marker"></span> ${escAttr(combosDuoTitle)}</h2>
                    ${combosDuoInlineSub ? `<span class="col-inline-sub">(${escAttr(combosDuoInlineSub)})</span>` : ''}
                  </div>
                  <span class="col-count">${combosDuoRange}</span>
                </div>
                <div class="col-items col-items-stacked">
                  ${combosDuo.map(renderItemBlock).join('')}
                </div>
              ` : ''}
            </div>

            <div class="menu-col-card">
              <div class="col-header">
                <div class="col-title-group">
                  <h2 class="col-title"><span class="band-marker"></span> ${escAttr(dogTitle)}</h2>
                  ${dogSub.trim() ? `<span class="col-inline-sub">(${escAttr(dogSub)})</span>` : ''}
                </div>
                <span class="col-count">${dogRange}</span>
              </div>
              <div class="col-items">
                ${dogList.map(renderItemBlock).join('')}
              </div>
            </div>

            <div class="menu-col-card">
              <div class="col-header">
                <div class="col-title-group">
                  <h2 class="col-title"><span class="band-marker"></span> ${escAttr(xdogTitle)}</h2>
                  ${xdogSub.trim() ? `<span class="col-inline-sub">(${escAttr(xdogSub)})</span>` : ''}
                </div>
                <span class="col-count">${xdogRange}</span>
              </div>
              <div class="col-items">
                ${xdogList.map(renderItemBlock).join('')}
              </div>
            </div>
          </div>

          <div class="menu-band-card bottom-band adds-band">
            <div class="band-header">
              <div class="band-title-wrap">
                <span class="band-marker"></span>
                <h2 class="band-title">${escAttr(adicionaisTitle)}</h2>
              </div>
              <span class="band-subtitle">${escAttr(adicionaisSub)}</span>
            </div>
            <div class="grid-4col-adds" style="grid-template-columns: repeat(${addsColCount}, minmax(0, 1fr));">
              ${addsColsHTML}
            </div>
          </div>

          <footer class="menu-footer">
            <span>Arena Juvenal — Gastronomia & Esporte</span>
            <span class="footer-notice">${escAttr(m.footer_front_right || '')}</span>
          </footer>
        </div>
      `;

      // VERSO (Almoço no Topo + 3 Colunas Verticais Paralelas + Conectividade)
      const lunchTitle = getMetaText('lunch_title', 'Almoço');
      const lunchSub = getMetaText('lunch_subtitle', '');
      const crepeTitle = getMetaText('crepe_title', 'Crepe Suíço');
      const crepeSub = getMetaText('crepe_subtitle', '');
      const sucosTitle = getMetaText('sucos_title', 'Sucos Naturais');
      const sucosSub = getMetaText('sucos_subtitle', 'Copo & Jarra');
      const cervejasTitle = getMetaText('cervejas_drinks_title', 'Cervejas & Drinks');
      const cervejasSub = getMetaText('cervejas_drinks_subtitle', 'Geladas & Doses');
      const bebidasTitle = getMetaText('bebidas_sem_alcool_title', 'Bebidas Sem Álcool');
      const bebidasSub = getMetaText('bebidas_sem_alcool_subtitle', 'Lata, 600ml & 2L');

      const lunchBandHTML = (STATE.almoco || []).length > 0 ? `
          <div class="menu-band-card lunch-highlight-bar">
            <div class="lunch-bar-title">
              <span class="l-main">${escAttr(lunchTitle)}</span>
              ${lunchSub.trim() ? `<span class="l-sub">${escAttr(lunchSub)}</span>` : ''}
            </div>
            <div class="lunch-bar-items">
              ${STATE.almoco.map(al => `
                <div class="lunch-bar-item">
                  <span class="m-name">${escAttr(al.name)}</span>
                  <span class="m-price">${escAttr(al.price)}</span>
                </div>
              `).join('')}
            </div>
          </div>
      ` : '';

      sheetBack.innerHTML = `
        ${renderCropMarksHTML()}
        <div class="menu-trim-box">
          ${renderHeaderHTML()}

          ${lunchBandHTML}

          <div class="menu-columns-3">
            <div class="menu-col-card">
              <div class="col-header">
                <h2 class="col-title"><span class="band-marker"></span> ${escAttr(crepeTitle)}</h2>
                <span class="col-count">${escAttr(crepeSub)}</span>
              </div>
              <div class="col-items col-items-stacked">
                ${STATE.crepes.map(renderItemBlock).join('')}
              </div>

              <div class="col-header sub-section-header">
                <h2 class="col-title"><span class="band-marker"></span> ${escAttr(sucosTitle)}</h2>
                <span class="col-count">${escAttr(sucosSub)}</span>
              </div>
              <div class="col-items col-items-stacked">
                ${STATE.sucos.map(renderItemBlock).join('')}
              </div>

              <div class="polpas-box">
                <div class="polpas-title">Sabores Disponíveis (Polpas)</div>
                <div class="polpas-grid">
                  ${STATE.polpas.map(p => `<div class="polpa-item">${p}</div>`).join('')}
                </div>
              </div>

              ${s.show_qr_wifi && STATE.assets.qr_wifi ? `
                <div class="wifi-qr-card">
                  <img class="wifi-qr-img" src="${STATE.assets.qr_wifi}" alt="QR Code Wi-Fi">
                  <div class="wifi-qr-info">
                    <div class="wifi-qr-title">Wi-Fi Grátis p/ Clientes</div>
                    <div class="wifi-qr-net">Rede: ${m.wifi}</div>
                    <div class="wifi-qr-sub">Aponte a câmera do celular para o QR Code ao lado e conecte-se na hora!</div>
                  </div>
                </div>
              ` : ''}
            </div>

            <div class="menu-col-card">
              <div class="col-header">
                <h2 class="col-title"><span class="band-marker"></span> ${escAttr(cervejasTitle)}</h2>
                <span class="col-count">${escAttr(cervejasSub)}</span>
              </div>
              <div class="col-items">
                ${STATE.cervejas_drinks.map(renderItemBlock).join('')}
              </div>
            </div>

            <div class="menu-col-card">
              <div class="col-header">
                <h2 class="col-title"><span class="band-marker"></span> ${escAttr(bebidasTitle)}</h2>
                <span class="col-count">${escAttr(bebidasSub)}</span>
              </div>
              <div class="col-items">
                ${STATE.bebidas_sem_alcool.map(renderItemBlock).join('')}
              </div>
            </div>
          </div>

          <div class="menu-band-card bottom-band connectivity-bar">
            <div class="connectivity-bar-items">
              <div class="connectivity-bar-item"><span class="c-label">Wi-Fi:</span><span class="c-val">${m.wifi}</span></div>
              <div class="connectivity-bar-item"><span class="c-label">Instagram:</span><span class="c-val">${m.instagram}</span></div>
              <div class="connectivity-bar-item"><span class="c-label">Delivery:</span><span class="c-val">${m.delivery}</span></div>
              <div class="connectivity-bar-item"><span class="c-label">Pagamentos:</span><span class="c-val">${m.payments}</span></div>
            </div>
          </div>

          <footer class="menu-footer">
            <span>Arena Juvenal — Gastronomia & Esporte</span>
            <span class="footer-notice">${escAttr(m.footer_back_right || '')}</span>
          </footer>
        </div>
      `;

      applyScaleContainers();
      autoFitColumns();
    }

    function autoFitColumns() {
      const sheets = [
        document.getElementById('sheet-front'),
        document.getElementById('sheet-back')
      ].filter(Boolean);
      if (sheets.length === 0) return;

      const baseScale = parseFloat(STATE.settings.font_scale) || 1.08;
      const baseGap = parseFloat(STATE.settings.line_gap);
      const safeGap = isNaN(baseGap) ? 7 : baseGap;

      // Garante ponto de partida sincronizado em AMBAS as páginas
      const setBoth = (prop, val) => {
        sheets.forEach(sh => sh.style.setProperty(prop, String(val)));
      };
      setBoth('--f-scale', baseScale);
      setBoth('--line-gap', safeGap);

      const hasAnyOverflow = () => {
        for (const sh of sheets) {
          const trimBox = sh.querySelector('.menu-trim-box');
          if (trimBox && trimBox.scrollHeight > trimBox.clientHeight + 2) {
            return true;
          }
          const cols = sh.querySelectorAll('.menu-col-card');
          for (const col of cols) {
            if (col.scrollHeight > col.clientHeight + 2) return true;
          }
        }
        return false;
      };

      if (!hasAnyOverflow()) return;

      // Passo 1: reduz o espaçamento vertical uniformemente em AMBAS as páginas
      let g = safeGap;
      while (hasAnyOverflow() && g > 1.5) {
        g = Math.max(1.5, +(g - 1.0).toFixed(1));
        setBoth('--line-gap', g);
      }

      // Passo 2: se ainda houver overflow em qualquer página/coluna, reduz --f-scale igualmente em AMBAS as páginas
      let scale = baseScale;
      while (hasAnyOverflow() && scale > 0.62) {
        scale = Math.max(0.62, +(scale - 0.02).toFixed(2));
        setBoth('--f-scale', scale);
      }
    }

    function applyScaleContainers() {
      const s = STATE.settings;
      const totalW_mm = (parseFloat(s.width_mm) || 420) + (parseFloat(s.bleed_mm) || 0) * 2;
      const totalH_mm = (parseFloat(s.height_mm) || 297) + (parseFloat(s.bleed_mm) || 0) * 2;
      const mmToPx = 3.7795275591;
      const wPx = totalW_mm * mmToPx;
      const hPx = totalH_mm * mmToPx;

      ['scale-front', 'scale-back'].forEach(id => {
        const el = document.getElementById(id);
        el.style.width = (wPx * currentZoom) + 'px';
        el.style.height = (hPx * currentZoom) + 'px';
        const sheet = el.firstElementChild;
        if (sheet) {
          sheet.style.transformOrigin = 'top left';
          sheet.style.transform = `scale(${currentZoom})`;
        }
      });
    }

    window.addEventListener('DOMContentLoaded', initApp);
  </script>
</body>
</html>
"""

studio_html = studio_html.replace("__INITIAL_DATA__", initial_data_json)

with open("sistema_cardapio.html", "w", encoding="utf-8") as f:
    f.write(studio_html)

print("sistema_cardapio.html created successfully!")
