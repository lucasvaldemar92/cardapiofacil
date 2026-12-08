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
    return f"R$ {s}"


# Metadados operacionais para cada bebida do cardápio (#44 a #91):
# (Volume / Unidade, Fornecedor Homologado, Custo Compra Unitário R$, Regra de Controle / Estoque)
BEBIDAS_META = {
    # Sucos Naturais (#44 a #47)
    "44": ("Copo 400ml (1 Polpa 100g)", "S.O.S Distribuidora", 2.15, "1 polpa 100g = 1 copo 400ml c/ água. Padrão de bancada."),
    "45": ("Copo 400ml (1 Polpa + Leite)", "S.O.S Distribuidora / Laticínios", 3.45, "1 polpa 100g + 250ml leite integral."),
    "46": ("Jarra 2 Litros (4 Polpas)", "S.O.S Distribuidora", 7.80, "4 polpas de 100g p/ jarra de 2L c/ água."),
    "47": ("Jarra 2 Litros (4 Polpas + Leite)", "S.O.S Distribuidora / Laticínios", 12.20, "4 polpas de 100g + 1L leite integral."),
    # Cervejas & Drinks (#48 a #66)
    "48": ("Copo 500ml", "Fornecedor Bar / DRJ", 6.20, "Tiragem controlada na chopeira."),
    "49": ("Lata 350ml", "Ambev", 2.79, "Giro rápido de geladeira."),
    "50": ("Lata 350ml", "Ambev", 2.69, "Giro rápido de geladeira."),
    "51": ("Lata 350ml", "Heineken Brasil / DRJ", 2.75, "Giro rápido de geladeira."),
    "52": ("Lata 350ml", "Ambev", 3.10, "Cerveja lata linha premium Ambev."),
    "53": ("Long Neck 330ml", "Fornecedor Bar / DRJ", 5.63, "Conferência de tampa no caixa. Compra em fardo fechado."),
    "54": ("Long Neck 330ml", "Ambev", 5.20, "Long neck linha premium."),
    "55": ("Long Neck 330ml", "Fornecedor Bar / DRJ", 5.90, "Opção zero álcool long neck."),
    "56": ("Combo 6 Latas 350ml", "Ambev", 16.74, "Baldinho c/ gelo (6x Brahma Lata)."),
    "57": ("Combo 6 Latas 350ml", "Ambev", 16.14, "Baldinho c/ gelo (6x Skol Lata)."),
    "58": ("Combo 6 Latas 350ml", "Heineken Brasil / DRJ", 16.50, "Baldinho c/ gelo (6x Amstel Lata)."),
    "59": ("Combo 6 Latas 350ml", "Ambev", 18.60, "Baldinho c/ gelo (6x Original Lata)."),
    "60": ("Combo 6 Long Neck 330ml", "Fornecedor Bar / DRJ", 33.78, "Baldinho c/ gelo (6x Heineken Long Neck)."),
    "61": ("Combo 6 Long Neck 330ml", "Ambev", 31.20, "Baldinho c/ gelo (6x Budweiser Long Neck)."),
    "62": ("Garrafa Long Neck 275ml", "Fornecedor Bar", 4.80, "Drink pronto refrigerado."),
    "63": ("Copo 500ml (Dose Dupla 100ml)", "Fornecedor Bar / Hortifruti", 4.20, "Dosador padrão 100ml Velho Barreiro + limão + açúcar + gelo."),
    "64": ("Copo 500ml (Dose Dupla 100ml)", "Fornecedor Bar / Hortifruti", 5.40, "Dosador padrão 100ml Vodka Smirnoff + limão + açúcar + gelo."),
    "65": ("Copo 700ml (Dose Jack + Gelo + Energético)", "Fornecedor Bar", 12.80, "Dosador mecânico obrigatório p/ Jack Daniel's + gelo de coco/energético."),
    "66": ("Copo 700ml (Dose White Horse + Gelo + Energético)", "Fornecedor Bar", 8.90, "Dosador mecânico obrigatório p/ White Horse + gelo de coco/energético."),
    # Bebidas Sem Álcool (#67 a #91)
    "67": ("Garrafa Pet 500ml", "Distribuidora Bebidas", 1.10, "Alta margem bruta no balcão."),
    "68": ("Garrafa Pet 500ml", "Distribuidora Bebidas", 1.20, "Margem bruta de 73%."),
    "69": ("Lata 350ml", "SPAL (Coca-Cola) / Ambev", 2.65, "Giro de bar e drinks."),
    "70": ("Lata 350ml", "SPAL (Coca-Cola)", 2.59, "Giro contínuo no salão. Compra direta de fábrica."),
    "71": ("Lata 350ml", "SPAL (Coca-Cola)", 2.59, "Giro contínuo no salão."),
    "72": ("Lata 350ml", "Ambev", 2.45, "Refrigerante lata linha Ambev."),
    "73": ("Lata 350ml", "Ambev", 2.45, "Refrigerante lata zero linha Ambev."),
    "74": ("Lata 350ml", "SPAL (Coca-Cola)", 2.55, "Refrigerante lata linha Coca-Cola."),
    "75": ("Lata 350ml", "SPAL (Coca-Cola)", 2.55, "Refrigerante lata linha Coca-Cola."),
    "76": ("Lata 350ml", "SPAL (Coca-Cola)", 2.55, "Refrigerante lata linha Coca-Cola."),
    "77": ("Lata 350ml", "SPAL (Coca-Cola)", 2.55, "Refrigerante lata zero linha Coca-Cola."),
    "78": ("Garrafa Pet 600ml", "SPAL (Coca-Cola)", 4.10, "Linha 600ml geladeira salão."),
    "79": ("Garrafa Pet 600ml", "SPAL (Coca-Cola)", 4.10, "Linha 600ml geladeira salão."),
    "80": ("Garrafa Pet 600ml", "SPAL (Coca-Cola)", 4.05, "Linha 600ml geladeira salão."),
    "81": ("Garrafa Pet 2L", "SPAL (Coca-Cola)", 5.58, "Uso restrito a mesas, famílias e eventos."),
    "82": ("Garrafa Pet 2L", "SPAL (Coca-Cola)", 5.58, "Uso restrito a mesas, famílias e eventos."),
    "83": ("Garrafa Pet 2L", "Ambev", 5.10, "Garrafa 2L linha Ambev."),
    "84": ("Garrafa Pet 2L", "SPAL (Coca-Cola)", 5.50, "Garrafa 2L linha Coca-Cola."),
    "85": ("Garrafa Pet 2L", "SPAL (Coca-Cola)", 5.50, "Garrafa 2L linha Coca-Cola."),
    "86": ("Garrafa Pet 500ml", "Ambev", 3.60, "Bebida levemente gaseificada geladeira."),
    "87": ("Garrafa Pet 500ml", "Ambev", 3.60, "Bebida levemente gaseificada geladeira."),
    "88": ("Garrafa Pet 500ml", "Ambev / PepsiCo", 3.85, "Isotônico linha quadra/esporte Arena."),
    "89": ("Lata 473ml", "SPAL (Coca-Cola)", 5.90, "Energético lata grande alto giro."),
    "90": ("Lata 473ml", "SPAL (Coca-Cola)", 5.90, "Energético zero lata grande alto giro."),
    "91": ("Lata 250ml", "Distribuidora Bebidas", 6.40, "Energético premium controle de estoque unitário."),
}


def generate_aba_bebidas():
    header = [
        "Nº Cardápio",
        "Produto / Bebida",
        "Volume / Unidade",
        "Fornecedor Homologado",
        "Custo Compra Unitário (R$)",
        "Preço Venda Balcão (R$)",
        "CMV (%)",
        "Margem Contribuição Bruta (R$)",
        "Regra de Controle / Estoque",
    ]
    rows_tsv = [header]
    rows_csv = [header]

    all_bebidas = []
    for sec in ("sucos", "cervejas_drinks", "bebidas_sem_alcool"):
        for it in data.get(sec, []):
            all_bebidas.append((sec, it))

    current_row = 2
    summary = []

    for sec, item in all_bebidas:
        num_code = item.get("num", "")
        name = item.get("name", "")
        price_val = parse_price_float(item.get("price", "0"))
        vol, forn, cost_val, regra = BEBIDAS_META.get(
            num_code, ("Unidade", "Fornecedor Homologado", round(price_val * 0.42, 2), "Giro contínuo no salão.")
        )

        cmv_pct = (cost_val / price_val * 100.0) if price_val > 0 else 0.0
        margem_val = price_val - cost_val

        r = current_row
        # Na aba Bebidas:
        # E = Custo Compra Unitário (R$), F = Preço Venda Balcão (R$), G = CMV (%) (=E/F), H = Margem Bruta (=F-E)
        row_tsv = [
            f"'{num_code}",
            name,
            vol,
            forn,
            fmt_num_pt(cost_val, 2),
            fmt_num_pt(price_val, 2),
            f"=E{r}/F{r}",
            f"=F{r}-E{r}",
            regra,
        ]
        row_csv = [
            num_code,
            name,
            vol,
            forn,
            fmt_brl(cost_val, 2),
            fmt_brl(price_val, 2),
            f"{cmv_pct:.1f}%".replace(".", ","),
            fmt_brl(margem_val, 2),
            regra,
        ]
        rows_tsv.append(row_tsv)
        rows_csv.append(row_csv)
        current_row += 1

        summary.append({
            "num": num_code,
            "name": name,
            "custo": fmt_brl(cost_val, 2),
            "preco": fmt_brl(price_val, 2),
            "cmv": f"{cmv_pct:.1f}%".replace(".", ","),
            "margem": fmt_brl(margem_val, 2),
        })

    with open("aba_bebidas_google_sheets.tsv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerows(rows_tsv)

    with open("aba_bebidas_google_sheets.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";", lineterminator="\n")
        w.writerows(rows_csv)

    return summary


if __name__ == "__main__":
    s = generate_aba_bebidas()
    print(f"Geradas {len(s)} bebidas (#44 a #91) para a aba Bebidas:")
    for it in s[:10]:
        print(f"  #{it['num']} {it['name']:34s} | Custo: {it['custo']:8s} | Venda: {it['preco']:8s} | CMV: {it['cmv']:6s}")
    print(f"  ... e mais {len(s)-10} bebidas!")
