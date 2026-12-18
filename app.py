import json
import os
import subprocess
import tempfile
import webbrowser
from threading import Timer
from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, Response
import uvicorn
import sheets_driver

app = FastAPI(title="Arena Juvenal - Studio de Cardápios & Banners")

DATA_FILE = "cardapio_data.json"
STUDIO_HTML = "sistema_cardapio.html"
HOME_HTML = "studio_home.html"
BANNER_DATA_FILE = "banner_data.json"
BANNER_LIBRARY_FILE = "banners_library.json"
BANNER_HTML = "sistema_banner.html"


def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}


def load_banner_data():
    if os.path.exists(BANNER_DATA_FILE):
        with open(BANNER_DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    import build_banner
    data = build_banner.get_default_banner_data(load_data())
    save_banner_data(data)
    return data


def save_banner_data(data: dict):
    with open(BANNER_DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def load_banner_library() -> list:
    if os.path.exists(BANNER_LIBRARY_FILE):
        with open(BANNER_LIBRARY_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            if isinstance(data, list):
                return data
    return []


def save_banner_library(items: list):
    with open(BANNER_LIBRARY_FILE, "w", encoding="utf-8") as f:
        json.dump(items, f, ensure_ascii=False, indent=2)


NUMBERED_SECTIONS = [
    "porcoes",
    "combos",
    "dog_salsicha",
    "xdog_hamburguer",
    "crepes",
    "sucos",
    "cervejas_drinks",
    "bebidas_sem_alcool",
]


def enforce_sequence(data: dict) -> dict:
    counter = 1
    for sec in NUMBERED_SECTIONS:
        for item in data.get(sec, []):
            item["num"] = f"{counter:02d}"
            counter += 1
    return data


def save_data(data: dict):
    enforce_sequence(data)
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    # Mantém a planilha local CSV sempre atualizada com os dados atuais
    try:
        sheets_driver.save_local_csv(data)
    except Exception:
        pass
    # Atualiza também o HTML standalone com os novos dados padrão
    if os.path.exists("build_studio.py"):
        subprocess.run(["python", "build_studio.py"], check=False)


def render_print_html(data: dict) -> str:
    """Gera um arquivo HTML puro (somente as 2 páginas do cardápio) na medida selecionada."""
    with open(STUDIO_HTML, "r", encoding="utf-8") as f:
        html = f.read()
    # Injeta script que aciona modo print-only limpo
    print_override = """
    <style>
      html, body { background: transparent !important; height: auto !important; overflow: visible !important; display: block !important; }
      .app-topbar, .editor-sidebar, .preview-toolbar, .page-label, .toast-msg { display: none !important; }
      .app-workspace, .preview-stage, .preview-scroll, .page-wrapper { display: block !important; padding: 0 !important; margin: 0 !important; background: none !important; overflow: visible !important; }
      .scale-container { transform: none !important; width: auto !important; height: auto !important; box-shadow: none !important; margin: 0 !important; }
      #sheet-front, #sheet-back { transform: none !important; }
    </style>
    """
    return html.replace("</head>", print_override + "\n</head>")


@app.get("/", response_class=HTMLResponse)
async def home():
    if not os.path.exists(HOME_HTML):
        import build_banner
        build_banner.build_all()
    with open(HOME_HTML, "r", encoding="utf-8") as f:
        return f.read()


@app.get("/cardapio", response_class=HTMLResponse)
async def cardapio_studio():
    with open(STUDIO_HTML, "r", encoding="utf-8") as f:
        return f.read()


@app.get("/banner", response_class=HTMLResponse)
async def banner_studio():
    if not os.path.exists(BANNER_HTML):
        import build_banner
        build_banner.build_all()
    with open(BANNER_HTML, "r", encoding="utf-8") as f:
        return f.read()


@app.get("/api/banner/data")
async def get_banner_data():
    return JSONResponse(load_banner_data())


@app.post("/api/banner/data")
async def update_banner_data(request: Request):
    data = await request.json()
    save_banner_data(data)
    return JSONResponse({"status": "ok"})


@app.get("/api/banner/library")
async def get_banner_library():
    return JSONResponse({"items": load_banner_library()})


@app.post("/api/banner/library")
async def upsert_banner_library(request: Request):
    from datetime import datetime
    body = await request.json()
    banner_data = body.get("data") or {}
    title = str(body.get("title") or "").strip()
    banner_id = str(body.get("id") or "").strip()

    s = banner_data.get("settings", {})
    w_cm = int(round(float(s.get("width_mm", 1200)) / 10.0))
    h_cm = int(round(float(s.get("height_mm", 800)) / 10.0))
    if not title:
        title = str(banner_data.get("content", {}).get("headline") or "Banner Sem Título").strip()

    now_str = datetime.now().strftime("%d/%m/%Y %H:%M")
    library = load_banner_library()

    entry = {
        "id": banner_id or f"bnr_{int(datetime.now().timestamp() * 1000)}",
        "title": title,
        "size_label": f"{w_cm}×{h_cm} cm",
        "layout": str(s.get("layout", "promo")),
        "updated_at": now_str,
        "data": banner_data,
    }

    updated = False
    if banner_id:
        for idx, it in enumerate(library):
            if it.get("id") == banner_id:
                library[idx] = entry
                updated = True
                break
    if not updated:
        library.insert(0, entry)

    save_banner_library(library)
    save_banner_data(banner_data)
    return JSONResponse({"status": "ok", "saved": entry, "items": library})


@app.delete("/api/banner/library/{banner_id}")
async def delete_banner_library(banner_id: str):
    library = [it for it in load_banner_library() if it.get("id") != banner_id]
    save_banner_library(library)
    return JSONResponse({"status": "ok", "items": library})


@app.post("/api/banner/preview-pdf")
async def preview_banner_pdf(request: Request):
    import banner_engine
    data = await request.json()

    s = data.get("settings", {})
    w_cm = int(round(float(s.get("width_mm", 1200)) / 10.0))
    h_cm = int(round(float(s.get("height_mm", 800)) / 10.0))
    pdf_filename = f"Preview_Banner_Arena_Juvenal_{w_cm}x{h_cm}cm.pdf"

    tmp_path = None
    try:
        with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
            tmp_path = tmp.name
        banner_engine.generate_banner_pdf(data, tmp_path)
        if os.path.exists(tmp_path):
            with open(tmp_path, "rb") as f:
                pdf_bytes = f.read()
            return Response(
                content=pdf_bytes,
                media_type="application/pdf",
                headers={"Content-Disposition": f'inline; filename="{pdf_filename}"'},
            )
    finally:
        if tmp_path and os.path.exists(tmp_path):
            try:
                os.remove(tmp_path)
            except OSError:
                pass

    return JSONResponse({"error": "Falha ao gerar pré-visualização do PDF do banner"}, status_code=500)


@app.post("/api/banner/export-pdf")
async def export_banner_pdf(request: Request):
    import banner_engine
    data = await request.json()
    save_banner_data(data)

    s = data.get("settings", {})
    w_cm = int(round(float(s.get("width_mm", 1200)) / 10.0))
    h_cm = int(round(float(s.get("height_mm", 800)) / 10.0))
    pdf_filename = f"Banner_Arena_Juvenal_{w_cm}x{h_cm}cm_Grafica.pdf"
    pdf_path = os.path.abspath(pdf_filename)

    banner_engine.generate_banner_pdf(data, pdf_path)
    if os.path.exists(pdf_path):
        return FileResponse(
            pdf_path,
            media_type="application/pdf",
            filename=pdf_filename,
        )

    return JSONResponse({"error": "Falha ao gerar PDF do banner"}, status_code=500)


@app.get("/api/data")
async def get_data():
    return JSONResponse(load_data())


@app.post("/api/data")
async def update_data(request: Request):
    data = await request.json()
    save_data(data)
    print_html = render_print_html(data)
    with open("Cardapio_Arena_Juvenal_Imprimir.html", "w", encoding="utf-8") as f:
        f.write(print_html)
    return JSONResponse({"status": "ok"})


@app.get("/api/sheet/export-csv")
async def export_sheet_csv():
    data = load_data()
    sheets_driver.save_local_csv(data)
    csv_text = "\ufeff" + sheets_driver.export_data_to_csv_text(data, delimiter=";")
    return Response(
        content=csv_text.encode("utf-8"),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": "attachment; filename=planilha_cardapio.csv"},
    )


@app.get("/api/sheet/aba-lanches")
async def get_aba_lanches_data():
    import generate_aba_lanches
    summary = generate_aba_lanches.generate_aba_lanches()
    with open("aba_lanches_google_sheets.tsv", "r", encoding="utf-8") as f:
        tsv_text = f.read()
    return JSONResponse({"status": "ok", "tsv": tsv_text, "summary": summary})


@app.get("/api/sheet/aba-lanches-csv")
async def download_aba_lanches_csv():
    import generate_aba_lanches
    generate_aba_lanches.generate_aba_lanches()
    with open("aba_lanches_google_sheets.csv", "rb") as f:
        content = f.read()
    return Response(
        content=content,
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": "attachment; filename=aba_lanches_google_sheets.csv"},
    )


@app.post("/api/sheet/sync-local")
async def sync_local_sheet(request: Request):
    try:
        body = {}
        try:
            body = await request.json()
        except Exception:
            body = {}
        disk_data = load_data()
        current = body.get("current_data") if isinstance(body.get("current_data"), dict) else disk_data
        if "assets" not in current and "assets" in disk_data:
            current["assets"] = disk_data["assets"]
        if not os.path.exists(sheets_driver.CSV_FILE):
            sheets_driver.save_local_csv(current)
        with open(sheets_driver.CSV_FILE, "r", encoding="utf-8-sig") as f:
            csv_text = f.read()
        updated, stats = sheets_driver.parse_csv_to_data(csv_text, current)
        save_data(updated)
        with open("Cardapio_Arena_Juvenal_Imprimir.html", "w", encoding="utf-8") as f:
            f.write(render_print_html(updated))
        return JSONResponse({"status": "ok", "data": updated, "stats": stats})
    except Exception as e:
        return JSONResponse({"error": str(e)}, status_code=400)


@app.post("/api/sheet/upload-csv")
async def upload_sheet_csv(request: Request):
    try:
        body = await request.json()
        csv_text = body.get("csv_text", "")
        disk_data = load_data()
        current = body.get("current_data") if isinstance(body.get("current_data"), dict) else disk_data
        if "assets" not in current and "assets" in disk_data:
            current["assets"] = disk_data["assets"]
        updated, stats = sheets_driver.parse_csv_to_data(csv_text, current)
        save_data(updated)
        with open("Cardapio_Arena_Juvenal_Imprimir.html", "w", encoding="utf-8") as f:
            f.write(render_print_html(updated))
        return JSONResponse({"status": "ok", "data": updated, "stats": stats})
    except Exception as e:
        return JSONResponse({"error": str(e)}, status_code=400)


@app.post("/api/sheet/sync-google")
async def sync_google_sheet(request: Request):
    try:
        body = await request.json()
        sheet_url = (body.get("sheet_url") or sheets_driver.DEFAULT_GOOGLE_SHEET_URL).strip()
        price_mode = body.get("price_mode", "atual")
        add_new_items = body.get("add_new_items", True)
        disk_data = load_data()
        current = body.get("current_data") if isinstance(body.get("current_data"), dict) else disk_data
        if "assets" not in current and "assets" in disk_data:
            current["assets"] = disk_data["assets"]
        if "settings" not in current:
            current["settings"] = {}
        current["settings"]["google_sheet_url"] = sheet_url
        current["settings"]["google_price_mode"] = price_mode
        current["settings"]["google_add_new_items"] = add_new_items
        updated, stats = sheets_driver.sync_from_google_sheet(
            sheet_url, current, price_mode=price_mode, add_new_items=add_new_items
        )
        save_data(updated)
        with open("Cardapio_Arena_Juvenal_Imprimir.html", "w", encoding="utf-8") as f:
            f.write(render_print_html(updated))
        return JSONResponse({"status": "ok", "data": updated, "stats": stats})
    except Exception as e:
        return JSONResponse({"error": str(e)}, status_code=400)


@app.post("/api/preview-pdf")
async def preview_pdf(request: Request):
    import pdf_engine
    data = await request.json()

    s = data.get("settings", {})
    w = s.get("width_mm", 420)
    h = s.get("height_mm", 297)
    preset = s.get("preset", "A3")
    pdf_filename = f"Preview_Cardapio_Arena_Juvenal_{preset}_{w}x{h}mm.pdf"

    tmp_path = None
    try:
        with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
            tmp_path = tmp.name
        pdf_engine.generate_pdf(data, tmp_path)
        if os.path.exists(tmp_path):
            with open(tmp_path, "rb") as f:
                pdf_bytes = f.read()
            return Response(
                content=pdf_bytes,
                media_type="application/pdf",
                headers={"Content-Disposition": f'inline; filename="{pdf_filename}"'},
            )
    finally:
        if tmp_path and os.path.exists(tmp_path):
            try:
                os.remove(tmp_path)
            except OSError:
                pass

    return JSONResponse({"error": "Falha ao gerar pré-visualização do PDF"}, status_code=500)


@app.post("/api/export-pdf")
async def export_pdf(request: Request):
    import pdf_engine
    data = await request.json()
    save_data(data)
    print_html_path = os.path.abspath("Cardapio_Arena_Juvenal_Imprimir.html")
    with open(print_html_path, "w", encoding="utf-8") as f:
        f.write(render_print_html(data))

    s = data.get("settings", {})
    w = s.get("width_mm", 420)
    h = s.get("height_mm", 297)
    preset = s.get("preset", "A3")
    pdf_filename = f"Cardapio_Arena_Juvenal_{preset}_{w}x{h}mm_Grafica.pdf"
    pdf_path = os.path.abspath(pdf_filename)

    pdf_engine.generate_pdf(data, pdf_path)
    if os.path.exists(pdf_path):
        return FileResponse(
            pdf_path,
            media_type="application/pdf",
            filename=pdf_filename,
        )

    return JSONResponse({"error": "Falha ao gerar PDF"}, status_code=500)


if __name__ == "__main__":
    print("=" * 65)
    print("  ARENA JUVENAL - STUDIO DE CARDAPIOS INICIADO!")
    print("  Acesse no navegador: http://localhost:8000")
    print("=" * 65)
    Timer(1.2, lambda: webbrowser.open("http://localhost:8000")).start()
    uvicorn.run(app, host="127.0.0.1", port=8000)
