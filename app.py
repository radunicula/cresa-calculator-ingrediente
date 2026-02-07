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

# Funcție pentru încărcarea rețetelor
@st.cache_data
def load_recipes():
    """Încarcă rețetele din fișierul JSON"""
    with open('recipes.json', 'r', encoding='utf-8') as f:
        return json.load(f)

# Funcție pentru calcularea cantităților
def calculate_quantities(recipe, num_children):
    """
    Calculează cantitățile pentru numărul de copii specificat
    
    Args:
        recipe: Dicționar cu datele rețetei
        num_children: Număr de copii
    
    Returns:
        DataFrame cu ingredientele calculate
    """
    base_portions = recipe['portii_baza']
    scale_factor = num_children / base_portions
    
    ingredients_data = []
    for ingredient in recipe['ingrediente']:
        calculated_qty = ingredient['cantitate'] * scale_factor
        ingredients_data.append({
            'Ingredient': ingredient['nume'],
            'Cantitate (g/ml)': round(calculated_qty, 2),
            'Unitate': ingredient['unitate']
        })
    
    return pd.DataFrame(ingredients_data)

# Funcție pentru generarea PDF
def generate_pdf(recipe_name, df, num_children, date_str):
    """
    Generează un raport PDF cu ingredientele calculate
    
    Args:
        recipe_name: Numele preparatului
        df: DataFrame cu ingredientele
        num_children: Număr de copii
        date_str: Data raportului
    
    Returns:
        Calea către fișierul PDF generat
    """
    pdf = FPDF()
    pdf.add_page()
    
    # Setare font UTF-8 (pentru diacritice românești)
    pdf.add_font('DejaVu', '', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', uni=True)
    pdf.add_font('DejaVu', 'B', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', uni=True)
    
    # Header
    pdf.set_font('DejaVu', 'B', 16)
    pdf.cell(0, 10, 'RAPORT NECESAR BRUT', 0, 1, 'C')
    
    pdf.set_font('DejaVu', '', 12)
    pdf.cell(0, 10, f'Data: {date_str}', 0, 1, 'C')
    pdf.ln(5)
    
    # Informații preparate
    pdf.set_font('DejaVu', 'B', 14)
    pdf.cell(0, 10, f'Preparat: {recipe_name}', 0, 1)
    pdf.set_font('DejaVu', '', 12)
    pdf.cell(0, 10, f'Număr copii: {num_children}', 0, 1)
    pdf.ln(5)
    
    # Tabel ingrediente
    pdf.set_font('DejaVu', 'B', 12)
    pdf.cell(100, 10, 'Ingredient', 1, 0, 'C')
    pdf.cell(50, 10, 'Cantitate', 1, 0, 'C')
    pdf.cell(30, 10, 'Unitate', 1, 1, 'C')
    
    pdf.set_font('DejaVu', '', 11)
    for index, row in df.iterrows():
        pdf.cell(100, 10, row['Ingredient'], 1, 0)
        pdf.cell(50, 10, str(row['Cantitate (g/ml)']), 1, 0, 'C')
        pdf.cell(30, 10, row['Unitate'], 1, 1, 'C')
    
    # Footer
    pdf.ln(10)
    pdf.set_font('DejaVu', 'I', 10)
    pdf.cell(0, 10, 'Document generat automat - Calculator Necesar Brut Creșă', 0, 1, 'C')
    
    # Salvare PDF
    pdf_filename = f'raport_{recipe_name.replace(" ", "_")}_{date_str.replace("/", "-")}.pdf'
    pdf_path = os.path.join('/tmp', pdf_filename)
    pdf.output(pdf_path)
    
    return pdf_path, pdf_filename

# Funcție pentru afișarea raportului în istoric
def add_to_history(recipe_name, num_children, date_str):
    """Adaugă un raport în istoricul sesiunii"""
    if 'history' not in st.session_state:
        st.session_state.history = []
    
    st.session_state.history.append({
        'data': date_str,
        'preparat': recipe_name,
        'copii': num_children
    })

# Interfață principală
def main():
    # Titlu aplicație
    st.title("🍽️ Calculator Necesar Brut - Creșă")
    st.markdown("---")
    
    # Încărcare rețete
    try:
        recipes_data = load_recipes()
    except FileNotFoundError:
        st.error("❌ Fișierul recipes.json nu a fost găsit!")
        st.stop()
    except json.JSONDecodeError:
        st.error("❌ Eroare la citirea fișierului recipes.json!")
        st.stop()
    
    # Sidebar pentru controale
    with st.sidebar:
        st.header("⚙️ Setări")
        
        # Selectare preparat
        recipe_names = [recipe['nume'] for recipe in recipes_data['retete']]
        selected_recipe_name = st.selectbox(
            "Selectează preparatul:",
            recipe_names,
            index=0
        )
        
        # Input număr copii
        num_children = st.number_input(
            "Număr de copii:",
            min_value=1,
            max_value=200,
            value=20,
            step=1,
            help="Introdu numărul de copii pentru care gătești"
        )
        
        # Data raportului
        report_date = st.date_input(
            "Data raportului:",
            value=datetime.now()
        )
        
        st.markdown("---")
        
        # Buton calcul
        calculate_btn = st.button("📊 Calculează", type="primary", use_container_width=True)
    
    # Găsire rețetă selectată
    selected_recipe = next(
        (recipe for recipe in recipes_data['retete'] if recipe['nume'] == selected_recipe_name),
        None
    )
    
    if selected_recipe is None:
        st.error("Rețeta selectată nu a fost găsită!")
        st.stop()
    
    # Container principal
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader(f"📋 {selected_recipe_name}")
        
        if selected_recipe.get('descriere'):
            st.info(selected_recipe['descriere'])
        
        # Calculare și afișare
        if calculate_btn or 'last_calculation' in st.session_state:
            if calculate_btn:
                st.session_state.last_calculation = {
                    'recipe': selected_recipe,
                    'num_children': num_children,
                    'date': report_date
                }
            
            calc_data = st.session_state.last_calculation
            df = calculate_quantities(calc_data['recipe'], calc_data['num_children'])
            
            # Afișare tabel
            st.markdown("### 📊 Ingrediente necesare")
            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True,
                column_config={
                    "Ingredient": st.column_config.TextColumn("Ingredient", width="medium"),
                    "Cantitate (g/ml)": st.column_config.NumberColumn(
                        "Cantitate (g/ml)",
                        format="%.2f",
                        width="small"
                    ),
                    "Unitate": st.column_config.TextColumn("Unitate", width="small")
                }
            )
            
            # Statistici
            st.markdown("### 📈 Statistici")
            stats_col1, stats_col2, stats_col3 = st.columns(3)
            
            with stats_col1:
                st.metric("Total ingrediente", len(df))
            
            with stats_col2:
                total_weight = df['Cantitate (g/ml)'].sum()
                st.metric("Greutate totală", f"{total_weight:.2f} g")
            
            with stats_col3:
                st.metric("Copii", calc_data['num_children'])
            
            # Generare PDF
            st.markdown("---")
            date_str = calc_data['date'].strftime("%d/%m/%Y")
            
            if st.button("📥 Descarcă Raport PDF", type="secondary", use_container_width=True):
                with st.spinner("Se generează PDF-ul..."):
                    pdf_path, pdf_filename = generate_pdf(
                        selected_recipe_name,
                        df,
                        calc_data['num_children'],
                        date_str
                    )
                    
                    # Oferă download
                    with open(pdf_path, "rb") as pdf_file:
                        st.download_button(
                            label="💾 Salvează PDF",
                            data=pdf_file,
                            file_name=pdf_filename,
                            mime="application/pdf",
                            use_container_width=True
                        )
                    
                    # Adaugă în istoric
                    add_to_history(selected_recipe_name, calc_data['num_children'], date_str)
                    
                    st.success("✅ PDF generat cu succes!")
    
    with col2:
        st.subheader("📚 Informații Rețetă")
        
        st.markdown(f"""
        **Porții de bază:** {selected_recipe['portii_baza']}  
        **Categorie:** {selected_recipe.get('categorie', 'N/A')}  
        **Timp preparare:** {selected_recipe.get('timp_preparare', 'N/A')} min
        """)
        
        # Afișare istoric
        if 'history' in st.session_state and st.session_state.history:
            st.markdown("---")
            st.subheader("📜 Istoric Recent")
            
            for entry in reversed(st.session_state.history[-5:]):
                with st.expander(f"{entry['data']} - {entry['preparat']}"):
                    st.write(f"**Copii:** {entry['copii']}")
    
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
