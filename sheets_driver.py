import csv
import io
import json
import os
import re
import unicodedata
import zipfile
import xml.etree.ElementTree as ET
import requests

DATA_FILE = "cardapio_data.json"
CSV_FILE = "planilha_cardapio.csv"
DEFAULT_GOOGLE_SHEET_URL = os.getenv("GOOGLE_SHEET_URL", "")

SECTIONS_ORDER = [
    "adicionais",
    "porcoes",
    "dog_salsicha",
    "xdog_hamburguer",
    "combos",
    "almoco",
    "crepes",
    "sucos",
    "cervejas_drinks",
    "bebidas_sem_alcool",
    "polpas",
    "meta",
]

SECTION_LABELS = {
    "adicionais": "Adicionais",
    "porcoes": "Porções",
    "dog_salsicha": "Dog Salsicha",
    "xdog_hamburguer": "X Dog Hambúrguer",
    "combos": "Combos da Arena",
    "almoco": "Almoço",
    "crepes": "Crepe Suíço",
    "sucos": "Sucos Naturais",
    "cervejas_drinks": "Cervejas & Drinks",
    "bebidas_sem_alcool": "Bebidas Sem Álcool",
    "polpas": "Polpas",
    "meta": "Configurações",
}

NUMBERED_SECTIONS = [
    "porcoes",
    "dog_salsicha",
    "xdog_hamburguer",
    "crepes",
    "sucos",
    "cervejas_drinks",
    "bebidas_sem_alcool",
    "combos",
]

META_LABELS = {
    "delivery": "Telefone Delivery",
    "instagram": "Instagram",
    "wifi": "Wi-Fi",
    "payments": "Formas de Pagamento",
    "combos_title": "Título Combos",
    "combos_subtitle": "Subtítulo Combos",
    "lunch_title": "Título Almoço",
    "lunch_subtitle": "Subtítulo Almoço",
    "crepe_title": "Título Crepes",
    "crepe_subtitle": "Subtítulo Crepes",
    "footer_front_right": "Aviso Rodapé Frente",
    "footer_back_right": "Aviso Rodapé Verso",
}


def _norm(text: str) -> str:
    if not text:
        return ""
    s = unicodedata.normalize("NFD", str(text).strip().lower())
    s = "".join(ch for ch in s if unicodedata.category(ch) != "Mn")
    s = re.sub(r"[^a-z0-9]+", "_", s).strip("_")
    return s


SECTION_ALIASES = {
    "adicionais": "adicionais",
    "adicional": "adicionais",
    "porcoes": "porcoes",
    "porcao": "porcoes",
    "dog_salsicha": "dog_salsicha",
    "dog": "dog_salsicha",
    "dogs": "dog_salsicha",
    "cachorro_quente": "dog_salsicha",
    "xdog_hamburguer": "xdog_hamburguer",
    "x_dog_hamburguer": "xdog_hamburguer",
    "xdog": "xdog_hamburguer",
    "x_dog": "xdog_hamburguer",
    "hamburguer": "xdog_hamburguer",
    "lanche": "xdog_hamburguer",
    "lanches": "xdog_hamburguer",
    "combos": "combos",
    "combo": "combos",
    "combos_da_arena": "combos",
    "almoco": "almoco",
    "ficha_tecnica_marmitas": "almoco",
    "marmitas": "almoco",
    "crepes": "crepes",
    "crepe": "crepes",
    "crepe_suico": "crepes",
    "sucos": "sucos",
    "suco": "sucos",
    "sucos_naturais": "sucos",
    "cervejas_drinks": "cervejas_drinks",
    "cervejas": "cervejas_drinks",
    "cerveja": "cervejas_drinks",
    "drinks": "cervejas_drinks",
    "bebidas_alcoolicas": "cervejas_drinks",
    "bebidas_sem_alcool": "bebidas_sem_alcool",
    "bebidas": "bebidas_sem_alcool",
    "refrigerantes": "bebidas_sem_alcool",
    "sem_alcool": "bebidas_sem_alcool",
    "polpas": "polpas",
    "polpa": "polpas",
    "sabores_polpas": "polpas",
    "meta": "meta",
    "configuracoes": "meta",
    "config": "meta",
    "dados": "meta",
}

META_ALIASES = {_norm(v): k for k, v in META_LABELS.items()}
for k in META_LABELS:
    META_ALIASES[_norm(k)] = k


def resolve_section(raw_cat: str) -> str:
    norm_cat = _norm(raw_cat)
    if norm_cat in SECTION_ALIASES:
        return SECTION_ALIASES[norm_cat]
    for alias, target in SECTION_ALIASES.items():
        if alias in norm_cat:
            return target
    return ""


def format_price(raw_price: str) -> str:
    p = str(raw_price or "").strip()
    if not p:
        return ""
    p_clean = p.upper().replace("R$", "").strip()
    if re.match(r"^\d+([.,]\d{1,4})?$", p_clean):
        val = float(p_clean.replace(",", "."))
        formatted = f"{val:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
        return f"R$ {formatted}"
    if not p.upper().startswith("R$") and re.match(r"^\d", p):
        return f"R$ {p}"
    return p


def export_data_to_csv_text(data: dict, delimiter: str = ";") -> str:
    output = io.StringIO()
    writer = csv.writer(output, delimiter=delimiter, lineterminator="\n")
    writer.writerow(["Categoria", "Numero", "Nome", "Preco", "Descricao"])

    for sec in [
        "adicionais",
        "porcoes",
        "dog_salsicha",
        "xdog_hamburguer",
        "almoco",
        "crepes",
        "sucos",
        "cervejas_drinks",
        "bebidas_sem_alcool",
    ]:
        label = SECTION_LABELS.get(sec, sec)
        for item in data.get(sec, []):
            writer.writerow([
                label,
                item.get("num", ""),
                item.get("name", ""),
                item.get("price", ""),
                item.get("desc", ""),
            ])

    for polpa in data.get("polpas", []):
        writer.writerow([SECTION_LABELS["polpas"], "", polpa, "", "Sabor de polpa disponível"])

    meta = data.get("meta", {})
    for key, label in META_LABELS.items():
        if key in meta:
            writer.writerow([SECTION_LABELS["meta"], "", label, meta[key], f"chave:{key}"])

    return output.getvalue()


def save_local_csv(data: dict, filepath: str = CSV_FILE) -> str:
    csv_text = export_data_to_csv_text(data, delimiter=";")
    with open(filepath, "w", encoding="utf-8-sig", newline="") as f:
        f.write(csv_text)
    return os.path.abspath(filepath)


def resequence_numbered(data: dict) -> dict:
    counter = 1
    for sec in NUMBERED_SECTIONS:
        for item in data.get(sec, []):
            item["num"] = f"{counter:02d}"
            counter += 1
    return data


def parse_csv_to_data(csv_text: str, current_data: dict) -> tuple[dict, dict]:
    """Lê um CSV (do Google Sheets ou do Excel) e atualiza o dicionário do cardápio."""
    clean_text = csv_text.lstrip("\ufeff").strip()
    if not clean_text:
        raise ValueError("A planilha enviada está vazia.")

    first_line = clean_text.splitlines()[0]
    if ";" in first_line and first_line.count(";") >= first_line.count(","):
        delimiter = ";"
    elif "\t" in first_line:
        delimiter = "\t"
    else:
        delimiter = ","

    reader = csv.reader(io.StringIO(clean_text), delimiter=delimiter)
    rows = list(reader)
    if len(rows) < 2:
        raise ValueError("A planilha precisa ter cabeçalho e pelo menos 1 linha de dados.")

    header = [_norm(h) for h in rows[0]]

    def find_col(candidates, default_idx):
        for idx, h in enumerate(header):
            for c in candidates:
                if c in h:
                    return idx
        return default_idx

    col_cat = find_col(["categoria", "secao", "grupo", "aba", "tipo", "section", "category"], 0)
    col_num = find_col(["num", "numero", "cod", "id", "ordem"], 1)
    col_name = find_col(["nome", "produto", "item", "titulo", "lanche", "prato", "name"], 2)
    col_price = find_col(["preco", "valor", "rs", "price", "custo"], 3)
    col_desc = find_col(["desc", "descricao", "ingrediente", "detalhe", "obs", "subtitulo"], 4)

    new_sections = {
        "adicionais": [],
        "porcoes": [],
        "dog_salsicha": [],
        "xdog_hamburguer": [],
        "almoco": [],
        "crepes": [],
        "sucos": [],
        "cervejas_drinks": [],
        "bebidas_sem_alcool": [],
        "polpas": [],
    }
    touched_sections = set()
    meta_updates = {}
    total_imported = 0

    for row in rows[1:]:
        if not row or all(not str(c).strip() for c in row):
            continue

        def get_cell(idx):
            return str(row[idx]).strip() if idx < len(row) else ""

        raw_cat = get_cell(col_cat)
        sec = resolve_section(raw_cat)
        if not sec:
            continue

        name = get_cell(col_name)
        raw_price = get_cell(col_price)
        desc = get_cell(col_desc)
        num = get_cell(col_num)

        if not name:
            continue

        touched_sections.add(sec)

        if sec == "polpas":
            for p in name.split(","):
                p_clean = p.strip()
                if p_clean and p_clean not in new_sections["polpas"]:
                    new_sections["polpas"].append(p_clean)
                    total_imported += 1
        elif sec == "meta":
            m_key = None
            if "chave:" in desc:
                m_key = desc.split("chave:")[-1].strip()
            if not m_key:
                m_key = META_ALIASES.get(_norm(name))
            if m_key and raw_price:
                meta_updates[m_key] = raw_price
                total_imported += 1
        elif sec in ("adicionais", "almoco"):
            new_sections[sec].append({
                "name": name,
                "price": format_price(raw_price),
            })
            total_imported += 1
        else:
            new_sections[sec].append({
                "num": num or "00",
                "name": name,
                "price": format_price(raw_price),
                "desc": desc,
            })
            total_imported += 1

    if total_imported == 0:
        raise ValueError(
            "Nenhum item válido foi encontrado. Verifique se as colunas são: Categoria, Numero, Nome, Preco, Descricao."
        )

    updated = json.loads(json.dumps(current_data))
    for sec, items in new_sections.items():
        if sec in touched_sections and len(items) > 0:
            updated[sec] = items

    if meta_updates:
        if "meta" not in updated:
            updated["meta"] = {}
        updated["meta"].update(meta_updates)

    resequence_numbered(updated)

    stats = {
        "total_rows_imported": total_imported,
        "sections_updated": [SECTION_LABELS.get(s, s) for s in touched_sections],
        "changes": [f"{total_imported} itens carregados da planilha CSV"],
    }
    return updated, stats


# ==============================================================================
# DRIVER INTELIGENTE PARA PLANILHA MULTI-ABAS DO GOOGLE SHEETS (ARENA JUVENAL)
# ==============================================================================
def extract_google_sheet_id(sheet_url_or_id: str) -> str:
    s = (sheet_url_or_id or "").strip()
    if not s:
        raise ValueError("Informe o link ou ID da planilha do Google Sheets.")
    id_match = re.search(r"/spreadsheets/d/([a-zA-Z0-9-_]+)", s)
    if id_match:
        return id_match.group(1)
    if re.match(r"^[a-zA-Z0-9-_]{20,}$", s):
        return s
    raise ValueError("Link ou ID do Google Sheets inválido.")


def get_google_sheet_tabs(sheet_id: str) -> list[str]:
    """Obtém a lista de todas as abas visíveis da planilha do Google Sheets."""
    xlsx_url = f"https://docs.google.com/spreadsheets/d/{sheet_id}/export?format=xlsx"
    resp = requests.get(xlsx_url, timeout=20)
    if resp.status_code != 200:
        return []
    try:
        z = zipfile.ZipFile(io.BytesIO(resp.content))
        xml_bytes = z.read("xl/workbook.xml")
        root = ET.fromstring(xml_bytes)
        tabs = []
        for elem in root.iter():
            if elem.tag.endswith("sheet"):
                name = elem.attrib.get("name")
                if name:
                    tabs.append(name)
        return tabs
    except Exception:
        return []


def fetch_tab_rows(sheet_id: str, tab_name: str) -> list[list[str]]:
    url = f"https://docs.google.com/spreadsheets/d/{sheet_id}/gviz/tq?tqx=out:csv&sheet={requests.utils.quote(tab_name)}"
    resp = requests.get(url, timeout=15)
    if resp.status_code != 200:
        return []
    resp.encoding = "utf-8"
    text = resp.text.lstrip("\ufeff").strip()
    if not text or text.startswith("<!DOCTYPE"):
        return []
    return list(csv.reader(io.StringIO(text)))


def _clean_ingredient_label(ing: str) -> str:
    """Transforma nomes técnicos da ficha técnica em descrição limpa para o cardápio."""
    s = ing.strip()
    low = _norm(s)
    if any(k in low for k in ["papel_acoplado", "saco_kraft", "rateio", "embalagem", "sacola", "pote_plastico", "soma_direta"]):
        return ""
    if "pao" in low:
        return "Pão"
    if "hamburguer" in low:
        return "hambúrguer"
    if "queijo" in low or "mussarela" in low:
        return "queijo"
    if "maionese" in low:
        return "maionese da casa"
    if "tomate" in low:
        return "tomate"
    if "alface" in low:
        return "alface"
    if "bacon" in low:
        return "bacon"
    if "ovo" in low:
        return "ovo"
    if "milho" in low:
        return "milho"
    if "frango" in low or "sassami" in low:
        return "filé de frango"
    if "calabresa" in low:
        return "calabresa"
    if "cebola" in low:
        return "cebola"
    if "alcatra" in low:
        return "alcatra"
    # Remove parênteses técnicos
    s = re.sub(r"\([^)]*\)", "", s).strip()
    return s


def _match_and_upsert(section_list: list[dict], sheet_name: str, price: str, desc: str, aliases: list[tuple[str, str]], price_only_desc: bool = False) -> tuple[str, str]:
    """
    Procura um item na seção do cardápio (por nome exato, por apelido mapeado ou por palavras-chave).
    Se encontrar, atualiza o preço (e descrição quando aplicável). Se não encontrar, adiciona ao cardápio!
    Retorna (status_acao, descricao_log).
    """
    norm_sheet = _norm(sheet_name)
    formatted_price = format_price(price)
    if not formatted_price:
        return ("ignored", "")

    # 1. Tenta pelo mapa de equivalência entre Ficha Técnica e Cardápio
    target_norm = None
    for pat_sheet, pat_menu in aliases:
        if pat_sheet == norm_sheet or pat_sheet in norm_sheet:
            target_norm = pat_menu
            break

    matched_item = None
    for item in section_list:
        n_item = _norm(item.get("name", ""))
        if n_item == norm_sheet or (target_norm and target_norm in n_item):
            matched_item = item
            break

    if matched_item:
        old_price = matched_item.get("price", "")
        old_name = matched_item.get("name", "")
        matched_item["price"] = formatted_price
        if desc and not price_only_desc and not matched_item.get("desc"):
            matched_item["desc"] = desc
        if old_price != formatted_price:
            return ("updated", f"{old_name}: {old_price} → {formatted_price}")
        return ("unchanged", f"{old_name} mantido em {formatted_price}")
    else:
        # Novo item que está na planilha e não estava no cardápio
        clean_title = sheet_name.strip()
        if clean_title.isupper():
            clean_title = clean_title.title().replace("X-", "X Dog ").replace("Pf ", "PF ")
        new_entry = {
            "num": "00",
            "name": clean_title,
            "price": formatted_price,
            "desc": "" if price_only_desc else desc,
        }
        if section_list and "num" not in section_list[0]:
            new_entry.pop("num", None)
            new_entry.pop("desc", None)
        section_list.append(new_entry)
        return ("added", f"+ Novo na planilha: {clean_title} ({formatted_price})")


def sync_from_google_sheet(sheet_url_or_id: str, current_data: dict, price_mode: str = "atual", add_new_items: bool = True) -> tuple[dict, dict]:
    """
    Sincroniza o Cardápio diretamente com a planilha do Google Sheets.
    Suporta tanto:
    1) A planilha de Gestão & Ficha Técnica da Arena Juvenal (múltiplas abas: Porcoes, Lanches, Bebidas, Ficha_Tecnica_Marmitas)
    2) Uma planilha direta no formato padrão do Cardápio (Categoria, Numero, Nome, Preco, Descricao)
    """
    sheet_id = extract_google_sheet_id(sheet_url_or_id)
    tabs = get_google_sheet_tabs(sheet_id)

    updated = json.loads(json.dumps(current_data))
    changes = []
    updated_count = 0
    added_count = 0
    checked_count = 0
    sections_touched = set()

    # Caso 1: Existe uma aba chamada "Cardapio" ou a primeira aba tem cabeçalho "Categoria;Numero;Nome;Preco"
    for candidate_tab in (["Cardapio", "Cardápio"] + tabs[:1]):
        if candidate_tab in tabs:
            rows = fetch_tab_rows(sheet_id, candidate_tab)
            if rows and len(rows[0]) >= 4:
                h_join = " ".join(_norm(c) for c in rows[0])
                if "categoria" in h_join and ("nome" in h_join or "produto" in h_join) and ("preco" in h_join or "valor" in h_join):
                    csv_out = io.StringIO()
                    w = csv.writer(csv_out)
                    w.writerows(rows)
                    return parse_csv_to_data(csv_out.getvalue(), current_data)

    # Caso 2: Planilha Operacional / Ficha Técnica Arena Juvenal (múltiplas abas)
    # --------------------------------------------------------------------------
    # A) ABA: Porcoes (Suporta o novo padrão Ficha Técnica igual Lanches com TOTAL:
    #    e também a tabela antiga caso exista)
    # --------------------------------------------------------------------------
    if "Porcoes" in tabs:
        rows = fetch_tab_rows(sheet_id, "Porcoes")
        if len(rows) > 1:
            sections_touched.add("Porções")
            porcoes_aliases = [
                ("aipim_400g", "aipim_400g"),
                ("anel_de_cebola_400g", "anel_de_cebola_400g"),
                ("batata_frita_500g", "batata_frita_500g"),
                ("batata_frita_1kg", "batata_frita_1kg"),
                ("alcatra_pequena_500gr", "alcatra_pequena"),
                ("alcatra_c_fritas_pequena", "alcatra_pequena"),
                ("alcatra_grande_1kg", "alcatra_grande"),
                ("alcatra_c_fritas_grande", "alcatra_grande"),
                ("frango_a_passarinho_500g", "frango_a_passarinho_500g"),
                ("frango_a_passarinho_1kg", "frango_a_passarinho_1kg"),
                ("calabresa_acebolada_400g", "calabresa_acebolada_400g"),
                ("mista_de_frango", "mista_de_frango"),
                ("mista_de_alcatra", "mista_de_alcatra"),
                ("mista_da_casa_carne", "mista_de_alcatra"),
                ("nuggets_500gr", "nuggets_500gr"),
                ("nuggets_500g", "nuggets_500gr"),
                ("tilapia_500g", "tilapia_500g"),
                ("isca_de_tilapia_500g", "tilapia_500g"),
                ("tilapia_1kg", "tilapia_1kg"),
                ("isca_de_tilapia_1kg", "tilapia_1kg"),
            ]

            has_total_rows = any(
                any(str(cell).strip().upper().startswith("TOTAL:") for cell in r[:3])
                for r in rows[1:] if r
            )

            if has_total_rows:
                has_num_col = "cardapio" in _norm(rows[0][0]) or "num" in _norm(rows[0][0]) or _norm(rows[0][0]) == "n"
                idx_item = 1 if has_num_col else 0
                idx_price = 7 if has_num_col else 6
                current_porcao = ""
                for r in rows[1:]:
                    if not r:
                        continue
                    c_item = r[idx_item].strip() if len(r) > idx_item else ""
                    c_price = r[idx_price].strip() if len(r) > idx_price else ""
                    if c_item and not c_item.upper().startswith("TOTAL:"):
                        current_porcao = c_item
                    elif c_item.upper().startswith("TOTAL:"):
                        p_title = current_porcao or c_item.split(":", 1)[-1].strip()
                        if c_price:
                            checked_count += 1
                            before_len = len(updated.get("porcoes", []))
                            status, msg = _match_and_upsert(
                                updated["porcoes"], p_title, c_price, "", porcoes_aliases, price_only_desc=True
                            )
                            if status == "added" and not add_new_items:
                                updated["porcoes"] = updated["porcoes"][:before_len]
                            elif status == "updated":
                                updated_count += 1
                                changes.append(f"[Porções] {msg}")
                            elif status == "added":
                                added_count += 1
                                changes.append(f"[Porções] {msg}")
                        current_porcao = ""
            else:
                for r in rows[1:]:
                    if not r or len(r) < 9:
                        continue
                    item_name = r[0].strip()
                    comp = r[1].strip() if len(r) > 1 else ""
                    if not item_name or "media geral" in _norm(item_name) or "consolidado" in _norm(item_name):
                        continue
                    p_atual = r[8].strip() if len(r) > 8 else ""
                    p_sug = r[9].strip() if len(r) > 9 else ""
                    chosen_price = p_sug if (price_mode == "sugerido" and p_sug) else (p_atual or p_sug)
                    if not chosen_price:
                        continue
                    checked_count += 1
                    before_len = len(updated.get("porcoes", []))
                    status, msg = _match_and_upsert(
                        updated["porcoes"], item_name, chosen_price, comp, porcoes_aliases, price_only_desc=False
                    )
                    if status == "added" and not add_new_items:
                        updated["porcoes"] = updated["porcoes"][:before_len]
                    elif status == "updated":
                        updated_count += 1
                        changes.append(f"[Porções] {msg}")
                    elif status == "added":
                        added_count += 1
                        changes.append(f"[Porções] {msg}")

    # --------------------------------------------------------------------------
    # B) ABA: Lanches (Fichas técnicas com linhas TOTAL: DOG ... e TOTAL: X DOG ...)
    # Suporta tanto com a coluna A = "Nº Cardápio" (10 colunas) quanto sem ela (9 colunas)
    # --------------------------------------------------------------------------
    if "Lanches" in tabs:
        rows = fetch_tab_rows(sheet_id, "Lanches")
        if len(rows) > 1:
            sections_touched.add("Dog Salsicha")
            sections_touched.add("X Dog Hambúrguer")
            has_num_col = "cardapio" in _norm(rows[0][0]) or "num" in _norm(rows[0][0]) or _norm(rows[0][0]) == "n"
            idx_item = 1 if has_num_col else 0
            idx_ing = 2 if has_num_col else 1
            idx_price = 7 if has_num_col else 6

            dog_aliases = [
                ("dog_duplo", "dog_duplo"),
                ("dog_frango_c_calabresa", "dog_frango_c_calabresa"),
                ("dog_frango_c_bacon", "dog_frango_c_bacon"),
                ("dog_calabresa_c_bacon", "dog_calabresa_c_bacon"),
                ("dog_frango", "dog_frango"),
                ("dog_bacon", "dog_bacon"),
                ("dog_calabresa", "dog_calabresa"),
                ("dog_completao", "dog_completao"),
                ("dog_alcatra_acebolado", "dog_alcatra_acebolado"),
            ]
            lanches_aliases = [
                ("x_dog_burguer", "x_dog_burguer"),
                ("x_burger_tradicional", "x_dog_burguer"),
                ("x_burger", "x_dog_burguer"),
                ("x_dog_salada", "x_dog_salada"),
                ("x_salada", "x_dog_salada"),
                ("x_dog_frango_c_calabresa", "x_dog_frango_c_calabresa"),
                ("x_dog_frango_c_bacon", "x_dog_frango_c_bacon"),
                ("x_dog_bacon_c_calabresa", "x_dog_bacon_c_calabresa"),
                ("x_dog_alcatra_acebolado", "x_dog_alcatra_acebolado"),
                ("x_dog_bacon", "x_dog_bacon"),
                ("x_bacon", "x_dog_bacon"),
                ("x_dog_egg", "x_dog_egg"),
                ("x_egg", "x_dog_egg"),
                ("x_dog_tudo", "x_dog_tudo"),
                ("x_tudo_juvenal", "x_dog_tudo"),
                ("x_tudo", "x_dog_tudo"),
                ("x_dog_frango", "x_dog_frango"),
                ("x_frango", "x_dog_frango"),
                ("x_dog_calabresa", "x_dog_calabresa"),
                ("x_calabresa_acebolada", "x_dog_calabresa"),
                ("x_calabresa", "x_dog_calabresa"),
            ]
            current_lanche = ""
            current_ings = []
            for r in rows[1:]:
                if not r:
                    continue
                c_item = r[idx_item].strip() if len(r) > idx_item else ""
                c_ing = r[idx_ing].strip() if len(r) > idx_ing else ""
                c_price = r[idx_price].strip() if len(r) > idx_price else ""

                if c_item and not c_item.upper().startswith("TOTAL:"):
                    current_lanche = c_item
                    current_ings = []
                    lbl = _clean_ingredient_label(c_ing)
                    if lbl:
                        current_ings.append(lbl)
                elif not c_item and c_ing:
                    lbl = _clean_ingredient_label(c_ing)
                    if lbl and lbl not in current_ings:
                        current_ings.append(lbl)
                elif c_item.upper().startswith("TOTAL:"):
                    lanche_title = current_lanche or c_item.split(":", 1)[-1].strip()
                    desc_str = ", ".join(current_ings)
                    if c_price:
                        checked_count += 1
                        norm_title = _norm(lanche_title)
                        if norm_title.startswith("dog_") and not norm_title.startswith("x_dog"):
                            target_sec = "dog_salsicha"
                            target_aliases = dog_aliases
                            sec_tag = "Dog Salsicha"
                        else:
                            target_sec = "xdog_hamburguer"
                            target_aliases = lanches_aliases
                            sec_tag = "X Dog Hambúrguer"

                        before_len = len(updated.get(target_sec, []))
                        status, msg = _match_and_upsert(
                            updated[target_sec], lanche_title, c_price, desc_str, target_aliases, price_only_desc=True
                        )
                        if status == "added" and not add_new_items:
                            updated[target_sec] = updated[target_sec][:before_len]
                        elif status == "updated":
                            updated_count += 1
                            changes.append(f"[{sec_tag}] {msg}")
                        elif status == "added":
                            added_count += 1
                            changes.append(f"[{sec_tag}] {msg}")
                    current_lanche = ""
                    current_ings = []

    # --------------------------------------------------------------------------
    # C) ABA: Simulador_Marmitas_P_M_G (e Ficha_Tecnica_Marmitas) -> Almoço
    # Suporta tanto com a coluna A = "Nº Cardápio" (10 colunas) quanto sem ela (9 colunas)
    # --------------------------------------------------------------------------
    almoco_aliases = [
        ("buffet_livre", "buffet_livre"),
        ("prato_feito", "prato_feito"),
        ("pf_tilapia", "prato_feito"),
        ("marmita_p", "marmita_p"),
        ("p", "marmita_p"),
        ("marmita_m", "marmita_m"),
        ("m_corporativa", "marmita_m"),
        ("marmita_g", "marmita_g"),
        ("g", "marmita_g"),
    ]
    if "Simulador_Marmitas_P_M_G" in tabs:
        rows = fetch_tab_rows(sheet_id, "Simulador_Marmitas_P_M_G")
        if len(rows) > 1:
            sections_touched.add("Almoço")
            has_num_col = "cardapio" in _norm(rows[0][0]) or "num" in _norm(rows[0][0]) or _norm(rows[0][0]) == "n"
            idx_title = 1 if has_num_col else 0
            idx_price = 9 if has_num_col else 8
            for r in rows[1:]:
                if not r or len(r) <= idx_price:
                    continue
                item_title = r[idx_title].strip()
                price_cell = r[idx_price].strip()
                if not item_title or not price_cell:
                    continue
                nt = _norm(item_title)
                if nt == "p":
                    item_title = "Marmita P"
                elif nt in ("m", "m_corporativa"):
                    item_title = "Marmita M"
                elif nt == "g":
                    item_title = "Marmita G"
                checked_count += 1
                before_len = len(updated.get("almoco", []))
                status, msg = _match_and_upsert(
                    updated["almoco"], item_title, price_cell, "", almoco_aliases, price_only_desc=True
                )
                if status == "added" and not add_new_items:
                    updated["almoco"] = updated["almoco"][:before_len]
                elif status == "updated":
                    updated_count += 1
                    changes.append(f"[Almoço] {msg}")
                elif status == "added":
                    added_count += 1
                    changes.append(f"[Almoço] {msg}")
    elif "Ficha_Tecnica_Marmitas" in tabs:
        rows = fetch_tab_rows(sheet_id, "Ficha_Tecnica_Marmitas")
        if len(rows) > 1:
            sections_touched.add("Almoço")
            for r in rows[1:]:
                if not r or len(r) < 7:
                    continue
                c0 = r[0].strip()
                c6 = r[6].strip()
                if c0.upper().startswith("TOTAL:") and c6:
                    raw_title = c0.split(":", 1)[-1].strip()
                    if "alerta de sangria" in raw_title.lower():
                        continue
                    clean_marmita = re.sub(r"\([^)]*\)", "", raw_title).strip().title()
                    checked_count += 1
                    before_len = len(updated.get("almoco", []))
                    status, msg = _match_and_upsert(
                        updated["almoco"], clean_marmita, c6, "", almoco_aliases, price_only_desc=True
                    )
                    if status == "added" and not add_new_items:
                        updated["almoco"] = updated["almoco"][:before_len]
                    elif status == "updated":
                        updated_count += 1
                        changes.append(f"[Almoço] {msg}")
                    elif status == "added":
                        added_count += 1
                        changes.append(f"[Almoço] {msg}")

    # --------------------------------------------------------------------------
    # D) ABA: Bebidas (Sucos Naturais #44-#47, Cervejas/Drinks #48-#66 e Bebidas Sem Álcool #67-#91)
    # Suporta tanto com a coluna A = "Nº Cardápio" (9 colunas) quanto sem ela (8 colunas)
    # --------------------------------------------------------------------------
    if "Bebidas" in tabs:
        rows = fetch_tab_rows(sheet_id, "Bebidas")
        if len(rows) > 1:
            sections_touched.add("Sucos Naturais")
            sections_touched.add("Cervejas & Drinks")
            sections_touched.add("Bebidas Sem Álcool")
            has_num_col = "cardapio" in _norm(rows[0][0]) or "num" in _norm(rows[0][0]) or _norm(rows[0][0]) == "n"
            idx_name = 1 if has_num_col else 0
            idx_price = 5 if has_num_col else 4

            sucos_aliases = [
                ("suco_copo_400ml_c_agua", "suco_copo_400ml_c_agua"),
                ("suco_copo_400ml_c_leite", "suco_copo_400ml_c_leite"),
                ("suco_jarra_2l_c_agua", "suco_jarra_2l_c_agua"),
                ("suco_jarra_2l_c_leite", "suco_jarra_2l_c_leite"),
            ]
            sem_alcool_aliases = [
                ("coca_cola_lata", "coca_cola_lata"),
                ("coca_cola_zero_lata", "coca_cola_zero_lata"),
                ("coca_cola_pet_2l", "coca_cola_2l"),
                ("coca_cola_2l", "coca_cola_2l"),
                ("coca_cola_zero_2l", "coca_cola_zero_2l"),
                ("coca_cola_pet_600ml", "coca_cola_600ml"),
                ("coca_cola_600ml", "coca_cola_600ml"),
                ("coca_cola_zero_600ml", "coca_cola_zero_600ml"),
                ("coca_cola_pet_200ml", "coca_cola_200ml"),
                ("agua_sem_gas_500ml", "agua_sem_gas_500ml"),
                ("agua_com_gas_500ml", "agua_com_gas_500ml"),
                ("agua_mineral", "agua_com_gas_500ml"),
                ("agua_tonica_350ml", "agua_tonica_350ml"),
            ]
            alcool_aliases = [
                ("heineken_long_neck_zero", "heineken_long_neck_zero"),
                ("baldinho_6_heineken_long_neck", "baldinho_6_heineken_long_neck"),
                ("baldinho_6_budweiser_long_neck", "baldinho_6_budweiser_long_neck"),
                ("baldinho_6_latas_brahma", "baldinho_6_latas_brahma"),
                ("baldinho_6_latas_skol", "baldinho_6_latas_skol"),
                ("baldinho_6_latas_amstel", "baldinho_6_latas_amstel"),
                ("baldinho_6_latas_original", "baldinho_6_latas_original"),
                ("heineken_long_neck", "cerveja_heineken_long_neck"),
                ("heineken_600ml", "cerveja_heineken_600ml"),
                ("original_600ml", "cerveja_original_600ml"),
                ("brahma_chopp_600ml", "cerveja_brahma_600ml"),
            ]
            for r in rows[1:]:
                if not r or len(r) <= idx_price:
                    continue
                b_name = r[idx_name].strip()
                b_price = r[idx_price].strip()
                if not b_name or not b_price:
                    continue
                nb = _norm(b_name)
                checked_count += 1

                if nb.startswith("suco_"):
                    before_len = len(updated.get("sucos", []))
                    status, msg = _match_and_upsert(
                        updated["sucos"], b_name, b_price, "", sucos_aliases, price_only_desc=True
                    )
                    if status == "added" and not add_new_items:
                        updated["sucos"] = updated["sucos"][:before_len]
                    elif status == "updated":
                        updated_count += 1
                        changes.append(f"[Sucos] {msg}")
                    elif status == "added":
                        added_count += 1
                        changes.append(f"[Sucos] {msg}")
                    continue

                is_alcohol = any(k in nb for k in ["heineken", "original", "brahma", "skol", "amstel", "budweiser", "whisky", "jack", "white_horse", "vodka", "smirnoff", "chopp", "caipirinha", "cerveja", "dose", "baldinho", "ice"])
                if is_alcohol:
                    if "dose_" in nb:
                        before_len = len(updated.get("cervejas_drinks", []))
                        status, msg = _match_and_upsert(
                            updated["cervejas_drinks"], b_name, b_price, "", [("__no_alias__", "__no_alias__")], price_only_desc=True
                        )
                    else:
                        before_len = len(updated.get("cervejas_drinks", []))
                        status, msg = _match_and_upsert(
                            updated["cervejas_drinks"], b_name, b_price, "", alcool_aliases, price_only_desc=True
                        )
                    if status == "added" and not add_new_items:
                        updated["cervejas_drinks"] = updated["cervejas_drinks"][:before_len]
                    elif status == "updated":
                        updated_count += 1
                        changes.append(f"[Cervejas & Drinks] {msg}")
                    elif status == "added":
                        added_count += 1
                        changes.append(f"[Cervejas & Drinks] {msg}")
                else:
                    before_len = len(updated.get("bebidas_sem_alcool", []))
                    status, msg = _match_and_upsert(
                        updated["bebidas_sem_alcool"], b_name, b_price, "", sem_alcool_aliases, price_only_desc=True
                    )
                    if status == "added" and not add_new_items:
                        updated["bebidas_sem_alcool"] = updated["bebidas_sem_alcool"][:before_len]
                    elif status == "updated":
                        updated_count += 1
                        changes.append(f"[Bebidas] {msg}")
                    elif status == "added":
                        added_count += 1
                        changes.append(f"[Bebidas] {msg}")

    # --------------------------------------------------------------------------
    # E) ABA: Crepes (Crepes Suíços #35 a #43 no mesmo padrão de Ficha Técnica)
    # --------------------------------------------------------------------------
    for crepes_tab in ("Crepes", "Crepe", "Crepes_Suicos"):
        if crepes_tab in tabs:
            rows = fetch_tab_rows(sheet_id, crepes_tab)
            if len(rows) > 1:
                sections_touched.add("Crepe Suíço")
                has_num_col = "cardapio" in _norm(rows[0][0]) or "num" in _norm(rows[0][0]) or _norm(rows[0][0]) == "n"
                idx_item = 1 if has_num_col else 0
                idx_price = 7 if has_num_col else 6
                crepes_aliases = [
                    ("crepe_frango_c_catupiry", "crepe_frango_c_catupiry"),
                    ("crepe_queijo", "crepe_queijo"),
                    ("crepe_presunto_e_queijo", "crepe_presunto_e_queijo"),
                    ("crepe_pizza", "crepe_pizza"),
                    ("crepe_charge", "crepe_charge"),
                    ("crepe_chocolate_preto", "crepe_chocolate_preto"),
                    ("crepe_chocolate_branco", "crepe_chocolate_branco"),
                    ("crepe_dois_amores", "crepe_dois_amores"),
                    ("crepe_prestigio", "crepe_prestigio"),
                ]
                current_crepe = ""
                for r in rows[1:]:
                    if not r:
                        continue
                    c_item = r[idx_item].strip() if len(r) > idx_item else ""
                    c_price = r[idx_price].strip() if len(r) > idx_price else ""
                    if c_item and not c_item.upper().startswith("TOTAL:"):
                        current_crepe = c_item
                    elif c_item.upper().startswith("TOTAL:"):
                        c_title = current_crepe or c_item.split(":", 1)[-1].strip()
                        if c_price:
                            checked_count += 1
                            before_len = len(updated.get("crepes", []))
                            status, msg = _match_and_upsert(
                                updated["crepes"], c_title, c_price, "", crepes_aliases, price_only_desc=True
                            )
                            if status == "added" and not add_new_items:
                                updated["crepes"] = updated["crepes"][:before_len]
                            elif status == "updated":
                                updated_count += 1
                                changes.append(f"[Crepes] {msg}")
                            elif status == "added":
                                added_count += 1
                                changes.append(f"[Crepes] {msg}")
                        current_crepe = ""
            break

    resequence_numbered(updated)

    stats = {
        "total_rows_imported": checked_count,
        "updated_count": updated_count,
        "added_count": added_count,
        "tabs_detected": tabs,
        "sections_updated": sorted(list(sections_touched)),
        "changes": changes if changes else ["Todos os itens sincronizados já estavam com os preços iguais aos da planilha."],
    }
    return updated, stats


if __name__ == "__main__":
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            d = json.load(f)
        path = save_local_csv(d)
        print(f"Planilha local gerada com sucesso em: {path}")
