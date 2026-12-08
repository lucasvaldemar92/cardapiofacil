import csv

HEADER = [
    "Nº Cardápio",
    "Tamanho Marmita",
    "Capacidade (ml)",
    "Embalagem (Custo R$)",
    "Peso Meta Total (g)",
    "Meta Proteína Crua (g)",
    "Custo com Sassami (R$)",
    "Custo com Moída (R$)",
    "Custo com Bife Bovino (R$)",
    "Preço Sugerido Mínimo (R$)",
]

ROWS = [
    ["ALM-01", "Buffet Livre", "Livre (Salão)", "1,20", "700", "200", "6,22", "7,80", "9,50", "32,00"],
    ["ALM-02", "Prato Feito", "Prato Salão", "1,20", "600", "150", "5,40", "6,22", "7,50", "25,00"],
    ["ALM-03", "Marmita P", "500", "0,44", "450", "110", "3,76", "5,18", "6,23", "18,00"],
    ["ALM-04", "Marmita M", "750", "0,41", "650", "160", "5,12", "7,19", "8,72", "22,00"],
    ["ALM-05", "Marmita G", "1100", "0,50", "850", "220", "6,64", "9,48", "11,58", "25,00"],
]

with open("aba_simulador_marmitas.tsv", "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f, delimiter="\t", lineterminator="\n")
    w.writerow(HEADER)
    w.writerows(ROWS)

print("Gerado aba_simulador_marmitas.tsv com coluna Nº Cardápio!")
