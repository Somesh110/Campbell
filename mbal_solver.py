import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy.stats import linregress

def load_and_calculate_terms(filepath):
    df = pd.read_csv(filepath)
    
    # Initial Conditions
    P_i = df['Pressure_psia'].iloc[0]
    B_oi = df['Bo_rb_STB'].iloc[0]
    R_si = df['Rs_scf_STB'].iloc[0]
    B_gi = df['Bg_rb_scf'].iloc[0]
    
    # Rock & Fluid Properties
    cw = 3.0e-6   # Water compressibility (psi^-1)
    cf = 4.0e-6   # Formation compressibility (psi^-1)
    Swi = 0.25    # Initial water saturation
    
    # Conversions
    df['Np_STB'] = df['Np_MMSTB'] * 1e6
    df['Delta_P'] = P_i - df['Pressure_psia']
    
    # Core MBAL Terms
    df['F'] = df['Np_STB'] * (df['Bo_rb_STB'] + (df['Rp_scf_STB'] - df['Rs_scf_STB']) * df['Bg_rb_scf'])
    df['Eo'] = (df['Bo_rb_STB'] - B_oi) + (R_si - df['Rs_scf_STB']) * df['Bg_rb_scf']
    df['Eg'] = B_oi * ((df['Bg_rb_scf'] / B_gi) - 1)
    df['Efw'] = ((cw * Swi + cf) / (1 - Swi)) * df['Delta_P']
    
    df_clean = df.replace([np.inf, -np.inf], np.nan).dropna(subset=['Eo', 'Eg'])
    df_clean = df_clean[df_clean['Eo'] > 0]
    
    return df_clean, B_oi

def analyze_and_plot(df, B_oi):
    # --- 1. HAVLENA-ODEH CALCULATIONS ---
    y_HO = df['F'] / df['Eo']
    x_HO = df['Eg'] / df['Eo']
    slope, intercept, r_value, _, _ = linregress(x_HO, y_HO)
    
    N_STB = intercept
    N_MMSTB = N_STB / 1e6
    m = slope / N_STB
    
    # --- 2. EXPANSION CALCULATIONS ---
    # Total expansion (Et) for Campbell
    df['Et'] = df['Eo'] + (m * df['Eg']) + (B_oi * df['Efw'])
    
    # --- 3. DIAGNOSTIC PLOT ARRAYS ---
    # Campbell Plot (F/Et vs F)
    y_campbell = df['F'] / df['Et']
    x_campbell = df['F']

    # --- 4. AUTOMATED DIAGNOSTIC LOGIC ---
    # Campbell Classification (Linear Slope)
    camp_slope, _, _, _, _ = linregress(x_campbell, y_campbell)
    if camp_slope < 1e-8:
        camp_diag = "Volumetric Expansion"
    elif 1e-8 <= camp_slope < 5e-8:
        camp_diag = "Weak Water Drive"
    elif 5e-8 <= camp_slope < 1e-7:
        camp_diag = "Moderate Water Drive"
    else:
        camp_diag = "Strong Water Drive"

    print(f"--- Automated Reservoir Diagnosis ---")
    print(f"Calculated OOIP (N): {N_MMSTB:.2f} MMSTB")
    print(f"Calculated Gas Cap Size (m): {m:.3f}")
    print(f"Campbell Diagnosis: {camp_diag}\n")

    # --- 5. PLOTTING WITH EXTRAPOLATION ---
    # Adjusted figure size from (20, 6) to (14, 6) for 2 plots instead of 3
    fig, axes = plt.subplots(1, 2, figsize=(14, 6))
    fig.suptitle(f'MBAL Diagnostics | Result: {camp_diag}', fontsize=16, fontweight='bold', y=1.02)
    
    # Extrapolation X-Arrays (extend 20% past last data point)
    x_HO_ext = np.linspace(0, max(x_HO) * 1.2, 50)
    x_camp_ext = np.linspace(0, max(x_campbell) * 1.2, 50)

    # Plot A: Havlena-Odeh
    ax1 = axes[0]
    ax1.plot(x_HO, y_HO / 1e6, 'bo-', label='Historical Data', markersize=6, linestyle=':')
    ax1.plot(x_HO_ext, (slope * x_HO_ext + intercept) / 1e6, 'r--', label='Extrapolated Trend')
    ax1.set_title('1. Havlena-Odeh Plot', fontsize=14)
    ax1.set_xlabel('$E_g / E_o$', fontsize=12)
    ax1.set_ylabel('$F / E_o$ (MMSTB)', fontsize=12)
    ax1.grid(True, linestyle=':', alpha=0.7)
    ax1.legend()

    # Plot B: Campbell Plot
    ax2 = axes[1]
    ax2.plot(x_campbell / 1e6, y_campbell / 1e6, 'go-', label='Historical Data', markersize=6, linestyle=':')
    camp_poly = np.polyfit(x_campbell, y_campbell, 1)
    ax2.plot(x_camp_ext / 1e6, np.polyval(camp_poly, x_camp_ext) / 1e6, 'r--', label='Extrapolated Trend')
    ax2.set_title(f'2. Campbell Plot\nResult: {camp_diag}', fontsize=14)
    ax2.set_xlabel('Underground Withdrawal, $F$ (MMSTB)', fontsize=12)
    ax2.set_ylabel('$F / E_t$ (MMSTB)', fontsize=12)
    ax2.grid(True, linestyle=':', alpha=0.7)
    ax2.legend()

    plt.tight_layout()
    plt.savefig('mbal_dashboard_final.png', dpi=300, bbox_inches='tight')
    plt.show()

if __name__ == "__main__":
    filepath = "field_data.csv"
    processed_data, B_oi = load_and_calculate_terms(filepath)
    analyze_and_plot(processed_data, B_oi)