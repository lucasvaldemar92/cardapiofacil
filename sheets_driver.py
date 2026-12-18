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
    "combos",
    "dog_salsicha",
    "xdog_hamburguer",
    "crepes",
    "sucos",
    "cervejas_drinks",
    "bebidas_sem_alcool",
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
        "combos": [],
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
        if sec not in touched_sections or len(items) == 0:
            continue
        if sec == "polpas":
            existing_polpas = list(updated.get("polpas") or [])
            seen_polpas = {_norm(p) for p in existing_polpas}
            for p in items:
                if _norm(p) not in seen_polpas:
                    existing_polpas.append(p)
                    seen_polpas.add(_norm(p))
            updated["polpas"] = existing_polpas
            continue

        existing_list = updated.get(sec) or []
        if not existing_list:
            updated[sec] = items
            continue

        # Preserva a ordem e todas as edições (nome, descrição, grupo) dos itens já existentes,
        # atualizando apenas o preço e acrescentando itens novos ao final.
        matched_csv_indices: set[int] = set()
        merged_list: list[dict] = []
        for ex in existing_list:
            ex_copy = json.loads(json.dumps(ex))
            n_ex = _norm(ex_copy.get("name", ""))
            for csv_idx, c_item in enumerate(items):
                if csv_idx in matched_csv_indices:
                    continue
                if _norm(c_item.get("name", "")) == n_ex:
                    matched_csv_indices.add(csv_idx)
                    if c_item.get("price"):
                        ex_copy["price"] = c_item["price"]
                    break
            merged_list.append(ex_copy)

        for csv_idx, c_item in enumerate(items):
            if csv_idx not in matched_csv_indices:
                merged_list.append(c_item)
        updated[sec] = merged_list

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
    if s.startswith("↳"):
        return ""
    low = _norm(s)
    if any(k in low for k in ["papel_acoplado", "saco_kraft", "rateio", "embalagem", "sacola", "pote_plastico", "soma_direta"]):
        return ""
    if "pao" in low:
        return "Pão"
    if "hamburguer" in low:
        return "hambúrguer artesanal 160gr" if "160" in low else "hambúrguer artesanal"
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


def _format_porcao_mista_desc(item_name: str, raw_entries: list[tuple[str, str, str]]) -> str:
    """
    Gera automaticamente a descrição padrão para porções mistas a partir da ficha técnica
    (ex: '500g tilápia + 500g calabresa acebolada + 500g batata').
    """
    if "mista" not in _norm(item_name):
        return ""

    ignore_keys = (
        "oleo",
        "gas",
        "energia",
        "coccao",
        "condimento",
        "molho",
        "embalagem",
        "descartav",
        "farinha",
        "travessa",
        "rateio",
        "soma_direta",
        "papel_acoplado",
        "saco_kraft",
        "sacola",
        "pote_plastico",
        "manteiga_de_chapa",
        "limao",
    )

    def _short_food_name(raw_ing: str) -> str:
        low = _norm(raw_ing)
        if any(k in low for k in ignore_keys):
            return ""
        if "tilapia" in low:
            return "tilápia"
        if "alcatra" in low:
            return "alcatra"
        if "frango" in low or "sassami" in low:
            return "frango"
        if "calabresa" in low:
            return "calabresa"
        if "batata" in low:
            return "batata"
        if "aipim" in low:
            return "aipim"
        if "anel" in low and "cebola" in low:
            return "anel de cebola"
        if "cebola" in low:
            return "cebola"
        if "nuggets" in low:
            return "nuggets"
        if "polenta" in low:
            return "polenta"
        if "bacon" in low:
            return "bacon"
        cleaned = _clean_ingredient_label(raw_ing)
        return cleaned.lower() if cleaned else ""

    def _fmt_qty_unit(raw_qty: str, raw_unit: str) -> str:
        q = str(raw_qty or "").strip().replace(".", "").replace(",", ".")
        u = str(raw_unit or "").strip().lower()
        if not q or u in ("", "-"):
            return ""
        try:
            val = float(q)
        except ValueError:
            return f"{raw_qty.strip()}{u}"
        if u in ("g", "gr") and val >= 1000 and val % 1000 == 0:
            return f"{int(val // 1000)}kg"
        if val.is_integer():
            q_str = str(int(val))
        else:
            q_str = str(val).replace(".", ",")
        if u == "gr":
            u = "g"
        return f"{q_str}{u}"

    items: list[tuple[str, str]] = []
    has_cebola_only = False
    for raw_ing, raw_qty, raw_unit in raw_entries:
        if not raw_ing or raw_ing.strip().startswith("↳"):
            continue
        food = _short_food_name(raw_ing)
        if not food:
            continue
        if food == "cebola":
            has_cebola_only = True
            continue
        qu = _fmt_qty_unit(raw_qty, raw_unit)
        items.append((food, qu))

    if not items:
        return ""

    # Se houver cebola + calabresa, padroniza como "calabresa acebolada"
    if has_cebola_only:
        updated_items = []
        merged = False
        for food, qu in items:
            if food == "calabresa" and not merged:
                updated_items.append(("calabresa acebolada", qu))
                merged = True
            else:
                updated_items.append((food, qu))
        items = updated_items

    # Coloca a proteína/item principal citado no título primeiro (ex: tilápia, frango, alcatra)
    norm_title = _norm(item_name)
    items.sort(key=lambda pair: (0 if _norm(pair[0].split()[0]) in norm_title else 1))

    parts = [f"{qu} {food}".strip() if qu else food for food, qu in items]
    return " + ".join(parts)


# ==============================================================================
# FILTRO DE PUBLICAÇÃO VIA COLUNA "Cardápio" (ESPECIFICAÇÃO OFICIAL)
# ==============================================================================
def normalize_cardapio_flag(val) -> str:
    """Normaliza o valor da célula da coluna Cardápio."""
    return str(val or "").strip().lower()


def is_item_ativo_no_cardapio(val) -> bool:
    """Retorna True SOMENTE SE a coluna Cardápio estiver marcada como 'Sim'."""
    return normalize_cardapio_flag(val) == "sim"


def find_cardapio_header(rows: list[list[str]]) -> tuple[int, int]:
    """
    Localiza dinamicamente a linha de cabeçalho procurando pela célula com texto
    exato 'Cardápio' (case-insensitive, com .strip(), aceitando também sem acento).
    Retorna (header_row_index, col_cardapio_index).
    """
    for r_idx, row in enumerate(rows[:15]):
        for c_idx, cell in enumerate(row):
            txt = str(cell or "").strip().lower()
            if txt in ("cardápio", "cardapio"):
                return r_idx, c_idx
    raise ValueError('Coluna "Cardápio" não encontrada na aba.')


def _find_header_col(headers: list[str], candidates: list[str], exclude: list[str] | None = None, fallback: int = -1) -> int:
    """Encontra o índice da primeira coluna de cabeçalho que casa com algum candidato, excluindo termos indesejados."""
    exclude = exclude or []
    norm_headers = [_norm(h) for h in headers]
    for cand in candidates:
        nc = _norm(cand)
        for idx, nh in enumerate(norm_headers):
            if not nh:
                continue
            if any(_norm(ex) in nh for ex in exclude):
                continue
            if nc == nh or nc in nh:
                return idx
    return fallback


def _extract_sort_key(num_str: str, original_idx: int) -> tuple[int, int, int]:
    """Chave de ordenação crescente por Nº Cardápio numérico (preservando ordem para não numéricos)."""
    s = str(num_str or "").strip()
    if s.isdigit():
        return (0, int(s), original_idx)
    m = re.search(r"(\d+)", s)
    if m:
        return (1, int(m.group(1)), original_idx)
    return (2, 0, original_idx)


def _split_combo_name_and_desc(raw_name: str, split_plus_when_long: bool = True) -> tuple[str, str]:
    """
    Separa título e composição/descrição de itens com parênteses ou combos longos:
    - 'COMBO X-BURGUER (X-Burguer + Batata 150g + Refri Lata)' -> ('COMBO X-BURGUER', 'X-Burguer + Batata 150g + Refri Lata')
    - 'COMBO 4 X-DOG (B0 Burguer ou B1 Salada à Escolha) + Guaraná 2L' -> ('COMBO 4 X-DOG', 'B0 Burguer ou B1 Salada à Escolha + Guaraná 2L')
    - 'COMBO GALERA PÓS-JOGO (Batata 500g + Calabresa 500g + Tilápia 500g)' -> ('COMBO GALERA PÓS-JOGO', 'Batata 500g + Calabresa 500g + Tilápia 500g')
    - 'COMBO 4 DOGS PRENSADOS CONTÊINER + GUARANÁ 2L' -> ('COMBO 4 DOGS PRENSADOS CONTÊINER', '+ GUARANÁ 2L')
    """
    s = raw_name.strip()
    m_mid = re.match(r"^([^(]+?)\s*\(([^)]+)\)\s*(.*)$", s)
    if m_mid:
        title = m_mid.group(1).strip()
        inside = m_mid.group(2).strip()
        trailing = m_mid.group(3).strip()
        desc = f"{inside} {trailing}".strip() if trailing else inside
        return title, desc
    if split_plus_when_long and len(s) > 34 and " + " in s:
        head, tail = s.rsplit(" + ", 1)
        if head.strip() and tail.strip():
            return head.strip(), f"+ {tail.strip()}"
    return s, ""


def _is_ficha_mae_or_footer_row(row: list[str]) -> bool:
    """Detecta início do bloco inferior 'FICHA TÉCNICA MÃE' ou rodapés consolidados."""
    joined = " ".join(_norm(c) for c in row[:4] if str(c or "").strip())
    if not joined:
        return False
    return any(
        marker in joined
        for marker in (
            "ficha_tecnica_mae",
            "ingrediente_insumo_homologado",
            "total_consolidado_da_batelada",
            "diretrizes_tecnicas",
        )
    )


def parse_filtered_tab_rows(
    rows: list[list[str]],
    *,
    include_ingredients: bool = False,
    stop_on_ficha_mae: bool = False,
    split_combo_desc: bool = False,
    include_mista_composition: bool = False,
) -> list[dict]:
    """
    Filtra e extrai os itens publicados no cardápio de uma aba usando a coluna 'Cardápio'.

    Regras aplicadas:
    - Detecta dinamicamente o cabeçalho 'Cardápio' (levanta ValueError se ausente).
    - Inclui SOMENTE itens principais com Cardápio === 'sim'.
    - Descarta itens com 'não'/'nao' e todas as suas sublinhas subsequentes.
    - Ignora linhas com Cardápio vazio que não pertencem a um item principal ativo
      (ex: médias, totais gerais, KPIs, Ficha Técnica Mãe, sublinhas ↳).
    - Usa exclusivamente a coluna de Preço Venda Balcão (nunca Preço Sugerido iFood).
    - Ordena os itens aprovados pelo Nº Cardápio em ordem crescente (quando numérico).
    """
    header_row_idx, col_cardapio = find_cardapio_header(rows)
    headers = [str(h or "").strip() for h in rows[header_row_idx]]

    col_num = _find_header_col(
        headers,
        ["nº cardápio", "n cardapio", "numero", "código", "cod"],
        exclude=["ifood"],
        fallback=-1,
    )
    # Evita confundir a própria coluna "Cardápio" com "Nº Cardápio"
    if col_num == col_cardapio:
        col_num = -1

    col_name = _find_header_col(
        headers,
        [
            "item / prato",
            "item / produto",
            "produto / bebida",
            "nome do combo",
            "adicional / insumo",
            "adicional",
            "item",
            "produto",
        ],
        exclude=["ingrediente", "insumo operacional", "ifood"],
        fallback=1 if col_num == 0 else 0,
    )
    col_ing = _find_header_col(
        headers,
        ["ingrediente / insumo operacional", "ingrediente", "insumo operacional"],
        exclude=["adicional"],
        fallback=-1,
    )
    col_unit = _find_header_col(
        headers,
        ["unidade", "unid"],
        exclude=["custo"],
        fallback=-1,
    )
    col_qty = _find_header_col(
        headers,
        ["qtd aferida", "qtd", "quantidade"],
        exclude=["custo"],
        fallback=-1,
    )
    col_price = _find_header_col(
        headers,
        [
            "preço venda combo balcão",
            "preço venda balcão",
            "preço balcão",
            "preço venda",
        ],
        exclude=["ifood", "sugerido", "custo"],
        fallback=-1,
    )

    if col_price == -1:
        raise ValueError("Coluna de Preço Venda Balcão não encontrada na aba.")

    itens_aprovados: list[dict] = []
    item_atual_ativo: dict | None = None

    def get_cell(row: list[str], idx: int) -> str:
        if idx < 0 or idx >= len(row):
            return ""
        return str(row[idx] or "").strip()

    for idx_offset, row in enumerate(rows[header_row_idx + 1 :]):
        if not row or all(not str(c or "").strip() for c in row):
            continue

        if stop_on_ficha_mae and _is_ficha_mae_or_footer_row(row):
            item_atual_ativo = None
            break

        flag = normalize_cardapio_flag(get_cell(row, col_cardapio))
        c_num = get_cell(row, col_num)
        c_name = get_cell(row, col_name)
        c_price = get_cell(row, col_price)
        c_ing = get_cell(row, col_ing)
        c_unit = get_cell(row, col_unit)
        c_qty = get_cell(row, col_qty)

        # Nunca renderiza sublinhas marcadas com ↳ como item principal
        is_arrow_subrow = c_name.startswith("↳") or c_ing.startswith("↳")

        if flag == "sim":
            if not c_name or is_arrow_subrow:
                item_atual_ativo = None
                continue

            item_name = c_name
            item_desc = ""
            if split_combo_desc:
                item_name, item_desc = _split_combo_name_and_desc(c_name)

            new_item = {
                "num": c_num,
                "name": item_name,
                "price": format_price(c_price) if c_price else "",
                "desc": item_desc,
                "ingredients": [],
                "_mista_raw": [],
                "_order": idx_offset,
            }

            if include_ingredients and c_ing and not c_ing.startswith("↳"):
                lbl = _clean_ingredient_label(c_ing)
                if lbl:
                    new_item["ingredients"].append(lbl)
            if include_mista_composition and c_ing and not c_ing.startswith("↳"):
                new_item["_mista_raw"].append((c_ing, c_qty, c_unit))

            if new_item["price"]:
                # Formato linha única (Bebidas, Adicionais, ou Combos em linha única)
                if include_ingredients and new_item["ingredients"] and not new_item["desc"]:
                    new_item["desc"] = ", ".join(new_item["ingredients"])
                itens_aprovados.append(new_item)
                # Não coleta sublinhas ↳ para itens que já têm preço na linha principal
                item_atual_ativo = None
            else:
                # Formato Ficha Técnica: aguarda sublinhas e linha TOTAL: com o preço balcão
                item_atual_ativo = new_item

        elif flag in ("não", "nao"):
            # Item principal bloqueado (ex: exclusivo iFood) -> descarta item e suas sublinhas
            item_atual_ativo = None

        elif flag == "" and item_atual_ativo is not None:
            # Fechamento da ficha técnica do item ativo (linha TOTAL: ...)
            if c_name.upper().startswith("TOTAL:"):
                if c_price:
                    item_atual_ativo["price"] = format_price(c_price)
                    if include_mista_composition and not item_atual_ativo["desc"]:
                        mista_desc = _format_porcao_mista_desc(
                            item_atual_ativo["name"], item_atual_ativo.get("_mista_raw", [])
                        )
                        if mista_desc:
                            item_atual_ativo["desc"] = mista_desc
                    if include_ingredients and item_atual_ativo["ingredients"] and not item_atual_ativo["desc"]:
                        item_atual_ativo["desc"] = ", ".join(item_atual_ativo["ingredients"])
                    itens_aprovados.append(item_atual_ativo)
                item_atual_ativo = None
            elif not is_arrow_subrow and c_ing:
                if include_mista_composition:
                    item_atual_ativo["_mista_raw"].append((c_ing, c_qty, c_unit))
                if include_ingredients:
                    lbl = _clean_ingredient_label(c_ing)
                    if lbl and lbl not in item_atual_ativo["ingredients"]:
                        item_atual_ativo["ingredients"].append(lbl)

    # Ordena pelo Nº Cardápio em ordem crescente (quando numérico)
    itens_aprovados.sort(key=lambda it: _extract_sort_key(it.get("num", ""), it.get("_order", 0)))
    for it in itens_aprovados:
        it.pop("_order", None)
        it.pop("ingredients", None)
        it.pop("_mista_raw", None)

    return itens_aprovados


def _rebuild_filtered_section(
    existing_items: list[dict],
    parsed_items: list[dict],
    aliases: list[tuple[str, str]],
    *,
    price_only_desc: bool = True,
    add_new_items: bool = True,
    has_num: bool = True,
    sec_tag: str = "",
) -> tuple[list[dict], int, int, int, list[str]]:
    """
    Atualiza uma seção contendo SOMENTE os itens aprovados pelo filtro Cardápio='Sim',
    preservando rigorosamente a ordem atual dos produtos e todas as edições manuais
    (nome, descrição/ingredientes, grupo, etc.), atualizando apenas os preços e
    adicionando itens genuinamente novos ao final da lista.
    """
    matched_by_existing_idx: dict[int, dict] = {}
    unmatched_parsed: list[dict] = []
    updated_count = 0
    added_count = 0
    changes: list[str] = []

    for p_item in parsed_items:
        sheet_name = p_item.get("name", "").strip()
        formatted_price = format_price(p_item.get("price", ""))
        desc = p_item.get("desc", "").strip()
        num = str(p_item.get("num", "") or "").strip()

        if not sheet_name or not formatted_price:
            continue

        norm_sheet = _norm(sheet_name)
        target_norm = None
        for pat_sheet, pat_menu in aliases:
            if pat_sheet == norm_sheet or pat_sheet in norm_sheet:
                target_norm = pat_menu
                break

        matched_idx = None
        for idx, ex in enumerate(existing_items):
            if idx in matched_by_existing_idx:
                continue
            n_item = _norm(ex.get("name", ""))
            if n_item == norm_sheet or (target_norm and target_norm in n_item):
                matched_idx = idx
                break

        if matched_idx is not None:
            matched_by_existing_idx[matched_idx] = {
                "price": formatted_price,
            }
        else:
            unmatched_parsed.append({
                "sheet_name": sheet_name,
                "formatted_price": formatted_price,
                "desc": desc,
                "num": num,
            })

    # 1. Mantém os itens existentes aprovados exatamente na ordem em que já estavam no cardápio,
    #    sem alterar nome, descrição ou outros campos editados pelo usuário.
    new_list: list[dict] = []
    removed_count = 0
    for idx, ex in enumerate(existing_items):
        if idx in matched_by_existing_idx:
            cloned = json.loads(json.dumps(ex))
            old_price = cloned.get("price", "")
            old_name = cloned.get("name", "")
            formatted_price = matched_by_existing_idx[idx]["price"]
            cloned["price"] = formatted_price
            new_list.append(cloned)
            if old_price != formatted_price:
                updated_count += 1
                changes.append(f"[{sec_tag}] {old_name}: {old_price} → {formatted_price}")
        else:
            removed_count += 1
            changes.append(f"[{sec_tag}] - Oculto/removido (Cardápio≠Sim): {ex.get('name', '')}")

    # 2. Acrescenta apenas itens novos (que não existiam no cardápio) ao final da seção.
    if add_new_items:
        for np_item in unmatched_parsed:
            clean_title = np_item["sheet_name"]
            if clean_title.isupper() and sec_tag != "Combos da Arena":
                clean_title = clean_title.title().replace("X-", "X Dog ").replace("Pf ", "PF ")
            if has_num:
                new_entry = {
                    "num": np_item["num"] or "00",
                    "name": clean_title,
                    "price": np_item["formatted_price"],
                    "desc": "" if (price_only_desc and not np_item["desc"]) else np_item["desc"],
                }
            else:
                new_entry = {
                    "name": clean_title,
                    "price": np_item["formatted_price"],
                }
            new_list.append(new_entry)
            added_count += 1
            changes.append(f"[{sec_tag}] + Novo na planilha: {clean_title} ({np_item['formatted_price']})")

    return new_list, updated_count, added_count, removed_count, changes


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


def _has_cardapio_column(rows: list[list[str]]) -> bool:
    try:
        find_cardapio_header(rows)
        return True
    except ValueError:
        return False


def sync_from_tabs_dict(
    tabs_rows: dict[str, list[list[str]]],
    current_data: dict,
    price_mode: str = "atual",
    add_new_items: bool = True,
) -> tuple[dict, dict]:
    """
    Sincroniza o Cardápio a partir de um dicionário {nome_aba: rows}.
    Aplica obrigatoriamente o filtro da coluna 'Cardápio' === 'Sim' nas 6 abas
    de produtos comercializáveis (Porcoes, Lanches, Combos, Bebidas, Adicionais, Crepes).
    """
    tabs = list(tabs_rows.keys())
    updated = json.loads(json.dumps(current_data))
    changes: list[str] = []
    updated_count = 0
    added_count = 0
    removed_count = 0
    checked_count = 0
    sections_touched: set[str] = set()

    # Caso 1: Planilha direta no formato padrão (Categoria, Numero, Nome, Preco, Descricao)
    for candidate_tab in (["Cardapio", "Cardápio"] + tabs[:1]):
        if candidate_tab in tabs_rows:
            rows = tabs_rows[candidate_tab]
            if rows and len(rows[0]) >= 4:
                h_join = " ".join(_norm(c) for c in rows[0])
                if "categoria" in h_join and ("nome" in h_join or "produto" in h_join) and ("preco" in h_join or "valor" in h_join):
                    csv_out = io.StringIO()
                    w = csv.writer(csv_out)
                    w.writerows(rows)
                    return parse_csv_to_data(csv_out.getvalue(), current_data)

    # --------------------------------------------------------------------------
    # A) ABA: Porcoes
    # --------------------------------------------------------------------------
    if "Porcoes" in tabs_rows:
        rows = tabs_rows["Porcoes"]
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
                ("mista_de_tilapia", "mista_de_tilapia"),
                ("nuggets_500gr", "nuggets_500gr"),
                ("nuggets_500g", "nuggets_500gr"),
                ("tilapia_500g", "tilapia_500g"),
                ("isca_de_tilapia_500g", "tilapia_500g"),
                ("tilapia_1kg", "tilapia_1kg"),
                ("isca_de_tilapia_1kg", "tilapia_1kg"),
            ]
            if _has_cardapio_column(rows):
                parsed = parse_filtered_tab_rows(
                    rows,
                    include_ingredients=False,
                    split_combo_desc=True,
                    include_mista_composition=True,
                )
                checked_count += len(parsed)
                new_list, u_cnt, a_cnt, r_cnt, sec_changes = _rebuild_filtered_section(
                    updated.get("porcoes", []),
                    parsed,
                    porcoes_aliases,
                    price_only_desc=False,
                    add_new_items=add_new_items,
                    has_num=True,
                    sec_tag="Porções",
                )
                updated["porcoes"] = new_list
                updated_count += u_cnt
                added_count += a_cnt
                removed_count += r_cnt
                changes.extend(sec_changes)
            else:
                has_total_rows = any(
                    any(str(cell).strip().upper().startswith("TOTAL:") for cell in r[:3])
                    for r in rows[1:] if r
                )
                if has_total_rows:
                    has_num_col = "cardapio" in _norm(rows[0][0]) or "num" in _norm(rows[0][0]) or _norm(rows[0][0]) == "n"
                    idx_item = 1 if has_num_col else 0
                    idx_ing = 2 if has_num_col else 1
                    idx_unit = 3 if has_num_col else 2
                    idx_qty = 4 if has_num_col else 3
                    idx_price = 7 if has_num_col else 6
                    current_porcao = ""
                    current_raw_ings: list[tuple[str, str, str]] = []
                    for r in rows[1:]:
                        if not r:
                            continue
                        c_item = r[idx_item].strip() if len(r) > idx_item else ""
                        c_ing = r[idx_ing].strip() if len(r) > idx_ing else ""
                        c_unit = r[idx_unit].strip() if len(r) > idx_unit else ""
                        c_qty = r[idx_qty].strip() if len(r) > idx_qty else ""
                        c_price = r[idx_price].strip() if len(r) > idx_price else ""
                        if c_item and not c_item.upper().startswith("TOTAL:"):
                            current_porcao = c_item
                            current_raw_ings = []
                            if c_ing:
                                current_raw_ings.append((c_ing, c_qty, c_unit))
                        elif not c_item and current_porcao and c_ing:
                            current_raw_ings.append((c_ing, c_qty, c_unit))
                        elif c_item.upper().startswith("TOTAL:"):
                            p_title = current_porcao or c_item.split(":", 1)[-1].strip()
                            if c_price:
                                checked_count += 1
                                before_len = len(updated.get("porcoes", []))
                                mista_desc = _format_porcao_mista_desc(p_title, current_raw_ings)
                                status, msg = _match_and_upsert(
                                    updated["porcoes"],
                                    p_title,
                                    c_price,
                                    mista_desc,
                                    porcoes_aliases,
                                    price_only_desc=not bool(mista_desc),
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
                            current_raw_ings = []

    # --------------------------------------------------------------------------
    # B) ABA: Lanches (Dog Salsicha + X Dog Hambúrguer)
    # --------------------------------------------------------------------------
    if "Lanches" in tabs_rows:
        rows = tabs_rows["Lanches"]
        if len(rows) > 1:
            sections_touched.add("Dog Salsicha")
            sections_touched.add("X Dog Hambúrguer")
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

            if _has_cardapio_column(rows):
                parsed = parse_filtered_tab_rows(rows, include_ingredients=True)
                checked_count += len(parsed)
                parsed_dogs = []
                parsed_xdogs = []
                for it in parsed:
                    norm_title = _norm(it.get("name", ""))
                    if norm_title.startswith("dog_") and not norm_title.startswith("x_dog"):
                        parsed_dogs.append(it)
                    else:
                        parsed_xdogs.append(it)

                new_dogs, u1, a1, r1, c1 = _rebuild_filtered_section(
                    updated.get("dog_salsicha", []),
                    parsed_dogs,
                    dog_aliases,
                    price_only_desc=False,
                    add_new_items=add_new_items,
                    has_num=True,
                    sec_tag="Dog Salsicha",
                )
                new_xdogs, u2, a2, r2, c2 = _rebuild_filtered_section(
                    updated.get("xdog_hamburguer", []),
                    parsed_xdogs,
                    lanches_aliases,
                    price_only_desc=False,
                    add_new_items=add_new_items,
                    has_num=True,
                    sec_tag="X Dog Hambúrguer",
                )
                updated["dog_salsicha"] = new_dogs
                updated["xdog_hamburguer"] = new_xdogs
                updated_count += u1 + u2
                added_count += a1 + a2
                removed_count += r1 + r2
                changes.extend(c1 + c2)
            else:
                has_num_col = "cardapio" in _norm(rows[0][0]) or "num" in _norm(rows[0][0]) or _norm(rows[0][0]) == "n"
                idx_item = 1 if has_num_col else 0
                idx_ing = 2 if has_num_col else 1
                idx_price = 7 if has_num_col else 6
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
    if "Simulador_Marmitas_P_M_G" in tabs_rows:
        rows = tabs_rows["Simulador_Marmitas_P_M_G"]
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
    elif "Ficha_Tecnica_Marmitas" in tabs_rows:
        rows = tabs_rows["Ficha_Tecnica_Marmitas"]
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
    # D) ABA: Bebidas (Sucos Naturais, Cervejas & Drinks, Bebidas Sem Álcool)
    #    Nunca renderiza sublinhas ↳ (usadas apenas para auditoria de CMV).
    # --------------------------------------------------------------------------
    if "Bebidas" in tabs_rows:
        rows = tabs_rows["Bebidas"]
        if len(rows) > 1:
            sections_touched.add("Sucos Naturais")
            sections_touched.add("Cervejas & Drinks")
            sections_touched.add("Bebidas Sem Álcool")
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

            if _has_cardapio_column(rows):
                parsed = parse_filtered_tab_rows(rows, include_ingredients=False)
                checked_count += len(parsed)
                parsed_sucos = []
                parsed_alcool = []
                parsed_sem_alcool = []
                for it in parsed:
                    nb = _norm(it.get("name", ""))
                    if nb.startswith("suco_"):
                        parsed_sucos.append(it)
                    elif any(
                        k in nb
                        for k in [
                            "heineken", "original", "brahma", "skol", "amstel",
                            "budweiser", "whisky", "jack", "white_horse", "vodka",
                            "smirnoff", "chopp", "caipirinha", "cerveja", "dose",
                            "baldinho", "ice",
                        ]
                    ):
                        parsed_alcool.append(it)
                    else:
                        parsed_sem_alcool.append(it)

                new_sucos, u1, a1, r1, c1 = _rebuild_filtered_section(
                    updated.get("sucos", []),
                    parsed_sucos,
                    sucos_aliases,
                    price_only_desc=True,
                    add_new_items=add_new_items,
                    has_num=True,
                    sec_tag="Sucos",
                )
                new_alcool, u2, a2, r2, c2 = _rebuild_filtered_section(
                    updated.get("cervejas_drinks", []),
                    parsed_alcool,
                    alcool_aliases,
                    price_only_desc=True,
                    add_new_items=add_new_items,
                    has_num=True,
                    sec_tag="Cervejas & Drinks",
                )
                new_sem, u3, a3, r3, c3 = _rebuild_filtered_section(
                    updated.get("bebidas_sem_alcool", []),
                    parsed_sem_alcool,
                    sem_alcool_aliases,
                    price_only_desc=True,
                    add_new_items=add_new_items,
                    has_num=True,
                    sec_tag="Bebidas",
                )
                updated["sucos"] = new_sucos
                updated["cervejas_drinks"] = new_alcool
                updated["bebidas_sem_alcool"] = new_sem
                updated_count += u1 + u2 + u3
                added_count += a1 + a2 + a3
                removed_count += r1 + r2 + r3
                changes.extend(c1 + c2 + c3)
            else:
                has_num_col = "cardapio" in _norm(rows[0][0]) or "num" in _norm(rows[0][0]) or _norm(rows[0][0]) == "n"
                idx_name = 1 if has_num_col else 0
                idx_price = 5 if has_num_col else 4
                for r in rows[1:]:
                    if not r or len(r) <= idx_price:
                        continue
                    b_name = r[idx_name].strip()
                    b_price = r[idx_price].strip()
                    if not b_name or not b_price or b_name.startswith("↳"):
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
                        before_len = len(updated.get("cervejas_drinks", []))
                        target_al = [("__no_alias__", "__no_alias__")] if "dose_" in nb else alcool_aliases
                        status, msg = _match_and_upsert(
                            updated["cervejas_drinks"], b_name, b_price, "", target_al, price_only_desc=True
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
    # E) ABA: Crepes (ignora sublinhas ↳ e bloco inferior FICHA TÉCNICA MÃE)
    # --------------------------------------------------------------------------
    for crepes_tab in ("Crepes", "Crepe", "Crepes_Suicos"):
        if crepes_tab in tabs_rows:
            rows = tabs_rows[crepes_tab]
            if len(rows) > 1:
                sections_touched.add("Crepe Suíço")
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
                if _has_cardapio_column(rows):
                    parsed = parse_filtered_tab_rows(
                        rows, include_ingredients=False, stop_on_ficha_mae=True
                    )
                    checked_count += len(parsed)
                    new_crepes, u_cnt, a_cnt, r_cnt, sec_changes = _rebuild_filtered_section(
                        updated.get("crepes", []),
                        parsed,
                        crepes_aliases,
                        price_only_desc=True,
                        add_new_items=add_new_items,
                        has_num=True,
                        sec_tag="Crepes",
                    )
                    updated["crepes"] = new_crepes
                    updated_count += u_cnt
                    added_count += a_cnt
                    removed_count += r_cnt
                    changes.extend(sec_changes)
                else:
                    has_num_col = "cardapio" in _norm(rows[0][0]) or "num" in _norm(rows[0][0]) or _norm(rows[0][0]) == "n"
                    idx_item = 1 if has_num_col else 0
                    idx_price = 7 if has_num_col else 6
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

    # --------------------------------------------------------------------------
    # F) ABA: Adicionais (tabela simples sem numeração, filtrada por Cardápio='Sim')
    # --------------------------------------------------------------------------
    if "Adicionais" in tabs_rows:
        rows = tabs_rows["Adicionais"]
        if len(rows) > 1 and _has_cardapio_column(rows):
            sections_touched.add("Adicionais")
            adicionais_aliases = [
                ("ovo", "ovo"),
                ("mussarela", "mussarela"),
                ("frango_desfiado", "frango_desfiado"),
                ("calabresa", "calabresa"),
                ("bacon", "bacon"),
                ("hamburguer_160g", "hamburguer_160gr"),
                ("hamburguer_160gr", "hamburguer_160gr"),
                ("alcatra", "alcatra_em_tiras"),
                ("presunto", "presunto"),
                ("cebola", "cebola"),
                ("cheddar", "cheddar"),
                ("catupiry", "catupiry"),
                ("salsicha", "salsicha"),
            ]
            parsed = parse_filtered_tab_rows(rows, include_ingredients=False)
            checked_count += len(parsed)
            new_adds, u_cnt, a_cnt, r_cnt, sec_changes = _rebuild_filtered_section(
                updated.get("adicionais", []),
                parsed,
                adicionais_aliases,
                price_only_desc=True,
                add_new_items=add_new_items,
                has_num=False,
                sec_tag="Adicionais",
            )
            updated["adicionais"] = new_adds
            updated_count += u_cnt
            added_count += a_cnt
            removed_count += r_cnt
            changes.extend(sec_changes)

    # --------------------------------------------------------------------------
    # G) ABA: Combos (filtrada por Cardápio='Sim', suporta ficha técnica ou linha única)
    # --------------------------------------------------------------------------
    if "Combos" in tabs_rows:
        rows = tabs_rows["Combos"]
        if len(rows) > 1 and _has_cardapio_column(rows):
            sections_touched.add("Combos da Arena")
            combos_aliases = [
                ("combo_duo_dog_simples", "combo_duo_dog_simples"),
                ("combo_duo_dog_bacon", "combo_duo_dog_bacon"),
                ("combo_duo_dog_calabresa", "combo_duo_dog_calabresa"),
                ("combo_duo_dog_frango", "combo_duo_dog_frango"),
                ("combo_duo_x_burguer", "combo_duo_x_dog_burguer"),
                ("combo_duo_x_salada", "combo_duo_x_dog_salada"),
                ("combo_duo_x_bacon", "combo_duo_x_dog_bacon"),
                ("combo_duo_x_calabresa", "combo_duo_x_dog_calabresa"),
                ("combo_duo_x_frango", "combo_duo_x_dog_frango"),
                ("combo_dog_simples", "combo_dog_simples"),
                ("combo_dog_bacon", "combo_dog_bacon"),
                ("combo_dog_calabresa", "combo_dog_calabresa"),
                ("combo_dog_frango", "combo_dog_frango"),
                ("combo_x_burguer", "combo_x_dog_burguer"),
                ("combo_x_salada", "combo_x_dog_salada"),
                ("combo_x_bacon", "combo_x_dog_bacon"),
                ("combo_x_calabresa", "combo_x_dog_calabresa"),
                ("combo_x_frango", "combo_x_dog_frango"),
                ("combo_dupla_arena", "combo_dupla_arena"),
                ("combo_galera_pos_jogo", "combo_galera_pos_jogo"),
            ]
            parsed = parse_filtered_tab_rows(
                rows, include_ingredients=False, split_combo_desc=True
            )
            checked_count += len(parsed)
            new_combos, u_cnt, a_cnt, r_cnt, sec_changes = _rebuild_filtered_section(
                updated.get("combos", []),
                parsed,
                combos_aliases,
                price_only_desc=False,
                add_new_items=add_new_items,
                has_num=True,
                sec_tag="Combos da Arena",
            )
            updated["combos"] = new_combos
            updated_count += u_cnt
            added_count += a_cnt
            removed_count += r_cnt
            changes.extend(sec_changes)

    resequence_numbered(updated)

    stats = {
        "total_rows_imported": checked_count,
        "updated_count": updated_count,
        "added_count": added_count,
        "removed_count": removed_count,
        "tabs_detected": tabs,
        "sections_updated": sorted(list(sections_touched)),
        "changes": changes if changes else ["Todos os itens sincronizados já estavam com os preços iguais aos da planilha."],
    }
    return updated, stats


def sync_from_google_sheet(sheet_url_or_id: str, current_data: dict, price_mode: str = "atual", add_new_items: bool = True) -> tuple[dict, dict]:
    """
    Sincroniza o Cardápio diretamente com a planilha do Google Sheets.
    Suporta tanto:
    1) A planilha de Gestão & Ficha Técnica da Arena Juvenal (múltiplas abas com coluna 'Cardápio')
    2) Uma planilha direta no formato padrão do Cardápio (Categoria, Numero, Nome, Preco, Descricao)
    """
    sheet_id = extract_google_sheet_id(sheet_url_or_id)
    tabs = get_google_sheet_tabs(sheet_id)

    target_tabs = []
    for candidate in (
        ["Cardapio", "Cardápio"]
        + tabs[:1]
        + [
            "Porcoes",
            "Lanches",
            "Simulador_Marmitas_P_M_G",
            "Ficha_Tecnica_Marmitas",
            "Bebidas",
            "Crepes",
            "Crepe",
            "Crepes_Suicos",
            "Adicionais",
            "Combos",
        ]
    ):
        if candidate in tabs and candidate not in target_tabs:
            target_tabs.append(candidate)

    tabs_rows: dict[str, list[list[str]]] = {}
    for tab_name in target_tabs:
        tabs_rows[tab_name] = fetch_tab_rows(sheet_id, tab_name)

    updated, stats = sync_from_tabs_dict(
        tabs_rows, current_data, price_mode=price_mode, add_new_items=add_new_items
    )
    stats["tabs_detected"] = tabs
    return updated, stats


if __name__ == "__main__":
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            d = json.load(f)
        path = save_local_csv(d)
        print(f"Planilha local gerada com sucesso em: {path}")
