import base64
import json
import os

def encode_image(path):
    if not os.path.exists(path):
        return ""
    with open(path, "rb") as f:
        return "data:image/png;base64," + base64.b64encode(f.read()).decode("ascii")

data = {
    "meta": {
        "brand_main": "ARENA",
        "brand_accent": "JUVENAL",
        "tagline": "Gastronomia & Esporte",
        "delivery": "(00) 9 0000-0000",
        "instagram": "@seuinstagram",
        "wifi": "Wi-Fi Clientes",
        "payments": "Pix / Cartões",
        "footer_front_right": "Consulte nossos atendentes sobre alterações nos pratos",
        "footer_back_right": "Consulte nossos atendentes sobre disponibilidade de marcas e produtos",
        "lunch_title": "Almoço",
        "lunch_subtitle": "(Segunda a Sábado das 11:20 às 14:00)",
        "crepe_title": "Crepe Suíço",
        "crepe_subtitle": "Salgados R$ 12,00  |  Doces R$ 14,00",
        "connectivity_title": "Conectividade & Atendimento",
        "connectivity_subtitle": "(Conecte-se à nossa rede e siga nossas redes sociais)"
    },
    "settings": {
        "preset": "A3",
        "width_mm": 420,
        "height_mm": 297,
        "bleed_mm": 3,
        "show_crop_marks": True,
        "show_logo": True,
        "show_qr_wifi": True,
        "theme": "arena-white",
        "font_scale": 1.08,
        "line_gap": 7,
        "accent_color": "#ffffff",
        "price_color": "#ffffff",
        "bg_primary": "#081526",
        "bg_card": "#0e2038"
    },
    "assets": {
        "logo": encode_image("assets/logo_arena_juvenal.png"),
        "wordmark": encode_image("assets/wordmark_arena_juvenal.png"),
        "qr_wifi": encode_image("assets/qrcode_wifi.png")
    },
    "adicionais": [
        {"name": "Cebola", "price": "R$ 2,50"},
        {"name": "Presunto", "price": "R$ 4,00"},
        {"name": "Bacon", "price": "R$ 5,00"},
        {"name": "Cheddar", "price": "R$ 5,00"},
        {"name": "Salsicha", "price": "R$ 2,50"},
        {"name": "Mussarela", "price": "R$ 4,00"},
        {"name": "Calabresa", "price": "R$ 5,00"},
        {"name": "Hambúrguer 160gr", "price": "R$ 6,00"},
        {"name": "Ovo", "price": "R$ 2,50"},
        {"name": "Frango Desfiado", "price": "R$ 4,00"},
        {"name": "Catupiry", "price": "R$ 5,00"},
        {"name": "Bacon e Cheddar", "price": "R$ 10,00"},
        {"name": "Alcatra em Tiras", "price": "R$ 15,00"}
    ],
    "porcoes": [
        {"num": "01", "name": "Aipim 400g", "price": "R$ 40,00", "desc": ""},
        {"num": "02", "name": "Anel de Cebola 400g", "price": "R$ 30,00", "desc": ""},
        {"num": "03", "name": "Alcatra Pequena 500gr", "price": "R$ 89,00", "desc": "500g alcatra + 500g fritas"},
        {"num": "04", "name": "Alcatra Grande 1kg", "price": "R$ 149,00", "desc": "1kg alcatra + 1kg fritas"},
        {"num": "05", "name": "Batata Frita 500g", "price": "R$ 35,00", "desc": ""},
        {"num": "06", "name": "Batata Frita 1kg", "price": "R$ 50,00", "desc": ""},
        {"num": "07", "name": "Calabresa Acebolada 400g", "price": "R$ 40,00", "desc": ""},
        {"num": "08", "name": "Frango a Passarinho 500g", "price": "R$ 55,00", "desc": ""},
        {"num": "09", "name": "Frango a Passarinho 1kg", "price": "R$ 80,00", "desc": ""},
        {"num": "10", "name": "Mista de Frango", "price": "R$ 60,00", "desc": "500g frango + 200g calabresa + 200g batata"},
        {"num": "11", "name": "Nuggets 500gr", "price": "R$ 30,00", "desc": ""},
        {"num": "12", "name": "Tilápia 500g", "price": "R$ 45,00", "desc": ""},
        {"num": "13", "name": "Tilápia 1kg", "price": "R$ 75,00", "desc": ""}
    ],
    "dog_salsicha": [
        {"num": "14", "name": "Dog Duplo", "price": "R$ 20,00", "desc": "Pão, 2 salsicha, alface, batata palha, maionese e ketchup"},
        {"num": "15", "name": "Dog Frango", "price": "R$ 24,00", "desc": "Pão, 2 salsicha, frango, alface, batata palha, maionese e ketchup"},
        {"num": "16", "name": "Dog Bacon", "price": "R$ 25,00", "desc": "Pão, 2 salsicha, bacon, alface, batata palha, maionese e ketchup"},
        {"num": "17", "name": "Dog Calabresa", "price": "R$ 25,00", "desc": "Pão, 2 salsicha, calabresa, alface, batata palha, maionese e ketchup"},
        {"num": "18", "name": "Dog Calabresa c/ Bacon", "price": "R$ 28,00", "desc": "Pão, 2 salsicha, calabresa, bacon, alface, batata palha, maionese e ketchup"},
        {"num": "19", "name": "Dog Frango c/ Calabresa", "price": "R$ 28,00", "desc": "Pão, 2 salsicha, frango, calabresa, alface, batata palha, maionese e ketchup"},
        {"num": "20", "name": "Dog Frango c/ Bacon", "price": "R$ 28,00", "desc": "Pão, 2 salsicha, frango, bacon, alface, batata palha, maionese e ketchup"},
        {"num": "21", "name": "Dog Completão", "price": "R$ 37,00", "desc": "Pão, 2 salsicha, ovo, bacon, calabresa, frango, alface, batata palha, maionese e ketchup"},
        {"num": "22", "name": "Dog Alcatra Acebolado", "price": "R$ 35,00", "desc": "Pão, 2 salsicha, alcatra, cebola, alface, batata palha, maionese e ketchup"}
    ],
    "xdog_hamburguer": [
        {"num": "23", "name": "X Dog Burguer", "price": "R$ 22,00", "desc": "Pão, hambúrguer artesanal 160gr, presunto, mussarela, alface, maionese e ketchup"},
        {"num": "24", "name": "X Dog Salada", "price": "R$ 24,00", "desc": "Pão, hambúrguer artesanal 160gr, presunto, mussarela, tomate, alface, maionese e ketchup"},
        {"num": "25", "name": "X Dog Egg", "price": "R$ 27,00", "desc": "Pão, hambúrguer artesanal 160gr, ovo, presunto, mussarela, alface, maionese e ketchup"},
        {"num": "26", "name": "X Dog Frango", "price": "R$ 28,00", "desc": "Pão, hambúrguer artesanal 160gr, frango desfiado, presunto, mussarela, alface, maionese e ketchup"},
        {"num": "27", "name": "X Dog Bacon", "price": "R$ 28,00", "desc": "Pão, hambúrguer artesanal 160gr, bacon, presunto, mussarela, alface, maionese e ketchup"},
        {"num": "28", "name": "X Dog Calabresa", "price": "R$ 28,00", "desc": "Pão, hambúrguer artesanal 160gr, calabresa, presunto, mussarela, alface, maionese e ketchup"},
        {"num": "29", "name": "X Dog Frango c/ Calabresa", "price": "R$ 28,00", "desc": "Pão, hambúrguer artesanal 160gr, frango, calabresa, presunto, mussarela, alface, maionese e ketchup"},
        {"num": "30", "name": "X Dog Frango c/ Bacon", "price": "R$ 28,00", "desc": "Pão, hambúrguer artesanal 160gr, frango, bacon, presunto, mussarela, alface, maionese e ketchup"},
        {"num": "31", "name": "X Dog Alcatra Acebolado", "price": "R$ 33,00", "desc": "Pão, hambúrguer artesanal 160gr, alcatra, cebola, presunto, mussarela, alface, maionese e ketchup"},
        {"num": "32", "name": "X Dog Bacon c/ Calabresa", "price": "R$ 33,00", "desc": "Pão, hambúrguer artesanal 160gr, bacon, calabresa, presunto, mussarela, alface, maionese e ketchup"},
        {"num": "33", "name": "X Dog Tudo", "price": "R$ 40,00", "desc": "Pão, hambúrguer artesanal 160gr, ovo, bacon, calabresa, frango, presunto, mussarela, alface, maionese e ketchup"}
    ],
    "almoco": [
        {"name": "Buffet Livre", "price": "R$ 32,00"},
        {"name": "Marmita P", "price": "R$ 18,00"},
        {"name": "Marmita M", "price": "R$ 22,00"},
        {"name": "Marmita G", "price": "R$ 25,00"}
    ],
    "crepes": [
        {"num": "34", "name": "Crepe Frango c/ Catupiry", "price": "R$ 12,00", "desc": ""},
        {"num": "35", "name": "Crepe Queijo", "price": "R$ 12,00", "desc": ""},
        {"num": "36", "name": "Crepe Presunto e Queijo", "price": "R$ 12,00", "desc": ""},
        {"num": "37", "name": "Crepe Pizza", "price": "R$ 12,00", "desc": "Presunto, queijo e orégano"},
        {"num": "38", "name": "Crepe Charge", "price": "R$ 14,00", "desc": ""},
        {"num": "39", "name": "Crepe Chocolate Preto", "price": "R$ 14,00", "desc": ""},
        {"num": "40", "name": "Crepe Chocolate Branco", "price": "R$ 14,00", "desc": ""},
        {"num": "41", "name": "Crepe Dois Amores", "price": "R$ 14,00", "desc": "Chocolate preto e branco"},
        {"num": "42", "name": "Crepe Prestígio", "price": "R$ 14,00", "desc": ""}
    ],
    "sucos": [
        {"num": "43", "name": "Suco Copo 400ml c/ Água", "price": "R$ 10,00", "desc": ""},
        {"num": "44", "name": "Suco Copo 400ml c/ Leite", "price": "R$ 12,00", "desc": ""},
        {"num": "45", "name": "Suco Jarra 2L c/ Água", "price": "R$ 24,00", "desc": ""},
        {"num": "46", "name": "Suco Jarra 2L c/ Leite", "price": "R$ 30,00", "desc": ""}
    ],
    "polpas": [
        "Abacaxi",
        "Abacaxi c/ Hortelã",
        "Acerola",
        "Acerola c/ Laranja",
        "Laranja",
        "Limão",
        "Manga",
        "Maracujá",
        "Morango",
        "Uva"
    ],
    "cervejas_drinks": [
        {"num": "47", "name": "Chopp de Vinho 500ml", "price": "R$ 14,00", "desc": ""},
        {"num": "48", "name": "Cerveja Brahma Lata", "price": "R$ 6,00", "desc": ""},
        {"num": "49", "name": "Cerveja Skol Lata", "price": "R$ 6,00", "desc": ""},
        {"num": "50", "name": "Cerveja Amstel Lata", "price": "R$ 6,00", "desc": ""},
        {"num": "51", "name": "Cerveja Original Lata", "price": "R$ 6,50", "desc": ""},
        {"num": "52", "name": "Cerveja Heineken Long Neck", "price": "R$ 12,00", "desc": ""},
        {"num": "53", "name": "Cerveja Budweiser Long Neck", "price": "R$ 12,00", "desc": ""},
        {"num": "54", "name": "Heineken Long Neck Zero", "price": "R$ 13,00", "desc": ""},
        {"num": "55", "name": "Baldinho 6 Latas Brahma", "price": "R$ 35,00", "desc": ""},
        {"num": "56", "name": "Baldinho 6 Latas Skol", "price": "R$ 35,00", "desc": ""},
        {"num": "57", "name": "Baldinho 6 Latas Amstel", "price": "R$ 35,00", "desc": ""},
        {"num": "58", "name": "Baldinho 6 Latas Original", "price": "R$ 38,00", "desc": ""},
        {"num": "59", "name": "Baldinho 6 Heineken Long Neck", "price": "R$ 67,00", "desc": ""},
        {"num": "60", "name": "Baldinho 6 Budweiser Long Neck", "price": "R$ 67,00", "desc": ""},
        {"num": "61", "name": "Ice Smirnoff", "price": "R$ 10,00", "desc": ""},
        {"num": "62", "name": "Caipirinha Velho Barreiro 500ml", "price": "R$ 15,00", "desc": ""},
        {"num": "63", "name": "Caipirinha Vodka 500ml", "price": "R$ 17,00", "desc": ""},
        {"num": "64", "name": "Copão Whisky Jack Daniel's c/ Gelo", "price": "R$ 35,00", "desc": ""},
        {"num": "65", "name": "Copão Whisky White Horse c/ Gelo", "price": "R$ 30,00", "desc": ""}
    ],
    "bebidas_sem_alcool": [
        {"num": "66", "name": "Água sem Gás 500ml", "price": "R$ 4,00", "desc": ""},
        {"num": "67", "name": "Água com Gás 500ml", "price": "R$ 4,50", "desc": ""},
        {"num": "68", "name": "Água Tônica 350ml", "price": "R$ 6,00", "desc": ""},
        {"num": "69", "name": "Coca-Cola Lata", "price": "R$ 6,00", "desc": ""},
        {"num": "70", "name": "Coca-Cola Zero Lata", "price": "R$ 6,00", "desc": ""},
        {"num": "71", "name": "Guaraná Antárctica Lata", "price": "R$ 6,00", "desc": ""},
        {"num": "72", "name": "Guaraná Zero Lata", "price": "R$ 6,00", "desc": ""},
        {"num": "73", "name": "Fanta Laranja Lata", "price": "R$ 6,00", "desc": ""},
        {"num": "74", "name": "Fanta Uva Lata", "price": "R$ 6,00", "desc": ""},
        {"num": "75", "name": "Sprite Lata", "price": "R$ 6,00", "desc": ""},
        {"num": "76", "name": "Sprite Zero Lata", "price": "R$ 6,00", "desc": ""},
        {"num": "77", "name": "Coca-Cola 600ml", "price": "R$ 8,50", "desc": ""},
        {"num": "78", "name": "Coca-Cola Zero 600ml", "price": "R$ 8,50", "desc": ""},
        {"num": "79", "name": "Fanta Laranja 600ml", "price": "R$ 8,50", "desc": ""},
        {"num": "80", "name": "Coca-Cola 2L", "price": "R$ 15,00", "desc": ""},
        {"num": "81", "name": "Coca-Cola Zero 2L", "price": "R$ 15,00", "desc": ""},
        {"num": "82", "name": "Guaraná Antárctica 2L", "price": "R$ 12,00", "desc": ""},
        {"num": "83", "name": "Fanta Laranja 2L", "price": "R$ 15,00", "desc": ""},
        {"num": "84", "name": "Sprite 2L", "price": "R$ 15,00", "desc": ""},
        {"num": "85", "name": "H2OH! Limão 500ml", "price": "R$ 8,00", "desc": ""},
        {"num": "86", "name": "H2OH! Limoneto 500ml", "price": "R$ 8,00", "desc": ""},
        {"num": "87", "name": "Gatorade Sabores", "price": "R$ 8,00", "desc": ""},
        {"num": "88", "name": "Monster Energy 473ml", "price": "R$ 12,00", "desc": ""},
        {"num": "89", "name": "Monster Energy Zero 473ml", "price": "R$ 12,00", "desc": ""},
        {"num": "90", "name": "Red Bull 250ml", "price": "R$ 13,00", "desc": ""}
    ]
}

with open("cardapio_data.json", "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

print("cardapio_data.json created successfully!")
