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

    /* Cabeçalho do Cardápio */
    .menu-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      padding-bottom: calc(6px * var(--s, 1));
      margin-bottom: calc(8px * var(--s, 1));
      border-bottom: calc(3.5px * var(--s, 1)) solid var(--accent-color, #ffffff);
      position: relative;
      flex-shrink: 0;
    }

    .menu-brand-wrap {
      display: flex;
      align-items: center;
      gap: calc(12px * var(--s, 1));
    }

    .menu-logo {
      width: calc(46px * var(--s, 1));
      height: calc(46px * var(--s, 1));
      border-radius: 50%;
      border: calc(2px * var(--s, 1)) solid #ffffff;
      object-fit: cover;
      background: #071936;
    }

    .menu-brand-text {
      display: flex;
      align-items: baseline;
      gap: calc(10px * var(--s, 1));
    }

    .menu-brand-title {
      font-size: calc(35px * var(--s, 1) * var(--f-scale, 1));
      font-weight: 900;
      letter-spacing: calc(2px * var(--s, 1));
      text-transform: uppercase;
      color: #ffffff;
      line-height: 1;
    }

    .menu-brand-title span {
      color: var(--accent-color, #ffffff);
    }

    .menu-brand-badge {
      font-size: calc(11px * var(--s, 1) * var(--f-scale, 1));
      font-weight: 800;
      text-transform: uppercase;
      letter-spacing: calc(1.2px * var(--s, 1));
      color: #ffffff;
      background: rgba(255, 255, 255, 0.1);
      border: 1px solid rgba(255, 255, 255, 0.28);
      padding: calc(3px * var(--s, 1)) calc(8px * var(--s, 1));
      border-radius: calc(4px * var(--s, 1));
      transform: translateY(calc(-3px * var(--s, 1)));
    }

    .menu-contacts {
      display: flex;
      gap: calc(16px * var(--s, 1));
      align-items: center;
    }

    .contact-pill {
      display: flex;
      align-items: center;
      gap: calc(7px * var(--s, 1));
      background: rgba(15, 29, 51, 0.9);
      border: 1px solid #2b4570;
      border-left: calc(3.5px * var(--s, 1)) solid var(--accent-color, #ffffff);
      padding: calc(5px * var(--s, 1)) calc(12px * var(--s, 1));
      border-radius: calc(6px * var(--s, 1));
      font-size: calc(16.5px * var(--s, 1) * var(--f-scale, 1));
      font-weight: 800;
      color: #ffffff;
    }

    .contact-pill .label {
      color: #cbd5e1;
      font-weight: 800;
      font-size: calc(14px * var(--s, 1) * var(--f-scale, 1));
      text-transform: uppercase;
    }

    .contact-pill .val {
      color: #ffffff;
      font-weight: 900;
    }

    /* Faixas Superiores e Inferiores (Adicionais / Crepes / Almoço / Conectividade) */
    .menu-band-card {
      background: linear-gradient(180deg, var(--bg-card, #0e2038) 0%, #091526 100%);
      border-radius: calc(8px * var(--s, 1));
      padding: calc(8px * var(--s, 1)) calc(15px * var(--s, 1));
      border: 1px solid #26436e;
      border-top: calc(3.5px * var(--s, 1)) solid var(--accent-color, #ffffff);
      margin-bottom: calc(8px * var(--s, 1));
      flex-shrink: 0;
      box-shadow: 0 calc(4px * var(--s, 1)) calc(14px * var(--s, 1)) rgba(0, 0, 0, 0.35);
    }

    .menu-band-card.bottom-band {
      margin-top: calc(8px * var(--s, 1));
      margin-bottom: calc(5px * var(--s, 1));
    }

    .menu-band-card.connectivity-bar {
      padding: calc(10px * var(--s, 1)) calc(20px * var(--s, 1));
      display: flex;
      align-items: center;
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
      gap: calc(7px * var(--s, 1));
      white-space: nowrap;
      line-height: 1;
    }

    .connectivity-bar-item .c-label {
      font-size: calc(13.5px * var(--s, 1) * var(--f-scale, 1));
      font-weight: 800;
      color: #cbd5e1;
      text-transform: uppercase;
      letter-spacing: calc(0.4px * var(--s, 1));
    }

    .connectivity-bar-item .c-val {
      font-size: calc(14.5px * var(--s, 1) * var(--f-scale, 1));
      font-weight: 900;
      color: var(--price-color, #ffffff);
      text-transform: uppercase;
    }

    .band-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      border-bottom: 1px solid #26436e;
      padding-bottom: calc(4px * var(--s, 1));
      margin-bottom: calc(6px * var(--s, 1));
    }

    .band-title-wrap {
      display: flex;
      align-items: center;
      gap: calc(7px * var(--s, 1));
    }

    .band-marker {
      width: calc(6px * var(--s, 1));
      height: calc(15px * var(--s, 1));
      background: var(--accent-color, #ffffff);
      border-radius: calc(2px * var(--s, 1));
      display: inline-block;
    }

    .band-title {
      font-size: calc(16.5px * var(--s, 1) * var(--f-scale, 1));
      font-weight: 900;
      text-transform: uppercase;
      color: #ffffff;
      letter-spacing: calc(1px * var(--s, 1));
    }

    .band-subtitle {
      font-size: calc(13.5px * var(--s, 1) * var(--f-scale, 1));
      font-weight: 800;
      color: #ffffff;
      background: rgba(255, 255, 255, 0.1);
      padding: calc(1.5px * var(--s, 1)) calc(9px * var(--s, 1));
      border-radius: calc(4px * var(--s, 1));
      border: 1px solid rgba(255, 255, 255, 0.25);
    }

    .grid-4col {
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      column-gap: calc(24px * var(--s, 1));
      row-gap: calc(4px * var(--s, 1));
    }

    .grid-3col-band {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      column-gap: calc(24px * var(--s, 1));
      row-gap: calc(4px * var(--s, 1));
    }

    .menu-band-card.combos-band {
      margin-top: 0;
      margin-bottom: calc(8px * var(--s, 1));
    }

    .grid-3col-combos {
      display: grid;
      grid-template-columns: 1fr 1fr 1fr;
      column-gap: calc(40px * var(--s, 1));
      align-items: start;
    }

    .combos-col {
      display: flex;
      flex-direction: column;
      gap: calc(4px * var(--s, 1));
      min-width: 0;
    }

    .col-items.col-items-stacked {
      flex: 0 0 auto;
    }

    .col-header.sub-section-header {
      margin-top: calc(22px * var(--s, 1));
      margin-left: calc(-14px * var(--s, 1));
      margin-right: calc(-14px * var(--s, 1));
      padding-top: calc(14px * var(--s, 1));
      padding-left: calc(14px * var(--s, 1));
      padding-right: calc(14px * var(--s, 1));
      border-top: calc(3.5px * var(--s, 1)) solid var(--accent-color, #ffffff);
    }

    /* 3 Colunas Principais */
    .menu-columns-3 {
      display: grid;
      grid-template-columns: 1fr 1fr 1fr;
      gap: calc(12px * var(--s, 1));
      flex: 1;
      min-height: 0;
    }

    .menu-col-card {
      background: linear-gradient(180deg, var(--bg-card, #0e2038) 0%, #091526 100%);
      border-radius: calc(8px * var(--s, 1));
      padding: calc(9px * var(--s, 1)) calc(14px * var(--s, 1));
      border: 1px solid #26436e;
      border-top: calc(3.5px * var(--s, 1)) solid var(--accent-color, #ffffff);
      height: 100%;
      display: flex;
      flex-direction: column;
      box-shadow: 0 calc(4px * var(--s, 1)) calc(14px * var(--s, 1)) rgba(0, 0, 0, 0.35);
    }

    .col-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      border-bottom: 1px solid #26436e;
      padding-bottom: calc(5px * var(--s, 1));
      margin-bottom: calc(8px * var(--s, 1));
      flex-shrink: 0;
    }

    .col-title {
      font-size: calc(17px * var(--s, 1) * var(--f-scale, 1));
      font-weight: 900;
      text-transform: uppercase;
      color: #ffffff;
      letter-spacing: calc(1px * var(--s, 1));
      display: flex;
      align-items: center;
      gap: calc(7px * var(--s, 1));
    }

    .col-count {
      font-size: calc(11px * var(--s, 1) * var(--f-scale, 1));
      font-weight: 800;
      color: #ffffff;
      background: rgba(255, 255, 255, 0.1);
      padding: calc(1.5px * var(--s, 1)) calc(7px * var(--s, 1));
      border-radius: calc(4px * var(--s, 1));
    }

    .col-items {
      display: flex;
      flex-direction: column;
      justify-content: flex-start;
      flex: 1;
      gap: calc(var(--line-gap, 7) * 1px * var(--s, 1));
    }

    .col-items.compact-list {
      gap: calc(2.2px * var(--s, 1));
    }

    .m-item {
      display: flex;
      flex-direction: column;
      justify-content: center;
    }

    .m-row {
      display: flex;
      justify-content: space-between;
      align-items: baseline;
      width: 100%;
      white-space: nowrap;
      font-size: calc(13.2px * var(--s, 1) * var(--f-scale, 1));
    }

    .compact-list .m-row {
      font-size: calc(12.2px * var(--s, 1) * var(--f-scale, 1));
    }

    .m-left {
      display: flex;
      align-items: baseline;
      overflow: hidden;
      white-space: nowrap;
    }

    .m-num {
      display: inline-block;
      color: #ffffff;
      font-weight: 900;
      font-size: calc(13px * var(--s, 1) * var(--f-scale, 1));
      margin-right: calc(5px * var(--s, 1));
      flex-shrink: 0;
      font-variant-numeric: tabular-nums;
    }

    .m-name {
      font-weight: 800;
      color: #ffffff;
      text-transform: uppercase;
      white-space: nowrap;
    }

    .m-dots {
      flex: 1;
      border-bottom: 1px dotted rgba(255, 255, 255, 0.35);
      margin: 0 calc(7px * var(--s, 1));
      min-width: calc(6px * var(--s, 1));
    }

    .m-price {
      font-weight: 900;
      color: var(--price-color, #ffffff);
      font-size: calc(14px * var(--s, 1) * var(--f-scale, 1));
      white-space: nowrap;
      flex-shrink: 0;
      font-variant-numeric: tabular-nums;
    }

    .compact-list .m-price {
      font-size: calc(12.8px * var(--s, 1) * var(--f-scale, 1));
    }

    .m-desc {
      font-size: calc(10.2px * var(--s, 1) * var(--f-scale, 1));
      color: #cbd5e1;
      font-weight: 600;
      margin-top: calc(0.5px * var(--s, 1));
      line-height: 1.1;
      text-transform: uppercase;
      padding-left: calc(2px * var(--s, 1));
      white-space: normal;
    }

    /* Sub-bloco de Polpas e QR Code Wi-Fi na Coluna de Sucos */
    .polpas-box {
      background: rgba(6, 13, 24, 0.75);
      border: 1px solid #26436e;
      border-radius: calc(6px * var(--s, 1));
      padding: calc(10px * var(--s, 1)) calc(12px * var(--s, 1));
      margin-top: calc(10px * var(--s, 1));
    }

    .polpas-title {
      font-size: calc(12px * var(--s, 1) * var(--f-scale, 1));
      font-weight: 900;
      color: #ffffff;
      text-transform: uppercase;
      letter-spacing: calc(0.8px * var(--s, 1));
      margin-bottom: calc(8px * var(--s, 1));
      border-bottom: 1px dashed #3b5a8a;
      padding-bottom: calc(4px * var(--s, 1));
    }

    .polpas-grid {
      display: grid;
      grid-template-columns: 1fr 1fr;
      column-gap: calc(12px * var(--s, 1));
      row-gap: calc(6px * var(--s, 1));
    }

    .polpa-item {
      font-size: calc(12.5px * var(--s, 1) * var(--f-scale, 1));
      font-weight: 800;
      color: #ffffff;
      text-transform: uppercase;
      display: flex;
      align-items: center;
    }

    .polpa-item::before {
      content: "•";
      color: #ffffff;
      margin-right: calc(5px * var(--s, 1));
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
      padding-top: calc(4px * var(--s, 1));
      font-size: calc(11px * var(--s, 1) * var(--f-scale, 1));
      color: #94a3b8;
      flex-shrink: 0;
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
      .app-topbar, .editor-sidebar, .preview-toolbar, .page-label, .toast-msg {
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
        <button class="nav-tab" onclick="switchTab('porcoes')">🍟 01-13 Porções</button>
        <button class="nav-tab" onclick="switchTab('dog_salsicha')">🌭 14-22 Dog</button>
        <button class="nav-tab" onclick="switchTab('xdog_hamburguer')">🍔 23-33 X-Dog</button>
        <button class="nav-tab" onclick="switchTab('combos')">🔥 93-100 Combos</button>
        <button class="nav-tab" onclick="switchTab('almoco')">🍽️ Almoço</button>
        <button class="nav-tab" onclick="switchTab('crepes')">🥞 34-42 Crepes</button>
        <button class="nav-tab" onclick="switchTab('sucos')">🧃 43-46 Sucos</button>
        <button class="nav-tab" onclick="switchTab('cervejas_drinks')">🍺 47-65 Cervejas</button>
        <button class="nav-tab" onclick="switchTab('bebidas_sem_alcool')">🥤 66-90 Bebidas</button>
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
          <div class="page-label">Página 1 — Frente do Cardápio (Porções, Dogs, Combos da Arena + Adicionais + Almoço)</div>
          <div class="scale-container" id="scale-front">
            <div class="menu-sheet" id="sheet-front"></div>
          </div>
        </div>

        <!-- PÁGINA 2: VERSO -->
        <div class="page-wrapper" id="wrapper-back">
          <div class="page-label">Página 2 — Verso do Cardápio (Itens 34 ao 90 + Polpas + Conectividade)</div>
          <div class="scale-container" id="scale-back">
            <div class="menu-sheet" id="sheet-back"></div>
          </div>
        </div>
      </div>
    </main>
  </div>

  <div class="toast-msg" id="toast">Salvo com sucesso!</div>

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
        const res = await fetch('/api/sheet/sync-local', { method: 'POST' });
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
          body: JSON.stringify({ csv_text: text })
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
            add_new_items: addNewItems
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
        STATE.settings.bg_primary = '#080c14';
        STATE.settings.bg_card = '#111a2e';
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
                <option value="arena-white" ${s.theme === 'arena-white' ? 'selected' : ''}>Original Arena Juvenal (Azul Marinho & Branco Negrito)</option>
                <option value="arena-neon" ${s.theme === 'arena-neon' ? 'selected' : ''}>Dark Esportivo (Azul Marinho & Verde Arena)</option>
                <option value="arena-gold" ${s.theme === 'arena-gold' ? 'selected' : ''}>Gastronomia Premium (Azul Noturno & Dourado)</option>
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
      const sectionLabels = {
        adicionais: '➕ Adicionais (Faixa Inferior — Frente)',
        porcoes: '🍟 Porções (Coluna 1 — Frente)',
        dog_salsicha: '🌭 Dog Salsicha (Coluna 2 — Frente)',
        xdog_hamburguer: '🍔 X Dog Hambúrguer (Coluna 3 — Frente)',
        combos: '🔥 Combos da Arena (Topo da Frente)',
        almoco: '🍽️ Almoço (Rodapé da Frente)',
        crepes: '🥞 Crepe Suíço (Coluna 1 Topo — Verso)',
        sucos: '🧃 Sucos & Sabores de Polpas (Coluna 1 Base — Verso)',
        cervejas_drinks: '🍺 Cervejas & Drinks (Coluna 2 — Verso)',
        bebidas_sem_alcool: '🥤 Bebidas Sem Álcool (Coluna 3 — Verso)'
      };

      const list = STATE[currentTab] || [];
      const hasNum = ['porcoes', 'dog_salsicha', 'xdog_hamburguer', 'crepes', 'sucos', 'cervejas_drinks', 'bebidas_sem_alcool', 'combos'].includes(currentTab);

      let html = `
        <div class="editor-section-title">
          <span>${sectionLabels[currentTab] || currentTab}</span>
          <button class="btn btn-sm btn-primary" onclick="addItem('${currentTab}', ${hasNum})">+ Novo Item</button>
        </div>
      `;

      list.forEach((item, idx) => {
        if (hasNum) {
          html += `
            <div class="item-editor-card">
              <div class="item-editor-top">
                <input class="field-input" value="${item.num || ''}" placeholder="Nº" title="Digite o novo número e pressione Enter para reposicionar na sequência" onchange="changeItemNumber('${currentTab}', ${idx}, this.value)">
                <input class="field-input" value="${item.name || ''}" placeholder="Nome do item" oninput="updateItem('${currentTab}', ${idx}, 'name', this.value)">
                <input class="field-input" value="${item.price || ''}" placeholder="Preço" oninput="updateItem('${currentTab}', ${idx}, 'price', this.value)">
                <div class="item-actions">
                  <button class="btn btn-icon" onclick="moveItem('${currentTab}', ${idx}, -1)" title="Subir na sequência" ${idx === 0 ? 'disabled style="opacity:0.35;cursor:default;"' : ''}>↑</button>
                  <button class="btn btn-icon" onclick="moveItem('${currentTab}', ${idx}, 1)" title="Descer na sequência" ${idx === list.length - 1 ? 'disabled style="opacity:0.35;cursor:default;"' : ''}>↓</button>
                  <button class="btn btn-icon" onclick="insertItemAfter('${currentTab}', ${idx})" title="Inserir novo item logo abaixo">+</button>
                  <button class="btn btn-icon btn-danger" onclick="removeItem('${currentTab}', ${idx})" title="Remover item">✕</button>
                </div>
              </div>
              <input class="field-input" style="font-size:11.5px;color:#cbd5e1;" value="${item.desc || ''}" placeholder="Descrição / Ingredientes (opcional)" oninput="updateItem('${currentTab}', ${idx}, 'desc', this.value)">
            </div>
          `;
        } else {
          html += `
            <div class="item-editor-card">
              <div class="item-editor-top no-num">
                <input class="field-input" value="${item.name || ''}" placeholder="Nome" oninput="updateItem('${currentTab}', ${idx}, 'name', this.value)">
                <input class="field-input" value="${item.price || ''}" placeholder="Preço" oninput="updateItem('${currentTab}', ${idx}, 'price', this.value)">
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

    const NUMBERED_SECTIONS = [
      'porcoes',
      'dog_salsicha',
      'xdog_hamburguer',
      'crepes',
      'sucos',
      'cervejas_drinks',
      'bebidas_sem_alcool',
      'combos'
    ];

    function resequenceAll() {
      let counter = 1;
      const ranges = {};
      NUMBERED_SECTIONS.forEach(sec => {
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

      // Atualiza os rótulos das abas com a numeração atualizada de cada lista
      const tabMeta = {
        porcoes: `🍟 ${ranges.porcoes} Porções`,
        dog_salsicha: `🌭 ${ranges.dog_salsicha} Dog`,
        xdog_hamburguer: `🍔 ${ranges.xdog_hamburguer} X-Dog`,
        crepes: `🥞 ${ranges.crepes} Crepes`,
        sucos: `🧃 ${ranges.sucos} Sucos`,
        cervejas_drinks: `🍺 ${ranges.cervejas_drinks} Cervejas`,
        bebidas_sem_alcool: `🥤 ${ranges.bebidas_sem_alcool} Bebidas`,
        combos: `🔥 ${ranges.combos} Combos`
      };
      document.querySelectorAll('.nav-tab').forEach(btn => {
        const onclick = btn.getAttribute('onclick') || '';
        Object.keys(tabMeta).forEach(sec => {
          if (onclick.includes(`'${sec}'`)) {
            btn.textContent = tabMeta[sec];
          }
        });
      });
    }

    function changeItemNumber(section, idx, newVal) {
      const arr = STATE[section];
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
      const secStartNum = parseInt(arr[0].num, 10);
      let targetIdx;
      if (parsed >= secStartNum) {
        targetIdx = parsed - secStartNum;
      } else {
        targetIdx = parsed - 1;
      }
      targetIdx = Math.max(0, Math.min(arr.length - 1, targetIdx));

      // Move o item para a posição correspondente e renumera toda a sequência sem duplicatas
      const [movedItem] = arr.splice(idx, 1);
      arr.splice(targetIdx, 0, movedItem);

      resequenceAll();
      persistLocal();
      renderEditor();
      renderPreview();
      showToast(`🔢 Sequência atualizada automaticamente (item movido para #${movedItem.num})!`);
    }

    function moveItem(section, idx, dir) {
      const arr = STATE[section];
      const target = idx + dir;
      if (!arr || target < 0 || target >= arr.length) return;
      const temp = arr[idx];
      arr[idx] = arr[target];
      arr[target] = temp;
      resequenceAll();
      persistLocal();
      renderEditor();
      renderPreview();
    }

    function insertItemAfter(section, idx) {
      const arr = STATE[section];
      const newItem = { num: '00', name: 'Novo Produto', price: 'R$ 10,00', desc: '' };
      arr.splice(idx + 1, 0, newItem);
      resequenceAll();
      persistLocal();
      renderEditor();
      renderPreview();
      showToast(`➕ Produto #${newItem.num} inserido! Numeração seguinte recalculada.`);
    }

    function updateItem(section, idx, field, value) {
      STATE[section][idx][field] = value;
      persistLocal();
      renderPreview();
    }

    function addItem(section, hasNum) {
      if (hasNum) {
        const newItem = { num: '00', name: 'Novo Produto', price: 'R$ 10,00', desc: '' };
        STATE[section].push(newItem);
        resequenceAll();
        showToast(`➕ Produto #${newItem.num} adicionado! Sequência atualizada automaticamente.`);
      } else {
        STATE[section].push({ name: 'Novo Item', price: 'R$ 5,00' });
      }
      persistLocal();
      renderEditor();
      renderPreview();
    }

    function removeItem(section, idx) {
      STATE[section].splice(idx, 1);
      resequenceAll();
      persistLocal();
      renderEditor();
      renderPreview();
      showToast('🗑️ Item removido e sequência renumerada automaticamente!');
    }

    // =========================================================================
    // RENDERIZAÇÃO DO CARDÁPIO (FRENTE & VERSO) COM AUTO-ESCALA MATEMÁTICA
    // =========================================================================
    function renderItemBlock(item) {
      return `
        <div class="m-item">
          <div class="m-row">
            <div class="m-left">
              ${item.num ? `<span class="m-num">${item.num} -</span>` : ''}
              <span class="m-name">${item.name}</span>
            </div>
            <span class="m-dots"></span>
            <span class="m-price">${item.price}</span>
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

      // Preenchimento dos Adicionais em 3 subcolunas balanceadas e alinhadas com as 3 colunas superiores
      const addsList = STATE.adicionais || [];
      const addsBase = Math.floor(addsList.length / 3);
      const addsRem = addsList.length % 3;
      const addsCols = [];
      let addsOffset = 0;
      for (let c = 0; c < 3; c++) {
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
              <span class="m-price">${ad.price}</span>
            </div>
          `).join('')}
        </div>
      `).join('');

      // Combos da Arena distribuídos em 3 colunas verticais alinhadas com Porções, Dog Salsicha e X Dog
      const combosList = STATE.combos || [];
      const combosPerCol = Math.max(1, Math.ceil(combosList.length / 3));
      const combosCols = [
        combosList.slice(0, combosPerCol),
        combosList.slice(combosPerCol, combosPerCol * 2),
        combosList.slice(combosPerCol * 2)
      ];
      const combosRange = combosList.length > 0
        ? `${combosList[0].num} - ${combosList[combosList.length - 1].num}`
        : '';
      const combosSubBase = m.combos_subtitle || 'Lanche + Batata 150g + Bebida / Porções';
      const combosSubText = combosRange ? `${combosSubBase}  |  ${combosRange}` : combosSubBase;
      const combosBandHTML = combosList.length > 0 ? `
          <div class="menu-band-card combos-band">
            <div class="band-header">
              <div class="band-title-wrap">
                <span class="band-marker"></span>
                <h2 class="band-title">${m.combos_title || 'Combos da Arena'}</h2>
              </div>
              <span class="band-subtitle">${combosSubText}</span>
            </div>
            <div class="grid-3col-combos">
              ${combosCols.map(col => `
                <div class="combos-col">
                  ${col.map(renderItemBlock).join('')}
                </div>
              `).join('')}
            </div>
          </div>
      ` : '';

      // FRENTE
      sheetFront.innerHTML = `
        ${renderCropMarksHTML()}
        <div class="menu-trim-box">
          ${renderHeaderHTML()}

          ${combosBandHTML}

          <div class="menu-columns-3">
            <div class="menu-col-card">
              <div class="col-header">
                <h2 class="col-title"><span class="band-marker"></span> Porções</h2>
                <span class="col-count">01 — ${String(STATE.porcoes.length).padStart(2, '0')}</span>
              </div>
              <div class="col-items">
                ${STATE.porcoes.map(renderItemBlock).join('')}
              </div>
            </div>

            <div class="menu-col-card">
              <div class="col-header">
                <h2 class="col-title"><span class="band-marker"></span> Dog Salsicha</h2>
                <span class="col-count">Duplo Salsicha</span>
              </div>
              <div class="col-items">
                ${STATE.dog_salsicha.map(renderItemBlock).join('')}
              </div>
            </div>

            <div class="menu-col-card">
              <div class="col-header">
                <h2 class="col-title"><span class="band-marker"></span> X Dog Hambúrguer</h2>
                <span class="col-count">Hambúrguer Artesanal 160g</span>
              </div>
              <div class="col-items">
                ${STATE.xdog_hamburguer.map(renderItemBlock).join('')}
              </div>
            </div>
          </div>

          <div class="menu-band-card bottom-band">
            <div class="band-header">
              <div class="band-title-wrap">
                <span class="band-marker"></span>
                <h2 class="band-title">Adicionais</h2>
              </div>
              <span class="band-subtitle">Turbine seu Lanche ou Porção</span>
            </div>
            <div class="grid-3col-combos">
              ${addsColsHTML}
            </div>
          </div>

          <div class="menu-band-card bottom-band">
            <div class="band-header">
              <div class="band-title-wrap">
                <span class="band-marker"></span>
                <h2 class="band-title">${m.lunch_title}</h2>
              </div>
              <span class="band-subtitle">${m.lunch_subtitle}</span>
            </div>
            <div class="grid-4col">
              ${STATE.almoco.map(al => `
                <div class="m-row">
                  <span class="m-name">${al.name}</span>
                  <span class="m-dots"></span>
                  <span class="m-price">${al.price}</span>
                </div>
              `).join('')}
            </div>
          </div>

          <footer class="menu-footer">
            <span>Arena Juvenal • Gastronomia e Esporte</span>
            <span>${m.footer_front_right}</span>
          </footer>
        </div>
      `;

      // VERSO (3 Colunas Verticais Paralelas: Col 1 = Crepe Suíço + Sucos + Polpas | Col 2 = Cervejas & Drinks | Col 3 = Bebidas Sem Álcool)
      sheetBack.innerHTML = `
        ${renderCropMarksHTML()}
        <div class="menu-trim-box">
          ${renderHeaderHTML()}

          <div class="menu-columns-3">
            <div class="menu-col-card">
              <div class="col-header">
                <h2 class="col-title"><span class="band-marker"></span> ${m.crepe_title}</h2>
                <span class="col-count">${m.crepe_subtitle}</span>
              </div>
              <div class="col-items col-items-stacked">
                ${STATE.crepes.map(renderItemBlock).join('')}
              </div>

              <div class="col-header sub-section-header">
                <h2 class="col-title"><span class="band-marker"></span> Sucos Naturais</h2>
                <span class="col-count">Copo & Jarra</span>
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
                <h2 class="col-title"><span class="band-marker"></span> Cervejas & Drinks</h2>
                <span class="col-count">Geladas & Doses</span>
              </div>
              <div class="col-items">
                ${STATE.cervejas_drinks.map(renderItemBlock).join('')}
              </div>
            </div>

            <div class="menu-col-card">
              <div class="col-header">
                <h2 class="col-title"><span class="band-marker"></span> Bebidas Sem Álcool</h2>
                <span class="col-count">Lata, 600ml & 2L</span>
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
            <span>Arena Juvenal • Gastronomia e Esporte</span>
            <span>${m.footer_back_right}</span>
          </footer>
        </div>
      `;

      applyScaleContainers();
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
