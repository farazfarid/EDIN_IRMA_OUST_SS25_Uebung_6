import streamlit as st
import pandas as pd
import numpy as np
import altair as alt

st.set_page_config(page_title="Rechnungswesen Übung 6", layout="wide")

st.title("📊 Rechnungswesen Übung 6: Verrechnungspreise")

tab_9, tab_10 = st.tabs(["Aufgabe 9 (Marktorientiert)", "Aufgabe 10 (Kostenorientiert)"])

# --------------------------------------------------------------------------------
# TAB 9: MARKET BASED TP
# --------------------------------------------------------------------------------
with tab_9:
    st.header("Aufgabe 9: Marktorientierte Verrechnungspreise")
    
    # --- Inputs ---
    with st.expander("📝 Eingabedaten bearbeiten", expanded=True):
        c1, c2 = st.columns(2)
        with c1:
            st.markdown("**Kosten & Preise (€/ME)**")
            var_cost_l = st.number_input("Var. Kosten L (Vorprodukt)", 240.0)
            var_cost_a = st.number_input("Var. Kosten A (Weiterverarbeitung)", 300.0)
            price_final = st.number_input("Marktpreis Endprodukt", 600.0)
            fix_l = st.number_input("Fixkosten L (€)", 20000.0)
            fix_a = st.number_input("Fixkosten A (€)", 60000.0)
            
        with c2:
            st.markdown("**Marktdaten Vorprodukt**")
            price_buy_ext = st.number_input("Einkaufspreis extern (für A)", 450.0)
            price_sell_ext = st.number_input("Verkaufspreis extern (für L)", 400.0)
            
    st.markdown("---")
    
    # --- Part A ---
    st.subheader("Teil a) Entscheidung bei TP = externer Verkaufspreis")
    
    tp_a = price_sell_ext # 400
    
    # Decisions
    # A: Buy Internal (400) vs External (450)? -> Internal is cheaper.
    # L: Sell Internal (400) vs External (400)? -> Indifferent.
    
    st.markdown(f"**Vorgegebener Verrechnungspreis (VP): {tp_a:.2f} €** (entspricht Verkaufspreis L)")
    
    col_a1, col_a2 = st.columns(2)
    with col_a1:
        st.markdown("#### Entscheidungen der Bereiche")
        if tp_a < price_buy_ext:
            st.success(f"✅ **Division A**: Kauft intern ({tp_a} < {price_buy_ext}).")
        else:
            st.error(f"❌ **Division A**: Kauft extern ({price_buy_ext} < {tp_a}).")
            
        st.info(f"ℹ️ **Division L**: Indifferent (VP {tp_a} = Marktpreis {price_sell_ext}). Liefert intern.")

    # Unit CMs
    # L: TP - kv_L
    db_l = tp_a - var_cost_l
    # A: P_final - kv_A - TP
    db_a = price_final - var_cost_a - tp_a
    # Total: P_final - kv_A - kv_L
    db_total = price_final - var_cost_a - var_cost_l
    
    with col_a2:
        st.markdown("#### Stück-Deckungsbeiträge")
        res_a = pd.DataFrame({
            "Bereich": ["Division L", "Division A", "Gesamtunternehmen"],
            "Erlös (€)": [tp_a, price_final, price_final],
            "Var. Kosten (€)": [-var_cost_l,  -(var_cost_a + tp_a), -(var_cost_l + var_cost_a)],
            "Stück-DB (€)": [db_l, db_a, db_total]
        })
        st.dataframe(res_a)
        
    if db_total > 0 and db_l >= 0 and db_a >= 0:
        st.success("Gesamtsicht: Die Produktion ist vorteilhaft (DB > 0). Die Koordination funktioniert.")
    
    st.markdown("---")
    
    # --- Part B ---
    st.subheader("Teil b) Kapazitätsengpass & Preisgrenzen")
    
    with st.expander("Szenario Daten b)", expanded=True):
        cap_l = st.number_input("Kapazität L (ME)", 1000)
        demand_ext_l = st.number_input("Externe Nachfrage L (ME)", 800)
        price_selling_l_b = st.number_input("Preis extern L (Teil b)", 400.0)
        # Needed quantity for A? Typically determined by A's demand.
        # Assuming A wants to maximize sales.
        qty_needed_a = st.number_input("Bedarf Division A (ME)", 600) # Assumed typical amount or derived?
        # Text says "Wie viele Einheiten wird L der A liefern?" 
        # Usually full capacity utilization logic.
    
    # Logic
    # L has 1000. Can sell 800 @ 400.
    # Idle capacity = 200.
    # If A needs e.g. 500:
    # First 200 come from Idle (Opp Cost = 0).
    # Next 300 must be diverted from Market (Opp Cost = CM lost = 400 - 240 = 160).
    # Wait, simple "Lower Price Limit" (Preisuntergrenze PUG) for specific volume?
    
    # PUG (L):
    # Additional Costs (var_L) + Opportunity Costs.
    # Opp Cost per unit depends on volume.
    # If A requests X units:
    # Opportunity Costs Total = (X - Idle)+ * (Price_ext - Var_L).
    # PUG per unit = Var_L + (Total Opp Cost / X).
    
    # Upper Price Limit (POG) for A:
    # A has NO external option. POG = Net Realizable Value.
    # POG = FinalPrice - Var_A. (At this price A makes 0 DB).
    # Or Break-Even incl Fixed? Usually usually DB-based for Short Term.
    
    pog_a = price_final - var_cost_a
    
    # Calculate PUG based on Qty A
    idle = max(0, cap_l - demand_ext_l) # 200
    diverted = max(0, qty_needed_a - idle) # e.g. 600 - 200 = 400
    
    opp_cost_total = diverted * (price_selling_l_b - var_cost_l)
    pug_l_total = (qty_needed_a * var_cost_l) + opp_cost_total
    pug_l_unit = pug_l_total / qty_needed_a if qty_needed_a > 0 else 0
    
    c_b1, c_b2 = st.columns(2)
    with c_b1:
        st.markdown(f"**Preisobergrenze (A)**: {pog_a:.2f} €")
        st.caption("Maximaler Preis, den A zahlen kann, ohne Verlust (auf DB-Basis) zu machen.")
        
    with c_b2:
        st.markdown(f"**Preisuntergrenze (L)** bei {qty_needed_a} ME: **{pug_l_unit:.2f} €**")
        st.caption(f"Variable Kosten ({var_cost_l} €) + Opportunitätskosten (Verdrängung von {diverted} ME am Markt).")
        
    # Profit Calculation for Limits
    # Scenario 1: TP = PUG
    # Scenario 2: TP = POG
    
    st.markdown("#### Gewinnauswirkung der Verrechnungspreise")
    
    def calc_profits(tp, qty):
        # L Revenue: (800 - diverted) * 400 + Qty_A * TP
        # L Cost: (800 - diverted + Qty_A) * 240 + Fix
        # Actually L produces min(Cap, Demand_Ext + Demand_Int).
        # Here Prod = 1000 (Full).
        # Ext Sales = 800 - diverted.
        # Int Sales = qty.
        rev_ext = (demand_ext_l - diverted) * price_selling_l_b
        rev_int = qty * tp
        cost_l = cap_l * var_cost_l + fix_l # Assuming full prod
        profit_l = rev_ext + rev_int - cost_l
        
        # A Revenue: Qty * 600
        # A Cost: Qty * 300 + Qty * TP + Fix
        profit_a = qty * price_final - (qty * var_cost_a) - (qty * tp) - fix_a
        
        return profit_l, profit_a, profit_l + profit_a

    # Case PUG
    pl_pug, pa_pug, tot_pug = calc_profits(pug_l_unit, qty_needed_a)
    # Case POG
    pl_pog, pa_pog, tot_pog = calc_profits(pog_a, qty_needed_a)
    
    df_compare = pd.DataFrame([
        [f"Untergrenze ({pug_l_unit:.2f} €)", f"{pl_pug:,.2f}", f"{pa_pug:,.2f}", f"{tot_pug:,.2f}"],
        [f"Obergrenze ({pog_a:.2f} €)", f"{pl_pog:,.2f}", f"{pa_pog:,.2f}", f"{tot_pog:,.2f}"]
    ], columns=["Szenario (VP)", "Gewinn L (€)", "Gewinn A (€)", "Gesamt (€)"])
    
    st.dataframe(df_compare)
    st.info("Hinweis: Der Gesamtgewinn bleibt gleich, da der VP nur den Gewinn zwischen den Divisionen verschiebt.")

# --------------------------------------------------------------------------------
# TAB 10: COST BASED TP (MONOPOLY)
# --------------------------------------------------------------------------------
with tab_10:
    st.header("Aufgabe 10: Kostenorientierte Verrechnungspreise (Monopol)")
    
    # Functions
    st.markdown(r"""
    **Gegebene Funktionen**:
    *   Preis-Absatz: $p(x) = 128 - \frac{x^2}{2}$
    *   Kosten A: $K_A(x) = 85 + 6x^2 \quad \Rightarrow \quad K'_A = 12x$
    *   Kosten B (Verarb.): $K_B(x) = 167 + 2x \quad \Rightarrow \quad K'_B = 2$
    """)
    
    # --- Central Optimum ---
    st.subheader("1. Zentrales Optimum (Gesamtunternehmen)")
    st.markdown(r"Bedingung: $MR = MC_{Gesamt}$")
    
    # R = x * p(x) = 128x - 0.5 x^3
    # MR = 128 - 1.5 x^2
    # MC_total = 12x + 2
    # Eq: 128 - 1.5x^2 = 12x + 2
    # 0 = 1.5x^2 + 12x - 126
    # Divide by 1.5:
    # x^2 + 8x - 84 = 0
    
    # Roots
    # x = (-8 +/- sqrt(64 - 4*1*(-84))) / 2
    # x = (-8 +/- sqrt(64 + 336)) / 2
    # x = (-8 +/- sqrt(400)) / 2
    # x = (-8 +/- 20) / 2
    # x1 = 6, x2 = -14. -> x = 6.
    
    x_opt = 6.0
    p_opt = 128 - 0.5 * (x_opt**2)
    
    st.metric("Optimale Menge (x)", f"{x_opt} ME")
    st.metric("Optimaler Preis (p)", f"{p_opt:.2f} €")
    
    # Calc Profits
    rev_total = x_opt * p_opt
    cost_a_total = 85 + 6 * (x_opt**2)
    cost_b_meas = 167 + 2 * x_opt
    profit_total = rev_total - cost_a_total - cost_b_meas
    
    st.write(f"Gesamtgewinn: {profit_total:.2f} €")
    
    st.markdown("---")
    
    # --- Part A: Marginal Cost Pricing ---
    st.subheader("Teil a) Grenzkosten-Verrechnungspreis")
    st.markdown("Bereich A setzt $VP = K'_A(x)$ ?")
    
    # If A charges MC, assuming B optimizes.
    # But MC depends on x. 
    # Usually "Grenzkostenorientierter VP" means A charges MC at the optimal point? 
    # Or A announces schedule T(x)?
    # Task says: "Ermitteln den optimalen VP für Bereich A." (A is a monopoly supplier to B).
    # If A acts as Monopolist vs B: Double Marginalization!
    # A maximizes Profit_A given B's demand.
    # B's Demand: MR_market = MC_B + TP
    # Derived Demand for A: TP = MR_final - MC_B
    # TP = (128 - 1.5x^2) - 2 = 126 - 1.5x^2. (This is the Price curve A faces).
    # MR_A for this demand: R_A = x * TP = 126x - 1.5x^3.
    # MR_A = 126 - 4.5x^2.
    # Equate MR_A = MC_A:
    # 126 - 4.5x^2 = 12x.
    # 4.5x^2 + 12x - 126 = 0.
    # / 1.5: 3x^2 + 8x - 84 = 0.
    # x = (-8 + sqrt(64 - 4*3*(-84))) / 6 = (-8 + sqrt(64 + 1008)) / 6 = (-8 + sqrt(1072)) / 6 ~= (-8+32.74)/6 = 4.12.
    
    # Quantity will be lower (4.12 vs 6). Double marginalization leads to welfare loss.
    # Results will show Comparison.
    
    x_decentral = 4.123 # Approx
    tp_monopoly = 126 - 1.5 * (x_decentral**2) # Price A charges B
    
    c_dec1, c_dec2 = st.columns(2)
    with c_dec1:
        st.markdown("**Szenario: A verhält sich als Monopolist (Strategisch)**")
        st.write(f"Menge: {x_decentral:.3f} ME ( < 6.0 ME)")
        st.write(f"VP: {tp_monopoly:.2f} €")
        st.error("Führt zu Suboptimierung (Doppelte Marginalisierung)!")

    # What if VP = MC_A at x_opt?
    # MC_A(6) = 12*6 = 72.
    # If Set TP = 72. B sees MC_B_total = 2 + 72 = 74.
    # B maximizes: MR = MC. 128 - 1.5x^2 = 74.
    # 1.5x^2 = 54 -> x^2 = 36 -> x = 6.
    # YES! If TP is set to Marginal Cost at efficient quantity, coordination works.
    # BUT A makes loss/low profit? 
    # Cost A = 85 + 6*36 = 301. Rev A = 72*6 = 432. Profit A = 131. (Positive).
    
    with c_dec2:
        st.markdown("**Szenario: VP = Grenzkosten bei Optimum**")
        tp_mc = 12 * 6
        st.write(f"VP = K'_A(6) = {tp_mc} €")
        st.write("B optimiert: MR = 74 € -> x = 6.")
        st.success("Koordination gelingt!")
        
        # Calc Profits for this case
        profit_a_mc = (tp_mc * 6) - (85 + 6*36)
        profit_b_mc = (128*6 - 0.5*216) - (167 + 2*6) - (tp_mc * 6)
        
        st.write(f"Gewinn A: {profit_a_mc:.2f} €")
        st.write(f"Gewinn B: {profit_b_mc:.2f} €")
        st.write(f"Gesamt: {profit_a_mc + profit_b_mc:.2f} €")
    
    st.markdown("---")
    st.subheader("Teil b) Duale Verrechnungspreise")
    # A gets good price (e.g. Profit optimal), B pays MC.
    # Center covers difference.
    # Ensures Motivation (A happy) and Coordination (B sees MC).
    
    st.markdown("""
    **Prinzip:**
    *   **Abteilung B** zahlt die Grenzkosten (72 €), damit sie die optimale Menge x=6 wählt.
    *   **Abteilung A** erhält einen höheren Preis (z.B. Marktpreis oder Kosten+Aufschlag), um motiviert zu bleiben.
    *   Die Differenz wird über ein Zentralkonto ausgeglichen.
    """)

