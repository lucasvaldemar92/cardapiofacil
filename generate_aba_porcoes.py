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


# Ficha Técnica de Insumos para cada uma das 14 Porções do Cardápio (baseada nos custos reais da planilha)
PORCOES_RECIPES = {
    "01": [  # Aipim 400g
        ("Aipim / Mandioca Congelada", "g", 400, 0.00625),
        ("Óleo de Algodão Fritura (Rateio)", "un", 1, 0.2500),
        ("Gás / Energia de Cocção", "un", 1, 0.1500),
        ("Condimentos / Sal / Molho", "un", 1, 0.1000),
        ("Embalagem / Forro Descartável", "un", 1, 0.2000),
    ],
    "02": [  # Anel de Cebola 400g
        ("Anel de Cebola Empanado Congelado", "g", 400, 0.0145),
        ("Óleo de Algodão Fritura (Rateio)", "un", 1, 0.3500),
        ("Gás / Energia de Cocção", "un", 1, 0.2000),
        ("Condimentos / Molho", "un", 1, 0.2500),
        ("Embalagem / Forro Descartável", "un", 1, 0.3000),
    ],
    "03": [  # Alcatra Pequena 500gr (500g alcatra + 500g fritas)
        ("Alcatra Bovina Limpa em Tiras", "g", 500, 0.03792),
        ("Batata Pré-Frita 9mm (McCain)", "g", 500, 0.0090),
        ("Cebola / Tempero de Chapa", "g", 50, 0.0045),
        ("Óleo de Algodão + Gás / Cocção", "un", 1, 1.5000),
        ("Condimentos / Molhos / Farofa", "un", 1, 0.7750),
        ("Embalagem / Travessa Térmica", "un", 1, 1.5000),
    ],
    "04": [  # Alcatra Grande 1kg (1kg alcatra + 1kg fritas)
        ("Alcatra Bovina Limpa em Tiras", "g", 1000, 0.03791),
        ("Batata Pré-Frita 9mm (McCain)", "g", 1000, 0.0090),
        ("Cebola / Tempero de Chapa", "g", 100, 0.0045),
        ("Óleo de Algodão + Gás / Cocção", "un", 1, 3.0000),
        ("Condimentos / Molhos / Farofa", "un", 1, 1.5500),
        ("Embalagem / Travessa Térmica", "un", 1, 3.0000),
    ],
    "05": [  # Batata Frita 500g
        ("Batata Pré-Frita 9mm (McCain)", "g", 500, 0.0090),
        ("Óleo de Algodão Fritura (Rateio)", "un", 1, 0.4500),
        ("Gás / Energia de Cocção", "un", 1, 0.2500),
        ("Condimentos / Sal / Sachês", "un", 1, 0.1500),
        ("Embalagem / Descartáveis", "un", 1, 0.3500),
    ],
    "06": [  # Batata Frita 1kg
        ("Batata Pré-Frita 9mm (McCain)", "g", 1000, 0.0090),
        ("Óleo de Algodão Fritura (Rateio)", "un", 1, 0.7500),
        ("Gás / Energia de Cocção", "un", 1, 0.4000),
        ("Condimentos / Sal / Sachês", "un", 1, 0.2000),
        ("Embalagem / Descartáveis", "un", 1, 0.4500),
    ],
    "07": [  # Calabresa Acebolada 400g
        ("Linguiça Calabresa Defumada Fatiada", "g", 400, 0.02256),
        ("Cebola Pera Fatiada na Chapa", "g", 88, 0.0045),
        ("Óleo / Manteiga de Chapa", "un", 1, 0.2000),
        ("Gás / Energia de Cocção", "un", 1, 0.4000),
        ("Acompanhamento Pão / Condimentos", "un", 1, 0.7000),
        ("Embalagem / Descartáveis", "un", 1, 0.5000),
    ],
    "08": [  # Frango a Passarinho 500g
        ("Frango a Passarinho Marinado", "g", 500, 0.0096),
        ("Óleo de Algodão Fritura (Rateio)", "un", 1, 0.6500),
        ("Gás / Energia de Cocção", "un", 1, 0.3500),
        ("Alho Frito / Salsinha / Condimentos", "un", 1, 0.3500),
        ("Embalagem / Descartáveis", "un", 1, 0.3500),
    ],
    "09": [  # Frango a Passarinho 1kg
        ("Frango a Passarinho Marinado", "g", 1000, 0.0095),
        ("Óleo de Algodão Fritura (Rateio)", "un", 1, 1.2000),
        ("Gás / Energia de Cocção", "un", 1, 0.6500),
        ("Alho Frito / Salsinha / Condimentos", "un", 1, 0.6500),
        ("Embalagem / Descartáveis", "un", 1, 0.5000),
    ],
    "10": [  # Mista de Frango (500g frango + 200g calabresa + 200g batata)
        ("Filezinho Sassami de Frango em Iscas", "g", 500, 0.0135),
        ("Linguiça Calabresa Fatiada", "g", 200, 0.02256),
        ("Batata Pré-Frita 9mm (McCain)", "g", 200, 0.0090),
        ("Óleo de Algodão + Gás / Cocção", "un", 1, 1.3000),
        ("Condimentos / Molhos", "un", 1, 0.4500),
        ("Embalagem / Descartáveis", "un", 1, 0.4500),
    ],
    "11": [  # MISTA DE ALCATRA (500GR ALCATRA + 200GR BATATA + 200GR CALABRESA)
        ("Alcatra Bovina Limpa em Tiras", "g", 500, 0.0379),
        ("Linguiça Calabresa Fatiada", "g", 200, 0.02256),
        ("Batata Pré-Frita 9mm (McCain)", "g", 200, 0.0090),
        ("Óleo de Algodão + Gás / Cocção", "un", 1, 1.5000),
        ("Condimentos / Molhos", "un", 1, 0.8000),
        ("Embalagem / Descartáveis", "un", 1, 0.8000),
    ],
    "12": [  # Nuggets 500gr
        ("Nuggets de Frango Crocante Congelado", "g", 500, 0.0144),
        ("Óleo de Algodão Fritura (Rateio)", "un", 1, 0.5000),
        ("Gás / Energia de Cocção", "un", 1, 0.2500),
        ("Condimentos / Molho Barbecue/Maionese", "un", 1, 0.2500),
        ("Embalagem / Descartáveis", "un", 1, 0.3000),
    ],
    "13": [  # Tilápia 500g
        ("Filé de Tilápia Corte V Empanado", "g", 500, 0.0280),
        ("Óleo de Algodão Fritura (Rateio)", "un", 1, 0.9000),
        ("Gás / Energia de Cocção", "un", 1, 0.4500),
        ("Farinha Empanamento / Molho Tártaro / Limão", "un", 1, 0.9500),
        ("Embalagem / Descartáveis", "un", 1, 0.5000),
    ],
    "14": [  # Tilápia 1kg
        ("Filé de Tilápia Corte V Empanado", "g", 1000, 0.0275),
        ("Óleo de Algodão Fritura (Rateio)", "un", 1, 1.6000),
        ("Gás / Energia de Cocção", "un", 1, 0.8000),
        ("Farinha Empanamento / Molho Tártaro / Limão", "un", 1, 1.8000),
        ("Embalagem / Descartáveis", "un", 1, 0.8000),
    ],
}


def generate_aba_porcoes():
    rows_tsv = []
    rows_csv = []
    # Exatamente o mesmo padrão de 10 colunas da aba Lanches!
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
    porcoes_list = data.get("porcoes", [])
    summary = []

    for idx_p, item in enumerate(porcoes_list):
        num_code = item.get("num", f"{idx_p+1:02d}")
        name_upper = item["name"].upper()
        price_val = parse_price_float(item["price"])
        ings = PORCOES_RECIPES.get(num_code, PORCOES_RECIPES["05"])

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

        if idx_p < len(porcoes_list) - 1:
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

    with open("aba_porcoes_google_sheets.tsv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerows(rows_tsv)

    with open("aba_porcoes_google_sheets.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";", lineterminator="\n")
        w.writerows(rows_csv)

    return summary


if __name__ == "__main__":
    s = generate_aba_porcoes()
    print(f"Geradas {len(s)} fichas tecnicas de Porcoes no mesmo padrao de Lanches:")
    for it in s:
        print(f"  #{it['num']} {it['name']:28s} | Custo: {it['custo']:9s} | Venda: {it['preco']:9s} | CMV: {it['cmv']:6s} | Margem: {it['margem']}")
