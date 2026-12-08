import csv
import json

with open("cardapio_data.json", "r", encoding="utf-8") as f:
    data = json.load(f)

INSUMOS = {
    "pao_brioche": ("Pão Brioche Selado", "un", 1, 1.5000),
    "pao_dog": ("Pão de Hot Dog Macio", "un", 1, 1.1000),
    "hamburguer_160": ("Hambúrguer Patinho Moído (160g)", "g", 160, 0.0226),
    "salsicha_dupla": ("Salsicha Hot Dog (2 unidades)", "g", 100, 0.0080),
    "presunto": ("Presunto Fatiado", "g", 22, 0.0247),
    "mussarela": ("Queijo Mussarela Fatiada", "g", 45, 0.0357),
    "ovo": ("Ovo Tipo A Frito no Aro", "un", 1, 0.6500),
    "frango_desfiado": ("Filé Sassami / Frango Desfiado", "g", 80, 0.0150),
    "bacon": ("Bacon Fatiado / Cubos Crocante Chapa", "g", 40, 0.0349),
    "calabresa": ("Linguiça Calabresa Fatiada", "g", 60, 0.0226),
    "alcatra": ("Alcatra Bovina em Tiras", "g", 100, 0.0379),
    "cebola": ("Cebola Pera Fatiada na Chapa", "g", 40, 0.0045),
    "tomate": ("Tomate Fatiado Drenado", "g", 40, 0.0085),
    "alface": ("Alface Crespa Higienizada Seca", "g", 20, 0.0120),
    "batata_palha": ("Batata Palha Extra Crocante", "g", 25, 0.0220),
    "maionese_ketchup": ("Maionese da Casa + Catchup", "g", 25, 0.0170),
    "papel_acoplado": ("Papel Acoplado Térmico 32x44", "un", 1, 0.1698),
    "saco_kraft": ("Saco Kraft Delivery / Guardanapos", "un", 1, 0.1700),
    "rateio": ("Rateio Gás, Chapa e Manteiga", "un", 1, 0.4000),
}


def parse_price_float(p_str: str) -> float:
    clean = p_str.upper().replace("R$", "").strip().replace(".", "").replace(",", ".")
    return float(clean) if clean else 0.0


def fmt_num_pt(val: float, decimals: int = 2) -> str:
    return f"{val:.{decimals}f}".replace(".", ",")


def fmt_brl(val: float, decimals: int = 2) -> str:
    s = f"{val:,.{decimals}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    if decimals == 4:
        s = s.rstrip("0")
        if len(s.split(",")[1]) < 2:
            s = s + ("0" * (2 - len(s.split(",")[1])))
    return f"R$ {s}"


def build_ingredients_for_item(section: str, item: dict) -> list[tuple[str, str, int, float]]:
    desc = (item.get("desc", "") + " " + item.get("name", "")).lower()
    ings = []

    if section == "dog_salsicha":
        ings.append(INSUMOS["pao_dog"])
        ings.append(INSUMOS["salsicha_dupla"])
    else:
        ings.append(INSUMOS["pao_brioche"])
        ings.append(INSUMOS["hamburguer_160"])

    if "alcatra" in desc:
        ings.append(INSUMOS["alcatra"])
    if "frango" in desc:
        ings.append(INSUMOS["frango_desfiado"])
    if "calabresa" in desc:
        ings.append(INSUMOS["calabresa"])
    if "bacon" in desc:
        ings.append(INSUMOS["bacon"])
    if "ovo" in desc or "egg" in desc:
        ings.append(INSUMOS["ovo"])
    if "presunto" in desc:
        ings.append(INSUMOS["presunto"])
    if "mussarela" in desc or "queijo" in desc:
        ings.append(INSUMOS["mussarela"])
    if "cebola" in desc or "acebolado" in desc:
        ings.append(INSUMOS["cebola"])
    if "tomate" in desc or "salada" in desc:
        ings.append(INSUMOS["tomate"])
    if "alface" in desc:
        ings.append(INSUMOS["alface"])
    if "batata palha" in desc:
        ings.append(INSUMOS["batata_palha"])

    ings.append(INSUMOS["maionese_ketchup"])
    ings.append(INSUMOS["papel_acoplado"])
    ings.append(INSUMOS["saco_kraft"])
    ings.append(INSUMOS["rateio"])
    return ings


def generate_aba_lanches():
    rows_tsv = []
    rows_csv = []
    # Coluna A agora é "Nº Cardápio", seguida pelas 9 colunas originais (Colunas B até J)
    header = [
        "Nº Cardápio",
        "Item / Prato",
        "Ingrediente / Insumo Operacional",
        "Unidade",
        "Qtd Aferida (Balança)",
        "Custo Unitário Base (R$)",
        "Custo do Insumo (R$)",
        "Preço Venda (R$)",
        "CMV (%)",
        "Margem Contribuição (R$)",
    ]
    rows_tsv.append(header)
    rows_csv.append(header)

    current_row = 2

    all_lanches = []
    for it in data.get("dog_salsicha", []):
        all_lanches.append(("dog_salsicha", it))
    for it in data.get("xdog_hamburguer", []):
        all_lanches.append(("xdog_hamburguer", it))

    summary = []

    for idx_lanche, (sec, item) in enumerate(all_lanches):
        num_code = item.get("num", "")
        name_upper = item["name"].upper()
        price_val = parse_price_float(item["price"])
        ings = build_ingredients_for_item(sec, item)

        start_row = current_row
        total_qty = 0
        total_cost = 0.0

        for i, (ing_name, unit, qty, unit_cost) in enumerate(ings):
            line_cost = qty * unit_cost
            total_qty += qty
            total_cost += line_cost

            col_num = f"'{num_code}" if i == 0 else ""
            col_item = name_upper if i == 0 else ""
            # Agora: E = Qtd Aferida, F = Custo Unitário Base, G = Custo do Insumo (=E*F)
            row_tsv = [
                col_num,
                col_item,
                ing_name,
                unit,
                str(qty),
                fmt_num_pt(unit_cost, 4),
                f"=E{current_row}*F{current_row}",
                "",
                "",
                "",
            ]
            row_csv = [
                num_code if i == 0 else "",
                col_item,
                ing_name,
                unit,
                str(qty),
                fmt_brl(unit_cost, 4),
                fmt_brl(line_cost, 2),
                "",
                "",
                "",
            ]
            rows_tsv.append(row_tsv)
            rows_csv.append(row_csv)
            current_row += 1

        end_row = current_row - 1
        cmv_pct = (total_cost / price_val * 100.0) if price_val > 0 else 0.0
        margem_val = price_val - total_cost - (price_val * 0.0988)

        r = current_row
        # Linha TOTAL:
        # A = Nº Cardápio, B = TOTAL: <NOME>, C = Soma Direta..., D = "-", E = =SOMA(E..), F = "", G = =SOMA(G..), H = Preço Venda, I = =G/H, J = =H-G-(H*0,0988)
        total_row_tsv = [
            f"'{num_code}",
            f"TOTAL: {name_upper}",
            "Soma Direta Insumos + Embalagens",
            "-",
            f"=SOMA(E{start_row}:E{end_row})",
            "",
            f"=SOMA(G{start_row}:G{end_row})",
            fmt_num_pt(price_val, 2),
            f"=G{r}/H{r}",
            f"=H{r}-G{r}-(H{r}*0,0988)",
        ]
        total_row_csv = [
            num_code,
            f"TOTAL: {name_upper}",
            "Soma Direta Insumos + Embalagens",
            "-",
            str(total_qty),
            "",
            fmt_brl(total_cost, 2),
            fmt_brl(price_val, 2),
            f"{cmv_pct:.1f}%".replace(".", ","),
            fmt_brl(margem_val, 2),
        ]
        rows_tsv.append(total_row_tsv)
        rows_csv.append(total_row_csv)
        current_row += 1

        if idx_lanche < len(all_lanches) - 1:
            blank = ["", "", "", "", "", "", "", "", "", ""]
            rows_tsv.append(blank)
            rows_csv.append(blank)
            current_row += 1

        summary.append({
            "num": num_code,
            "name": name_upper,
            "peso_g": total_qty,
            "custo": fmt_brl(total_cost, 2),
            "preco": fmt_brl(price_val, 2),
            "cmv": f"{cmv_pct:.1f}%".replace(".", ","),
            "margem": fmt_brl(margem_val, 2),
        })

    with open("aba_lanches_google_sheets.tsv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerows(rows_tsv)

    with open("aba_lanches_google_sheets.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";", lineterminator="\n")
        w.writerows(rows_csv)

    return summary


if __name__ == "__main__":
    s = generate_aba_lanches()
    print(f"Gerados {len(s)} lanches com coluna Nº Cardápio (01 a N) para a aba Lanches.")
