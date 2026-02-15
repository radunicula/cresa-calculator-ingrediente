import streamlit as st
import pandas as pd
import json
from datetime import datetime
from fpdf import FPDF
import os

# Configurare pagină
st.set_page_config(
    page_title="Calculator Necesar Brut Creșă",
    page_icon="🍽️",
    layout="wide"
)

# Funcție pentru încărcarea datelor
@st.cache_data
def load_data():
    """Încarcă rețetele și meniul saptamanal"""
    with open('recipes.json', 'r', encoding='utf-8') as f:
        recipes_data = json.load(f)
    
    recipes = recipes_data
    menu = None

    # Încercăm să încărcăm meniul extern
    try:
        if os.path.exists('menu_saptamanal.json'):
            with open('menu_saptamanal.json', 'r', encoding='utf-8') as f:
                menu = json.load(f)
    except Exception:
        pass

    # Dacă nu avem meniu extern, folosim cel din recipes.json
    if not menu and 'meniu_saptamanal' in recipes_data:
        raw_menu = recipes_data['meniu_saptamanal']
        
        # Mapări pentru a aduce meniul la formatul așteptat de aplicație
        day_map = {
            "luni": "Luni", "marti": "Marti", "miercuri": "Miercuri", 
            "joi": "Joi", "vineri": "Vineri"
        }
        
        slot_map = {
            "mic_dejun": "Mic dejun",
            "gustare_1": "Gustare 1",
            "pranz_ciorba": "Pranz",
            "pranz_fel_principal": "Pranz",
            "gustare_2": "Gustare 2"
        }
        
        normalized_menu = {"zile": {}}
        
        # Creăm un index al rețetelor pentru căutare rapidă după ID
        recipes_by_id = {r['id']: r['nume'] for r in recipes_data['retete']}
        
        for raw_day, day_name in day_map.items():
            if raw_day in raw_menu:
                normalized_menu["zile"][day_name] = {
                    "Mic dejun": [], "Gustare 1": [], "Pranz": [], "Gustare 2": []
                }
                
                for raw_slot, slot_data in raw_menu[raw_day].items():
                    app_slot = slot_map.get(raw_slot)
                    if app_slot:
                        # Adăugăm rețeta principală
                        rid1 = slot_data.get('retetaId')
                        if rid1 in recipes_by_id:
                            normalized_menu["zile"][day_name][app_slot].append(recipes_by_id[rid1])
                        
                        # Adăugăm rețeta secundară dacă există (ex: mămăligă)
                        rid2 = slot_data.get('retetaId2')
                        if rid2 in recipes_by_id:
                            normalized_menu["zile"][day_name][app_slot].append(recipes_by_id[rid2])
        
        menu = normalized_menu
        
    return recipes, menu

# Funcție pentru conversie unități
def convert_units(df):
    """
    Convertește cantitățile mari la kg/L și formatează afișarea
    
    Args:
        df: DataFrame cu ingrediente
    
    Returns:
        DataFrame cu unități convertite
    """
    for idx, row in df.iterrows():
        qty = row['Cantitate']
        unit = row['Unitate']
        
        # Convert g to kg if > 1000
        if unit == 'g' and qty > 1000:
            df.at[idx, 'Cantitate'] = round(qty / 1000, 2)
            df.at[idx, 'Unitate'] = 'kg'
        
        # Convert ml to L if > 1000
        elif unit == 'ml' and qty > 1000:
            df.at[idx, 'Cantitate'] = round(qty / 1000, 2)
            df.at[idx, 'Unitate'] = 'L'
    
    return df

# Funcție pentru calcularea cantităților din mai multe rețete
def calculate_aggregated_quantities(selected_recipes_data, num_children):
    """
    Calculează cantitățile agregate pentru mai multe rețete
    
    Args:
        selected_recipes_data: Listă de tuple (nume_preparat, rețetă)
        num_children: Număr de copii
    
    Returns:
        DataFrame cu ingredientele calculate și agregate
    """
    aggregated_ingredients = {}
    
    for recipe_name, recipe in selected_recipes_data:
        if not recipe:
            continue
            
        # Default to 1 portion if portii_baza is missing
        base_portions = recipe.get('portii_baza', 1)
        scale_factor = num_children / base_portions
        
        for ingredient in recipe['ingrediente']:
            key = (ingredient['nume'], ingredient['unitate'])
            qty = ingredient['cantitate'] * scale_factor
            
            if key in aggregated_ingredients:
                aggregated_ingredients[key] += qty
            else:
                aggregated_ingredients[key] = qty
    
    ingredients_data = []
    for (name, unit), qty in aggregated_ingredients.items():
        ingredients_data.append({
            'Ingredient': name,
            'Cantitate': round(qty, 2),
            'Unitate': unit
        })
    
    df = pd.DataFrame(ingredients_data)
    
    # Apply unit conversion
    if not df.empty:
        df = convert_units(df)
    
    return df

# Funcție pentru generarea PDF
def generate_pdf(selected_meals, df, num_children, date_str):
    """
    Generează un raport PDF conform formatului solicitat
    
    Args:
        selected_meals: Dicționar cu {nume_masa: nume_preparat}
        df: DataFrame cu ingredientele agregate
        num_children: Număr de copii
        date_str: Data raportului
    
    Returns:
        Calea către fișierul PDF generat
    """
    pdf = FPDF()
    pdf.add_page()
    
    # Încercare de încărcare fonturi DejaVu pentru diacritice
    try:
        font_paths = [
            '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',
            '/System/Library/Fonts/Supplemental/DejaVuSans.ttf',
            'C:\\Windows\\Fonts\\DejaVuSans.ttf',
        ]
        
        font_path = None
        for path in font_paths:
            if os.path.exists(path):
                font_path = path
                break
        
        if font_path:
            font_dir = os.path.dirname(font_path)
            pdf.add_font('DejaVu', '', os.path.join(font_dir, 'DejaVuSans.ttf'), uni=True)
            pdf.add_font('DejaVu', 'B', os.path.join(font_dir, 'DejaVuSans-Bold.ttf'), uni=True)
            use_custom_font = True
        else:
            use_custom_font = False
    except Exception:
        use_custom_font = False
    
    def safe_text(text):
        if use_custom_font: return text
        replacements = {'ă':'a','Ă':'A','â':'a','Â':'A','î':'i','Î':'I','ș':'s','Ș':'S','ț':'t','Ț':'T'}
        for old, new in replacements.items(): text = text.replace(old, new)
        return text

    # Layout conform imaginii
    if use_custom_font: pdf.set_font('DejaVu', '', 10)
    else: pdf.set_font('Arial', '', 10)
    
    # Header Stânga
    pdf.text(10, 15, safe_text('SCOALA GIMNAZIALA NR. 1 SIBIU'))
    
    # Titlu Dreapta
    pdf.text(10, 25, safe_text('LISTA ZILNICA DE ALIMENTE NR. __________ DIN __________'))
    pdf.text(90, 30, safe_text('CANTINA SCOALA GIMNAZIALA NR. 1 SIBIU'))
    
    pdf.ln(25)
    
    # Tabel Ingrediente
    if use_custom_font: pdf.set_font('DejaVu', 'B', 10)
    else: pdf.set_font('Arial', 'B', 10)
    
    # Header Tabel cu fundal gri (simulat)
    pdf.set_fill_color(200, 200, 200)
    pdf.cell(100, 8, safe_text('DENUMIRE'), 1, 0, 'C', fill=True)
    pdf.cell(30, 8, safe_text('U.M.'), 1, 0, 'C', fill=True)
    pdf.cell(60, 8, safe_text('CANTITATE ELIBERATA'), 1, 1, 'C', fill=True)
    
    if use_custom_font: pdf.set_font('DejaVu', '', 10)
    else: pdf.set_font('Arial', '', 10)
    
    # Rânduri tabel (minim 20 rânduri pentru a arăta ca în imagine)
    rows_to_show = max(len(df), 20)
    for i in range(rows_to_show):
        if i < len(df):
            row = df.iloc[i]
            pdf.cell(100, 7, safe_text(row['Ingredient']), 1, 0)
            pdf.cell(30, 7, safe_text(row['Unitate']), 1, 0, 'C')
            pdf.cell(60, 7, str(row['Cantitate']), 1, 1, 'C')
        else:
            pdf.cell(100, 7, '', 1, 0)
            pdf.cell(30, 7, '', 1, 0)
            pdf.cell(60, 7, '', 1, 1)

    pdf.ln(10)
    
    # Secțiune MENIU
    if use_custom_font: pdf.set_font('DejaVu', 'B', 11)
    else: pdf.set_font('Arial', 'B', 11)
    pdf.cell(0, 10, safe_text('MENIU'), 0, 1)
    
    if use_custom_font: pdf.set_font('DejaVu', '', 10)
    else: pdf.set_font('Arial', '', 10)
    
    meal_times = {
        "Mic dejun": "ora 8:30",
        "Gustare 1": "ora 10:00",
        "Pranz": "ora 12:00",
        "Gustare 2": "ora 15:30"
    }
    
    for meal, time in meal_times.items():
        items = selected_meals.get(meal, [])
        item_text = ", ".join(items) if items else "---"
        pdf.cell(0, 7, safe_text(f"{meal}: {time} - {item_text}"), 0, 1)
        pdf.ln(2)

    # Salvare PDF
    pdf_filename = f'lista_alimente_{date_str.replace("/", "-")}.pdf'
    pdf_path = os.path.join('/tmp', pdf_filename)
    pdf.output(pdf_path)
    
    return pdf_path, pdf_filename

# Funcție pentru afișarea raportului în istoric
def add_to_history(selected_meals, num_children, date_str):
    """Adaugă un raport în istoricul sesiunii"""
    if 'history' not in st.session_state:
        st.session_state.history = []
    
    meals_summary = []
    for meal, items in selected_meals.items():
        if items:
            meals_summary.append(f"{meal}: {', '.join(items)}")
            
    st.session_state.history.append({
        'data': date_str,
        'preparate': " | ".join(meals_summary),
        'copii': num_children
    })

# Interfață principală
def main():
    # Titlu aplicație
    st.title("🍽️ Calculator Necesar Brut - Creșă")
    st.markdown("---")
    
    # Încărcare date
    try:
        recipes_data, menu_data = load_data()
    except Exception as e:
        st.error(f"❌ Eroare la încărcarea datelor: {str(e)}")
        st.stop()
    
    # Sidebar pentru controale
    with st.sidebar:
        st.header("⚙️ Setări")
        
        # Opțiune încărcare automată meniu
        if menu_data:
            st.subheader("📅 Încărcare Meniu")
            zile_disponibile = list(menu_data['zile'].keys())
            zi_selectata = st.selectbox("Selectează ziua din meniu:", ["Manual"] + zile_disponibile)
            
            if zi_selectata != "Manual":
                # Pre-populare selecții
                menu_zi = menu_data['zile'][zi_selectata]
                default_selections = menu_zi
            else:
                default_selections = {}
        else:
            zi_selectata = "Manual"
            default_selections = {}

        st.markdown("---")
        st.header("🍱 Selecție Preparate")
        
        # Mapping sloturi către categorii permise
        slot_categories = {
            "Mic dejun": ["Mic_de_jun"],
            "Gustare 1": ["Gustare_1"],
            "Pranz": ["Pranz_Ciorba", "Pranz_Fel_Principal"],
            "Gustare 2": ["Gustare_2"]
        }
        
        selected_meals = {}
        meal_slots = [
            ("Mic dejun", "Mic Dejun (08:30)"),
            ("Gustare 1", "Gustare (10:00)"),
            ("Pranz", "Prânz (12:00)"),
            ("Gustare 2", "Gustare la plecare (15:30)")
        ]
        
        for key, label in meal_slots:
            defaults = default_selections.get(key, [])
            allowed_cats = slot_categories.get(key, [])
            
            # Filtrăm rețetele disponibile pentru acest slot
            filtered_recipe_names = sorted([
                r['nume'] for r in recipes_data['retete'] 
                if r.get('categorie') in allowed_cats
            ])
            
            # Fallback pentru selecțiile default care ar putea să nu fie în filtrarea curentă 
            # (ex: dacă baza de date s-a schimbat dar meniul nu)
            valid_defaults = [d for d in defaults if d in filtered_recipe_names]
            
            selected_meals[key] = st.multiselect(f"{label}:", filtered_recipe_names, default=valid_defaults)
        
        st.markdown("---")
        
        # Input număr copii
        num_children = st.number_input(
            "Număr de copii:",
            min_value=1,
            max_value=200,
            value=25,
            step=1
        )
        
        # Data raportului
        report_date = st.date_input(
            "Data raportului:",
            value=datetime.now()
        )
        
        st.markdown("---")
        
        # Buton calcul
        calculate_btn = st.button("📊 Calculează Necesar", type="secondary", use_container_width=True)
    
    # Tab-uri principale
    calc_tab, edit_tab = st.tabs(["📊 Calculator Necesar", "📝 Editor Meniu"])
    
    with calc_tab:
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.subheader("📋 Meniu Selectat")
            
            has_selection = any(len(v) > 0 for v in selected_meals.values())
            
            if not has_selection:
                st.warning("Te rog selectează cel puțin un preparat din meniul lateral sau încarcă o zi din meniul oficial.")
            
            # Colectare date rețete selectate
            selected_recipes_data = []
            for meal_name, items in selected_meals.items():
                if items:
                    st.write(f"**{meal_name}**:")
                    for item in items:
                        recipe = next((r for r in recipes_data['retete'] if r['nume'] == item), None)
                        selected_recipes_data.append((item, recipe))
                        st.write(f"- {item}")
            
            # Calculare și afișare
            if calculate_btn or ('last_calculation' in st.session_state and has_selection):
                if calculate_btn:
                    st.session_state.last_calculation = {
                        'selected_meals': selected_meals,
                        'selected_recipes_data': selected_recipes_data,
                        'num_children': num_children,
                        'date': report_date
                    }
                
                calc_data = st.session_state.last_calculation
                
                # Afișare tabel separat pentru fiecare preparat
                st.markdown("### 📊 Ingrediente necesare per preparat")
                
                for recipe_name, recipe in calc_data['selected_recipes_data']:
                    if recipe:
                        df_individual = calculate_aggregated_quantities([(recipe_name, recipe)], calc_data['num_children'])
                        if not df_individual.empty:
                            st.markdown(f"**🍲 {recipe_name}**")
                            st.dataframe(
                                df_individual,
                                use_container_width=True,
                                hide_index=True,
                                key=f"df_{recipe_name}_{datetime.now().timestamp()}"
                            )
                
                # Calculare agregată pentru PDF
                df = calculate_aggregated_quantities(calc_data['selected_recipes_data'], calc_data['num_children'])
                
                if not df.empty:
                    # Generare PDF
                    st.markdown("---")
                    date_str = calc_data['date'].strftime("%d/%m/%Y")
                    
                    # Generate PDF automatically
                    pdf_path, pdf_filename = generate_pdf(
                        calc_data['selected_meals'],
                        df,
                        calc_data['num_children'],
                        date_str
                    )
                    
                    # Offer download directly
                    with open(pdf_path, "rb") as pdf_file:
                        st.download_button(
                            label="📥 Descarcă Raport PDF",
                            data=pdf_file,
                            file_name=pdf_filename,
                            mime="application/pdf",
                            type="secondary",
                            use_container_width=True
                        )
                    
                    # Add to history
                    add_to_history(calc_data['selected_meals'], calc_data['num_children'], date_str)
                    st.success("✅ PDF generat conform formatului oficial!")
        
        with col2:
            # Afișare istoric
            if 'history' in st.session_state and st.session_state.history:
                st.subheader("📜 Istoric Recent")
                for entry in reversed(st.session_state.history[-5:]):
                    with st.expander(f"{entry['data']}"):
                        st.write(f"**Preparate:** {entry['preparate']}")
                        st.write(f"**Copii:** {entry['copii']}")
    
    with edit_tab:
        st.subheader("📝 Editare Meniu Săptămânal")
        st.info("Folosește dropdown-urile de mai jos pentru a configura meniul oficial.")
        
        if menu_data:
            # Editare perioadă
            perioada = st.text_input("Perioada meniului:", value=menu_data.get('perioada', ""))
            
            # Mapping sloturi către categorii permise (reuse logic)
            slot_categories = {
                "Mic dejun": ["Mic_de_jun"],
                "Gustare 1": ["Gustare_1"],
                "Pranz": ["Pranz_Ciorba", "Pranz_Fel_Principal"],
                "Gustare 2": ["Gustare_2"]
            }
            
            recipe_names_by_cat = {}
            for cat_list in slot_categories.values():
                for cat in cat_list:
                    if cat not in recipe_names_by_cat:
                        recipe_names_by_cat[cat] = sorted([
                            r['nume'] for r in recipes_data['retete'] if r.get('categorie') == cat
                        ])

            new_zile = {}
            
            # Form pentru fiecare zi
            zile_saptamana = ["Luni", "Marti", "Miercuri", "Joi", "Vineri"]
            for zi in zile_saptamana:
                with st.expander(f"📅 {zi}"):
                    zi_data = menu_data['zile'].get(zi, {})
                    new_zi_data = {}
                    
                    for slot_key, slot_label in [
                        ("Mic dejun", "Mic Dejun"),
                        ("Gustare 1", "Gustare 1"),
                        ("Pranz", "Prânz"),
                        ("Gustare 2", "Gustare 2")
                    ]:
                        allowed_cats = slot_categories[slot_key]
                        options = []
                        for cat in allowed_cats:
                            options.extend(recipe_names_by_cat.get(cat, []))
                        options = sorted(list(set(options)))
                        
                        current_vals = zi_data.get(slot_key, [])
                        # Validăm valorile actuale împotriva opțiunilor disponibile
                        valid_current = [v for v in current_vals if v in options]
                        
                        new_zi_data[slot_key] = st.multiselect(
                            f"{slot_label} ({zi}):",
                            options,
                            default=valid_current,
                            key=f"edit_{zi}_{slot_key}"
                        )
                    new_zile[zi] = new_zi_data
            
            if st.button("💾 Salvează Meniu", type="secondary", use_container_width=True):
                try:
                    updated_menu = {
                        "perioada": perioada,
                        "zile": new_zile
                    }
                    with open('menu_saptamanal.json', 'w', encoding='utf-8') as f:
                        json.dump(updated_menu, f, indent=2, ensure_ascii=False)
                    st.success("✅ Meniu salvat cu succes!")
                    st.cache_data.clear() # Clear cache to reload new data
                    st.rerun() # Refresh to update calculator UI
                except Exception as e:
                    st.error(f"❌ Eroare la salvare: {str(e)}")
        else:
            st.warning("Fișierul menu_saptamanal.json nu a fost găsit.")
    
    # Footer
    st.markdown("---")
    st.markdown(
        """
        <div style='text-align: center; color: gray; font-size: 0.9em;'>
        Calculator Necesar Brut Creșă v1.0 | Dezvoltat pentru gestionarea eficientă a alimentației
        </div>
        """,
        unsafe_allow_html=True
    )

if __name__ == "__main__":
    main()
