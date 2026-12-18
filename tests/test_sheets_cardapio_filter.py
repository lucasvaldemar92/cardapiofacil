import unittest
import sheets_driver


class TestCardapioColumnFilter(unittest.TestCase):
    def test_find_cardapio_header_dynamic_and_missing(self):
        rows = [
            ["Título Geral"],
            ["Nº Cardápio", "Item / Prato", "Preço Venda (R$)", "  cardápio  "],
            ["01", "Aipim", "R$ 40,00", "Sim"],
        ]
        h_idx, col_idx = sheets_driver.find_cardapio_header(rows)
        self.assertEqual(h_idx, 1)
        self.assertEqual(col_idx, 3)

        with self.assertRaises(ValueError):
            sheets_driver.find_cardapio_header([["Nº", "Item", "Preço"], ["1", "Teste", "10"]])

    def test_is_item_ativo_no_cardapio(self):
        self.assertTrue(sheets_driver.is_item_ativo_no_cardapio("Sim"))
        self.assertTrue(sheets_driver.is_item_ativo_no_cardapio("  SIM "))
        self.assertFalse(sheets_driver.is_item_ativo_no_cardapio("Não"))
        self.assertFalse(sheets_driver.is_item_ativo_no_cardapio("nao"))
        self.assertFalse(sheets_driver.is_item_ativo_no_cardapio(""))
        self.assertFalse(sheets_driver.is_item_ativo_no_cardapio(None))

    def test_lanches_filters_nao_and_attaches_ingredients_only_to_active(self):
        rows = [
            [
                "Nº Cardápio", "Item / Prato", "Ingrediente / Insumo Operacional",
                "Unidade", "Qtd", "Custo Base", "Custo", "Preço Venda (R$)",
                "CMV", "Margem", "Preço Sugerido iFood (R$)", "Cardápio",
            ],
            ["25", "X DOG SALADA", "Pão Brioche", "un", "1", "3", "3", "", "", "", "", "Sim"],
            ["", "", "Hambúrguer Patinho 160g", "g", "160", "22", "3,5", "", "", "", "", ""],
            ["", "", "Tomate", "g", "30", "8", "0,24", "", "", "", "", ""],
            ["25", "TOTAL: X DOG SALADA", "Soma Direta", "-", "200", "", "7", "R$ 24,00", "29%", "15", "R$ 29,90", ""],
            # Item bloqueado (exclusivo iFood -> Não)
            ["26", "X DOG IFOOD ONLY", "Pão Brioche", "un", "1", "3", "3", "", "", "", "", "Não"],
            ["", "", "Bacon", "g", "50", "30", "1,5", "", "", "", "", ""],
            ["26", "TOTAL: X DOG IFOOD ONLY", "Soma Direta", "-", "200", "", "8", "R$ 30,00", "26%", "20", "R$ 36,90", ""],
            # Item fora de ordem numérica para testar ordenação crescente
            ["15", "DOG DUPLO", "Pão de Hot Dog", "un", "1", "3", "3", "", "", "", "", "sim"],
            ["", "", "Alface", "g", "20", "12", "0,24", "", "", "", "", ""],
            ["15", "TOTAL: DOG DUPLO", "Soma Direta", "-", "170", "", "5", "R$ 20,00", "25%", "12", "R$ 23,90", ""],
        ]

        items = sheets_driver.parse_filtered_tab_rows(rows, include_ingredients=True)
        self.assertEqual(len(items), 2)
        # Ordenado por Nº Cardápio crescente: 15 antes de 25
        self.assertEqual(items[0]["num"], "15")
        self.assertEqual(items[0]["name"], "DOG DUPLO")
        self.assertEqual(items[0]["price"], "R$ 20,00")  # Preço balcão, nunca iFood
        self.assertEqual(items[0]["desc"], "Pão, alface")

        self.assertEqual(items[1]["num"], "25")
        self.assertEqual(items[1]["name"], "X DOG SALADA")
        self.assertEqual(items[1]["price"], "R$ 24,00")
        self.assertIn("hambúrguer artesanal 160gr", items[1]["desc"])
        self.assertNotIn("bacon", items[1]["desc"])

    def test_bebidas_ignores_arrow_subrows_and_nao_and_uses_balcao_price(self):
        rows = [
            [
                "Nº Cardápio", "Produto / Bebida", "Volume", "Fornecedor",
                "Custo", "Preço Venda Balcão (R$)", "CMV", "Margem",
                "Regra", "Preço Sugerido iFood (R$)", "Cardápio",
            ],
            ["45", "Suco Copo 400ml c/ Leite", "400ml", "SOS", "3,26", "R$ 12,00", "27%", "7", "", "R$ 13,90", "Sim"],
            ["", "   ↳ Polpa de Fruta 100g", "100g", "SOS", "1,55", "R$ 99,00", "", "", "", "", ""],
            ["", "   ↳ Leite Integral", "250ml", "Lat", "1,13", "", "", "", "", "", ""],
            ["44", "Suco Copo 400ml c/ Água", "400ml", "SOS", "2,15", "R$ 10,00", "21%", "6", "", "R$ 11,90", "Sim"],
            ["46", "Suco Teste Pausado", "400ml", "SOS", "2,15", "R$ 15,00", "21%", "6", "", "R$ 18,90", "Nao"],
        ]

        items = sheets_driver.parse_filtered_tab_rows(rows, include_ingredients=False)
        self.assertEqual(len(items), 2)
        self.assertEqual([i["num"] for i in items], ["44", "45"])
        self.assertEqual(items[0]["price"], "R$ 10,00")
        self.assertEqual(items[1]["price"], "R$ 12,00")
        for it in items:
            self.assertFalse(it["name"].startswith("↳"))

    def test_crepes_ignores_ficha_tecnica_mae_block(self):
        rows = [
            [
                "Nº Cardápio", "Item / Prato", "Ingrediente / Insumo Operacional",
                "Unidade", "Qtd", "Custo Base", "Custo", "Preço Venda (R$)",
                "CMV", "Margem", "Preço Sugerido iFood (R$)", "Cardápio",
            ],
            ["35", "CREPE QUEIJO (DUPLO)", "Massa Base", "g", "110", "6", "0,70", "", "", "", "", "Sim"],
            ["", "", "↳ Queijo Mussarela", "g", "50", "35", "1,75", "", "", "", "", ""],
            ["35", "TOTAL: CREPE QUEIJO (DUPLO)", "Soma Direta", "-", "160", "", "2,45", "R$ 12,00", "20%", "8", "R$ 14,90", ""],
            ["", "FICHA TÉCNICA MÃE - MASSA BASE", "", "", "", "", "", "", "", "", "", ""],
            ["1", "Leite Integral Líquido", "500 ml", "ml", "500", "4,50", "2,25", "39,1%", "", "", "", "Sim"],
        ]

        items = sheets_driver.parse_filtered_tab_rows(
            rows, include_ingredients=False, stop_on_ficha_mae=True
        )
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["name"], "CREPE QUEIJO (DUPLO)")
        self.assertEqual(items[0]["price"], "R$ 12,00")

    def test_adicionais_and_combos_sync_removes_disabled_items(self):
        current_data = {
            "adicionais": [
                {"name": "Ovo", "price": "R$ 2,50"},
                {"name": "Cebola", "price": "R$ 2,50"},
            ],
            "combos": [
                {"num": "93", "name": "COMBO X-BURGUER", "price": "R$ 34,00", "desc": "X-BURGUER + BATATA 150G"},
                {"num": "94", "name": "COMBO ANTIGO", "price": "R$ 50,00", "desc": "REMOVIDO"},
            ],
            "porcoes": [],
            "dog_salsicha": [],
            "xdog_hamburguer": [],
            "crepes": [],
            "sucos": [],
            "cervejas_drinks": [],
            "bebidas_sem_alcool": [],
            "almoco": [],
            "polpas": [],
            "meta": {},
        }

        tabs_rows = {
            "Adicionais": [
                ["Categoria", "Adicional", "Porção", "Custo", "Preço Balcão (R$)", "CMV", "Margem", "Preço Sugerido iFood (R$)", "Obs", "Cardápio"],
                ["Lanches", "Ovo", "1 un", "0,65", "R$ 3,00", "21%", "2,05", "R$ 3,90", "", "Sim"],
                ["Lanches", "Cebola", "30g", "0,30", "R$ 2,50", "12%", "1,95", "R$ 3,90", "", "Não"],
                ["MÉDIA OPERACIONAL", "Consolidado", "2 itens", "0,48", "R$ 2,75", "16%", "2,00", "R$ 3,90", "", ""],
            ],
            "Combos": [
                ["Nº Cardápio", "Código", "Nome do Combo & Composição", "Custo", "CMV", "Margem", "Preço Venda Combo Balcão (R$)", "Preço Sugerido iFood (R$)", "Cardápio"],
                ["93", "CMB-01", "COMBO X-BURGUER (X-Burguer + Batata 150g + Refri Lata)", "14,74", "43%", "15,90", "R$ 35,00", "R$ 41,90", "Sim"],
                ["94", "CMB-02", "COMBO ANTIGO", "20,00", "40%", "25,00", "R$ 50,00", "R$ 59,90", "Não"],
            ],
        }

        updated, stats = sheets_driver.sync_from_tabs_dict(tabs_rows, current_data)

        # Adicionais: apenas Ovo (preço atualizado para R$ 3,00); Cebola removida e Média ignorada
        self.assertEqual(len(updated["adicionais"]), 1)
        self.assertEqual(updated["adicionais"][0]["name"], "Ovo")
        self.assertEqual(updated["adicionais"][0]["price"], "R$ 3,00")

        # Combos: apenas COMBO X-BURGUER (preço balcão R$ 35,00); COMBO ANTIGO removido
        self.assertEqual(len(updated["combos"]), 1)
        self.assertEqual(updated["combos"][0]["name"], "COMBO X-BURGUER")
        self.assertEqual(updated["combos"][0]["price"], "R$ 35,00")

        self.assertEqual(stats["updated_count"], 2)
        self.assertEqual(stats["removed_count"], 2)

    def test_split_combo_name_and_desc_handles_mid_parens_and_long_plus(self):
        n1, d1 = sheets_driver._split_combo_name_and_desc(
            "COMBO 4 X-DOG (B0 Burguer ou B1 Salada à Escolha) + Guaraná 2L"
        )
        self.assertEqual(n1, "COMBO 4 X-DOG")
        self.assertEqual(d1, "B0 Burguer ou B1 Salada à Escolha + Guaraná 2L")

        n2, d2 = sheets_driver._split_combo_name_and_desc(
            "COMBO GALERA PÓS-JOGO (Batata 500g + Calabresa 500g + Tilápia 500g)"
        )
        self.assertEqual(n2, "COMBO GALERA PÓS-JOGO")
        self.assertEqual(d2, "Batata 500g + Calabresa 500g + Tilápia 500g")

        n3, d3 = sheets_driver._split_combo_name_and_desc(
            "COMBO 4 DOGS PRENSADOS CONTÊINER + GUARANÁ 2L"
        )
        self.assertEqual(n3, "COMBO 4 DOGS PRENSADOS CONTÊINER")
        self.assertEqual(d3, "+ GUARANÁ 2L")

    def test_porcoes_mista_auto_builds_description_from_ficha_tecnica(self):
        rows = [
            [
                "Nº Cardápio", "Item / Prato", "Ingrediente / Insumo Operacional",
                "Unidade", "Qtd Aferida (Balança)", "Custo Base", "Custo",
                "Preço Venda (R$)", "Cardápio",
            ],
            ["12", "MISTA DE TILAPIA", "Batata Pré-Frita 9mm (McCain)", "g", "500", "9", "4,50", "", "Sim"],
            ["", "", "Linguiça Calabresa Defumada Fatiada", "g", "500", "22,60", "11,30", "", ""],
            ["", "", "Cebola Pera Fatiada na Chapa", "g", "100", "4,50", "0,45", "", ""],
            ["", "", "Filé de Tilápia Corte V Empanado", "g", "500", "28,00", "14,00", "", ""],
            ["", "", "Óleo de Algodão Fritura (Batata + Tilápia)", "un", "1", "1,35", "1,35", "", ""],
            ["", "", "Embalagens / Travessas Térmicas / Descartáveis", "un", "1", "1,35", "1,35", "", ""],
            ["12", "TOTAL: MISTA DE TILAPIA", "Soma Direta Insumos + Embalagens", "-", "1.600", "", "36,05", "R$ 129,00", ""],
            ["13", "TILÁPIA 500G", "Filé de Tilápia Corte V Empanado", "g", "500", "28,00", "14,00", "", "Sim"],
            ["13", "TOTAL: TILÁPIA 500G", "Soma Direta", "-", "500", "", "16,80", "R$ 45,00", ""],
        ]

        items = sheets_driver.parse_filtered_tab_rows(
            rows, include_ingredients=False, split_combo_desc=True, include_mista_composition=True
        )
        self.assertEqual(len(items), 2)
        self.assertEqual(items[0]["name"], "MISTA DE TILAPIA")
        self.assertEqual(items[0]["desc"], "500g tilápia + 500g batata + 500g calabresa acebolada")
        self.assertEqual(items[1]["name"], "TILÁPIA 500G")
        self.assertEqual(items[1]["desc"], "")

    def test_sync_preserves_order_and_manual_edits_including_descriptions(self):
        current_data = {
            "adicionais": [],
            "porcoes": [],
            "combos": [
                # Ordem invertida de propósito em relação à planilha + descrições editadas/limpas + group
                {"num": "01", "name": "COMBO X-SALADA", "price": "R$ 35,00", "desc": "Minha descrição customizada", "group": "indiv"},
                {"num": "02", "name": "COMBO X-BURGUER", "price": "R$ 34,00", "desc": "", "group": "indiv"},
                {"num": "03", "name": "COMBO DUO X-BACON", "price": "R$ 65,00", "desc": "Descrição Duo editada", "group": "duo"},
            ],
            "dog_salsicha": [],
            "xdog_hamburguer": [],
            "crepes": [],
            "sucos": [],
            "cervejas_drinks": [],
            "bebidas_sem_alcool": [],
            "almoco": [],
            "polpas": [],
            "meta": {
                "combos_title": "Combos Especiais",
                "combos_duo_title": "Combo Casal",
            },
        }

        tabs_rows = {
            "Combos": [
                ["Nº Cardápio", "Código", "Nome do Combo & Composição", "Custo", "CMV", "Margem", "Preço Venda Combo Balcão (R$)", "Preço Sugerido iFood (R$)", "Cardápio"],
                ["1", "CMB-01", "COMBO X-BURGUER (X-Burguer + Batata 150g + Refri Lata)", "14,74", "43%", "15,90", "R$ 36,00", "R$ 41,90", "Sim"],
                ["2", "CMB-02", "COMBO DUO X-BACON (2 X-Bacon + 2 Batatas + 600ml)", "25,00", "40%", "35,00", "R$ 68,00", "R$ 75,00", "Sim"],
                ["3", "CMB-03", "COMBO X-SALADA (X-Salada + Batata 100g + Coca Lata)", "15,00", "42%", "16,00", "R$ 37,00", "R$ 42,00", "Sim"],
                ["4", "CMB-04", "COMBO NOVO DA PLANILHA (Lanche + Refri)", "16,00", "40%", "18,00", "R$ 40,00", "R$ 45,00", "Sim"],
            ],
        }

        updated, stats = sheets_driver.sync_from_tabs_dict(tabs_rows, current_data)

        # Ordem dos 3 itens existentes preservada, novo item no final
        self.assertEqual(
            [c["name"] for c in updated["combos"]],
            ["COMBO X-SALADA", "COMBO X-BURGUER", "COMBO DUO X-BACON", "COMBO NOVO DA PLANILHA"],
        )
        # Preços atualizados
        self.assertEqual(updated["combos"][0]["price"], "R$ 37,00")
        self.assertEqual(updated["combos"][1]["price"], "R$ 36,00")
        self.assertEqual(updated["combos"][2]["price"], "R$ 68,00")
        self.assertEqual(updated["combos"][3]["price"], "R$ 40,00")
        # Descrições e grupos editados preservados (inclusive descrição vazia!)
        self.assertEqual(updated["combos"][0]["desc"], "Minha descrição customizada")
        self.assertEqual(updated["combos"][1]["desc"], "")
        self.assertEqual(updated["combos"][2]["desc"], "Descrição Duo editada")
        self.assertEqual(updated["combos"][2]["group"], "duo")
        # Novo item recebe descrição da planilha
        self.assertEqual(updated["combos"][3]["desc"], "Lanche + Refri")
        # Títulos em meta preservados
        self.assertEqual(updated["meta"]["combos_title"], "Combos Especiais")
        self.assertEqual(updated["meta"]["combos_duo_title"], "Combo Casal")
        self.assertEqual(stats["updated_count"], 3)
        self.assertEqual(stats["added_count"], 1)

    def test_csv_sync_preserves_order_and_descriptions(self):
        current_data = {
            "adicionais": [],
            "porcoes": [
                {"num": "01", "name": "Aipim 400g", "price": "R$ 40,00", "desc": "Aipim especial da casa"},
                {"num": "02", "name": "Batata Frita 500g", "price": "R$ 35,00", "desc": ""},
            ],
            "combos": [],
            "dog_salsicha": [],
            "xdog_hamburguer": [],
            "crepes": [],
            "sucos": [],
            "cervejas_drinks": [],
            "bebidas_sem_alcool": [],
            "almoco": [],
            "polpas": [],
            "meta": {},
        }
        csv_text = (
            "Categoria;Numero;Nome;Preco;Descricao\n"
            "Porções;01;Batata Frita 500g;R$ 38,00;Batata palito da planilha\n"
            "Porções;02;Aipim 400g;R$ 42,00;Outra descricao\n"
            "Porções;03;Polenta 400g;R$ 32,00;Crocante\n"
        )
        updated, _ = sheets_driver.parse_csv_to_data(csv_text, current_data)

        self.assertEqual(
            [p["name"] for p in updated["porcoes"]],
            ["Aipim 400g", "Batata Frita 500g", "Polenta 400g"],
        )
        self.assertEqual(updated["porcoes"][0]["price"], "R$ 42,00")
        self.assertEqual(updated["porcoes"][0]["desc"], "Aipim especial da casa")
        self.assertEqual(updated["porcoes"][1]["price"], "R$ 38,00")
        self.assertEqual(updated["porcoes"][1]["desc"], "")
        self.assertEqual(updated["porcoes"][2]["desc"], "Crocante")


if __name__ == "__main__":
    unittest.main()
