import csv
import json

with open("cardapio_data.json", "r", encoding="utf-8") as f:
    data = json.load(f)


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


# Ficha Técnica de Insumos para cada um dos 9 Crepes Suíços (#35 a #43)
CREPES_RECIPES = {
    "35": [  # Crepe Frango c/ Catupiry
        ("Massa Base de Crepe Suíço (Leite/Ovos/Trigo)", "g", 70, 0.0095),
        ("Filé Sassami / Frango Desfiado Temperado", "g", 35, 0.0150),
        ("Requeijão Cremoso / Catupiry (Bisnaga)", "g", 20, 0.0180),
        ("Palito de Madeira + Saquinho Térmico / Guardanapo", "un", 1, 0.1800),
        ("Rateio Energia Crepeira e Manteiga", "un", 1, 0.2500),
    ],
    "36": [  # Crepe Queijo
        ("Massa Base de Crepe Suíço (Leite/Ovos/Trigo)", "g", 70, 0.0095),
        ("Queijo Mussarela em Bastão", "g", 45, 0.0357),
        ("Palito de Madeira + Saquinho Térmico / Guardanapo", "un", 1, 0.1800),
        ("Rateio Energia Crepeira e Manteiga", "un", 1, 0.2500),
    ],
    "37": [  # Crepe Presunto e Queijo
        ("Massa Base de Crepe Suíço (Leite/Ovos/Trigo)", "g", 70, 0.0095),
        ("Queijo Mussarela Fatiada / Bastão", "g", 30, 0.0357),
        ("Presunto Fatiado", "g", 22, 0.0247),
        ("Palito de Madeira + Saquinho Térmico / Guardanapo", "un", 1, 0.1800),
        ("Rateio Energia Crepeira e Manteiga", "un", 1, 0.2500),
    ],
    "38": [  # Crepe Pizza (Presunto, queijo e orégano)
        ("Massa Base de Crepe Suíço (Leite/Ovos/Trigo)", "g", 70, 0.0095),
        ("Queijo Mussarela Fatiada / Bastão", "g", 30, 0.0357),
        ("Presunto Fatiado", "g", 22, 0.0247),
        ("Tomate / Orégano Desidratado", "g", 10, 0.0120),
        ("Palito de Madeira + Saquinho Térmico / Guardanapo", "un", 1, 0.1800),
        ("Rateio Energia Crepeira e Manteiga", "un", 1, 0.2500),
    ],
    "39": [  # Crepe Charge
        ("Massa Base de Crepe Suíço (Leite/Ovos/Trigo)", "g", 70, 0.0095),
        ("Chocolate Ao Leite / Meio Amargo Forneável", "g", 30, 0.0420),
        ("Doce de Leite / Caramelo + Amendoim Torrado", "g", 25, 0.0280),
        ("Palito de Madeira + Saquinho Térmico / Guardanapo", "un", 1, 0.1800),
        ("Rateio Energia Crepeira e Manteiga", "un", 1, 0.2500),
    ],
    "40": [  # Crepe Chocolate Preto
        ("Massa Base de Crepe Suíço (Leite/Ovos/Trigo)", "g", 70, 0.0095),
        ("Chocolate Preto Ao Leite Forneável", "g", 45, 0.0420),
        ("Palito de Madeira + Saquinho Térmico / Guardanapo", "un", 1, 0.1800),
        ("Rateio Energia Crepeira e Manteiga", "un", 1, 0.2500),
    ],
    "41": [  # Crepe Chocolate Branco
        ("Massa Base de Crepe Suíço (Leite/Ovos/Trigo)", "g", 70, 0.0095),
        ("Chocolate Branco Forneável", "g", 45, 0.0450),
        ("Palito de Madeira + Saquinho Térmico / Guardanapo", "un", 1, 0.1800),
        ("Rateio Energia Crepeira e Manteiga", "un", 1, 0.2500),
    ],
    "42": [  # Crepe Dois Amores (Chocolate preto e branco)
        ("Massa Base de Crepe Suíço (Leite/Ovos/Trigo)", "g", 70, 0.0095),
        ("Chocolate Preto Ao Leite Forneável", "g", 25, 0.0420),
        ("Chocolate Branco Forneável", "g", 25, 0.0450),
        ("Palito de Madeira + Saquinho Térmico / Guardanapo", "un", 1, 0.1800),
        ("Rateio Energia Crepeira e Manteiga", "un", 1, 0.2500),
    ],
    "43": [  # Crepe Prestígio
        ("Massa Base de Crepe Suíço (Leite/Ovos/Trigo)", "g", 70, 0.0095),
        ("Chocolate Preto Ao Leite Forneável", "g", 35, 0.0420),
        ("Coco Ralado Úmido / Creme de Coco", "g", 20, 0.0320),
        ("Palito de Madeira + Saquinho Térmico / Guardanapo", "un", 1, 0.1800),
        ("Rateio Energia Crepeira e Manteiga", "un", 1, 0.2500),
    ],
}


def generate_aba_crepes():
    rows_tsv = []
    rows_csv = []
    # Exatamente o mesmo padrão de 10 colunas de Lanches e Porcoes!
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
    crepes_list = data.get("crepes", [])
    summary = []

    for idx_c, item in enumerate(crepes_list):
        num_code = item.get("num", f"{idx_c+35:02d}")
        name_upper = item["name"].upper()
        price_val = parse_price_float(item["price"])
        ings = CREPES_RECIPES.get(num_code, CREPES_RECIPES["36"])

        start_row = current_row
        total_qty = 0
        total_cost = 0.0

        for i, (ing_name, unit, qty, unit_cost) in enumerate(ings):
            line_cost = qty * unit_cost
            total_qty += qty
            total_cost += line_cost

            col_num = f"'{num_code}" if i == 0 else ""
            col_item = name_upper if i == 0 else ""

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

        if idx_c < len(crepes_list) - 1:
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

    with open("aba_crepes_google_sheets.tsv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerows(rows_tsv)

    with open("aba_crepes_google_sheets.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";", lineterminator="\n")
        w.writerows(rows_csv)

    return summary


if __name__ == "__main__":
    s = generate_aba_crepes()
    print(f"Geradas {len(s)} fichas tecnicas de Crepes (#35 a #43) no mesmo padrao de Lanches:")
    for it in s:
        print(f"  #{it['num']} {it['name']:28s} | Custo: {it['custo']:9s} | Venda: {it['preco']:9s} | CMV: {it['cmv']:6s} | Margem: {it['margem']}")
