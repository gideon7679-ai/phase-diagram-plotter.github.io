import streamlit as st
import numpy as np
import matplotlib.pyplot as plt

# Konfigurasi Halaman
st.set_page_config(page_title="Phase Diagram Plotter", layout="centered")
st.title("🌡️ Simulasi Diagram Fasa Larutan")
st.write("Visualisasi pergeseran titik didih, titik beku, dan tekanan uap pelarut air akibat penambahan zat terlarut.")

# --- 1. PANEL INPUT (SIDEBAR) ---
st.sidebar.header("⚙️ Parameter Larutan")

solute_type = st.sidebar.selectbox(
    "Jenis Zat Terlarut",
    ["Non-Elektrolit (Contoh: Glukosa, Urea)", "Elektrolit Biner (Contoh: NaCl)", "Elektrolit Terner (Contoh: CaCl₂)"]
)

# Menentukan faktor van 't Hoff (i)
if "Non-Elektrolit" in solute_type:
    i = 1.0
elif "Biner" in solute_type:
    i = 2.0
else:
    i = 3.0

molality = st.sidebar.slider("Molalitas Larutan (m)", min_value=0.0, max_value=5.0, value=1.5, step=0.1)

# --- 2. PERHITUNGAN SIFAT KOLIGATIF (PELARUT: AIR) ---
Kb_air = 0.52  # °C/m
Kf_air = 1.86  # °C/m

delta_Tb = molality * Kb_air * i
delta_Tf = molality * Kf_air * i

Tb_larutan = 100.0 + delta_Tb
Tf_larutan = 0.0 - delta_Tf

# Tampilkan Metrik Hasil
col1, col2, col3 = st.columns(3)
col1.metric("Faktor van 't Hoff (i)", f"{i}")
col2.metric("Titik Beku Baru", f"{Tf_larutan:.2f} °C", f"-{delta_Tf:.2f} °C", delta_color="inverse")
col3.metric("Titik Didih Baru", f"{Tb_larutan:.2f} °C", f"+{delta_Tb:.2f} °C")

# --- 3. VISUALISASI DIAGRAM FASA (MATPLOTLIB) ---
fig, ax = plt.subplots(figsize=(8, 5))

# Titik Tripel Air (0.01 °C, 0.006 atm) & Titik Normal (1 atm)
T_triple, P_triple = 0.01, 0.006
P_atm = 1.0

# Kurva Pelarut Murni (Air) - Garis Tegas
# Garis Padat-Gas (Sublimasi)
T_sub = np.linspace(-20, T_triple, 50)
P_sub = P_triple * np.exp(0.08 * (T_sub - T_triple))

# Garis Padat-Cair (Membeku)
T_fus_pure = np.linspace(T_triple, -0.5, 50)
P_fus_pure = np.linspace(P_triple, 1.4, 50)

# Garis Cair-Gas (Menguap)
T_vap_pure = np.linspace(T_triple, 115, 100)
P_vap_pure = P_triple * np.exp((np.log(P_atm / P_triple) / (100.0 - T_triple)) * (T_vap_pure - T_triple))

ax.plot(T_sub, P_sub, 'b-', linewidth=2, label='Air Murni (Pelarut)')
ax.plot(T_fus_pure, P_fus_pure, 'b-', linewidth=2)
ax.plot(T_vap_pure, P_vap_pure, 'b-', linewidth=2)

# Kurva Larutan (Jika molalitas > 0) - Garis Putus-putus Merah
if molality > 0:
    # Penurunan titik tripel dan pergeseran kurva cair-gas & padat-cair
    T_triple_sol = T_triple - (delta_Tf * 0.8)
    P_triple_sol = P_triple * (1 - 0.03 * molality * i)
    
    T_fus_sol = np.linspace(T_triple_sol, Tf_larutan - 0.5, 50)
    P_fus_sol = np.linspace(P_triple_sol, 1.4, 50)
    
    T_vap_sol = np.linspace(T_triple_sol, 115, 100)
    P_vap_sol = P_triple_sol * np.exp((np.log(P_atm / P_triple_sol) / (Tb_larutan - T_triple_sol)) * (T_vap_sol - T_triple_sol))
    
    ax.plot(T_fus_sol, P_fus_sol, 'r--', linewidth=2, label='Larutan')
    ax.plot(T_vap_sol, P_vap_sol, 'r--', linewidth=2)

# Garis Referensi Tekanan 1 atm
ax.axhline(y=1.0, color='gray', linestyle=':', alpha=0.7)
ax.text(-18, 1.03, 'Tekanan Normal (1 atm)', color='gray', fontsize=9)

# Titik Didih & Beku pada 1 atm
ax.plot([0, 100], [1, 1], 'bo', markersize=5)
if molality > 0:
    ax.plot([Tf_larutan, Tb_larutan], [1, 1], 'ro', markersize=6)

# Label Fasa & Formatting Grafik
ax.text(-12, 0.7, 'PADAT\n(Es)', fontsize=10, fontweight='bold', color='#333')
ax.text(40, 0.8, 'CAIR\n(Air)', fontsize=10, fontweight='bold', color='#333')
ax.text(50, 0.2, 'GAS\n(Uap)', fontsize=10, fontweight='bold', color='#333')

ax.set_xlim(-20, 115)
ax.set_ylim(0, 1.35)
ax.set_xlabel('Suhu (°C)', fontsize=11)
ax.set_ylabel('Tekanan (atm)', fontsize=11)
ax.set_title('Diagram Fasa P vs T: Pelarut Murni vs Larutan', fontsize=12, fontweight='bold')
ax.legend(loc='upper left')
ax.grid(True, linestyle='--', alpha=0.4)

st.pyplot(fig)
