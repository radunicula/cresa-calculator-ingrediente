# 🍽️ Calculator Necesar Brut - Creșă

Aplicație web pentru calcularea ingredientelor necesare în bucătăriile de creșă, cu funcție de generare rapoarte PDF.

## 📋 Funcționalități

- ✅ Selectare preparat din listă predefinită
- ✅ Introducere număr copii cu scalare automată
- ✅ Calcul automat al cantităților pe bază de factor de scalare
- ✅ Afișare tabel cu ingrediente și cantități
- ✅ Generare raport PDF pentru justificare stocuri
- ✅ Istoric rapoarte generate
- ✅ Interfață intuitivă și ușor de utilizat

## 🚀 Deployment pe Streamlit Cloud

### Pasul 1: Pregătire Repository GitHub

1. Creează un repository nou pe GitHub (ex: `cresa-calculator-ingrediente`)
2. Încarcă următoarele fișiere:
   - `app.py` (aplicația principală)
   - `recipes.json` (baza de date cu rețete)
   - `requirements.txt` (dependențe Python)
   - `README.md` (acest fișier)

### Pasul 2: Deploy pe Streamlit Cloud

1. Accesează [share.streamlit.io](https://share.streamlit.io)
2. Conectează-te cu contul GitHub
3. Click pe "New app"
4. Selectează:
   - Repository: `cresa-calculator-ingrediente`
   - Branch: `main`
   - Main file path: `app.py`
5. Click pe "Deploy!"

### Pasul 3: Configurare Avansată (Opțional)

Pentru a asigura funcționarea fonturilor românești în PDF:

1. În Streamlit Cloud, accesează setările aplicației
2. Adaugă în fișierul `packages.txt`:
   ```
   fonts-dejavu-core
   ```

## 📱 Utilizare

1. **Selectează preparatul** din meniul lateral
2. **Introdu numărul de copii** pentru care gătești
3. **Alege data raportului**
4. Click pe **"Calculează"** pentru a vedea ingredientele
5. Click pe **"Descarcă Raport PDF"** pentru a genera raportul

## 🔧 Personalizare Rețete

Pentru a adăuga sau modifica rețete, editează fișierul `recipes.json`:

```json
{
  "nume": "Nume Preparat",
  "categorie": "Categorie",
  "portii_baza": 10,
  "timp_preparare": 30,
  "descriere": "Descriere preparat",
  "ingrediente": [
    {
      "nume": "Ingredient 1",
      "cantitate": 100,
      "unitate": "g"
    }
  ]
}
```

### Structura Rețetă

- **nume**: Numele preparatului (string)
- **categorie**: Supe / Garnituri / Preparate Principale / Desert / Salate
- **portii_baza**: Numărul de porții pentru cantitățile de bază (int)
- **timp_preparare**: Timpul de preparare în minute (int)
- **descriere**: Descriere scurtă a preparatului (string)
- **ingrediente**: Array de ingrediente
  - **nume**: Numele ingredientului
  - **cantitate**: Cantitatea pentru porțiile de bază
  - **unitate**: g / ml / buc

## 📊 Funcția de Calcul

Aplicația folosește un factor de scalare simplu:

```
Factor = Număr_Copii / Porții_Bază
Cantitate_Calculată = Cantitate_Bază × Factor
```

## 🛠️ Tehnologii Utilizate

- **Streamlit** - Framework pentru interfața web
- **Pandas** - Manipulare date tabelare
- **FPDF2** - Generare documente PDF
- **Python 3.8+** - Limbaj de programare

## 📄 Structura Proiectului

```
cresa-calculator-ingrediente/
│
├── app.py                  # Aplicația principală Streamlit
├── recipes.json            # Baza de date cu rețete
├── requirements.txt        # Dependențe Python
├── README.md              # Documentație
└── .gitignore             # Fișiere ignorate de Git
```

## 🔐 Securitate și Date

- Toate datele sunt procesate local în sesiunea utilizatorului
- Nu se stochează informații personale
- PDF-urile sunt generate temporar și nu sunt salvate pe server

## 🐛 Troubleshooting

### Fonturile românești nu apar corect în PDF
- Verifică că ai adăugat `fonts-dejavu-core` în `packages.txt`
- Redeploy aplicația după modificare

### Aplicația nu pornește
- Verifică că toate fișierele sunt în repository
- Asigură-te că `requirements.txt` conține toate dependențele
- Verifică logs-urile în Streamlit Cloud

### Rețetele nu se încarcă
- Validează sintaxa JSON în `recipes.json`
- Folosește un validator JSON online pentru verificare

## 📞 Suport

Pentru probleme sau sugestii:
1. Deschide un Issue pe GitHub
2. Contactează dezvoltatorul

## 📜 Licență

Acest proiect este open-source și disponibil pentru utilizare educațională și comercială.

## 🎯 Viitoare Îmbunătățiri

- [ ] Export Excel pentru rapoarte lunare
- [ ] Autentificare utilizatori
- [ ] Salvare rețete favorite
- [ ] Import/Export rețete
- [ ] Calcul costuri per preparat
- [ ] Planificare meniu săptămânal
- [ ] Notificări pentru ingrediente sub stoc

---

**Versiune:** 1.0  
**Ultima actualizare:** Februarie 2025  
**Dezvoltat pentru:** Creșe și grădinițe din România
