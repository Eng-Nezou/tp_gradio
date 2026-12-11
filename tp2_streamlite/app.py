import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="Space · TP2 Streamlit", page_icon="🌿", layout="wide")

VERT = "#0b2a1a"
LIME = "#b6e03a"
ORANGE = "#f0a030"
MOIS = ["Jan", "Fév", "Mar", "Avr", "Mai", "Juin", "Juil", "Août", "Sep", "Oct", "Nov", "Déc"]

# ====================== STYLE (CSS) ======================
st.markdown(
    f"""
<style>
.stApp {{ background:#f4f5ef; }}
header[data-testid="stHeader"] {{ background:transparent; }}
.block-container {{ padding-top:2rem; max-width:1250px; }}

/* Sidebar vert foncé */
[data-testid="stSidebar"] {{ background:{VERT}; }}
[data-testid="stSidebar"] * {{ color:#e8f0e4 !important; }}
[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] {{ background:#123a24; border-radius:14px; }}
[data-testid="stSidebar"] button {{ background:{LIME}; border:none; border-radius:10px; }}
[data-testid="stSidebar"] button * {{ color:{VERT} !important; font-weight:600; }}
.logo {{ font-size:26px; font-weight:800; margin-bottom:10px; }}
.logo span {{ color:{LIME}; }}
.sb-titre {{ font-size:12px; letter-spacing:1px; opacity:.6; margin:18px 0 4px; }}

/* Titres */
.bienvenue {{ color:#6b7466; font-size:15px; margin:0; }}
.titre-page {{ color:{VERT}; font-size:32px; font-weight:800; margin:0 0 14px; }}
.titre-carte {{ color:{VERT}; font-size:20px; font-weight:700; margin-bottom:4px; }}
.desc {{ color:#6b7466; font-size:14px; margin-bottom:10px; }}

/* Cartes blanches (st.container avec key="card...") */
div[class*="st-key-card"] {{
    background:white; border:1px solid #e4e7dc; border-radius:20px; padding:20px 24px;
}}

/* Cartes KPI */
.kpi {{ background:white; border:1px solid #e4e7dc; border-radius:20px; padding:18px 22px; }}
.kpi.sombre {{ background:{VERT}; }}
.kpi .kt {{ color:#6b7466; font-size:14px; }}
.kpi .kv {{ color:{VERT}; font-size:32px; font-weight:800; margin:4px 0; }}
.kpi .kn {{ color:#9aa294; font-size:12px; border-top:1px solid #e4e7dc; padding-top:8px; }}
.kpi.sombre .kt, .kpi.sombre .kn {{ color:#a9c2b0; border-color:#2a4a37; }}
.kpi.sombre .kv {{ color:white; }}

/* Résumé coloré (style "Total Yield Summary") */
.res {{ border-radius:16px; padding:16px 20px; border:1px solid; }}
.res .rt {{ font-weight:700; font-size:15px; }}
.res .rv {{ font-size:30px; font-weight:800; margin:6px 0 2px; }}
.res .rn {{ font-size:12px; color:#6b7466; }}
.res.vert {{ background:#e3f1df; border-color:#a8d5a2; color:#2e7d32; }}
.res.bleu {{ background:#dcecf2; border-color:#9ccbe0; color:#1e88e5; }}
.res.orange {{ background:#f8ecd6; border-color:#efcf94; color:#f57c00; }}
</style>
""",
    unsafe_allow_html=True,
)


# ====================== OUTILS ======================
def kpi(titre, valeur, note, sombre=False):
    cls = "kpi sombre" if sombre else "kpi"
    st.markdown(
        f'<div class="{cls}"><div class="kt">{titre}</div><div class="kv">{valeur}</div><div class="kn">{note}</div></div>',
        unsafe_allow_html=True,
    )


def resume(classe, titre, valeur, note):
    st.markdown(
        f'<div class="res {classe}"><div class="rt">{titre}</div><div class="rv">{valeur}</div><div class="rn">{note}</div></div>',
        unsafe_allow_html=True,
    )


def style_fig(fig, hauteur=360):
    fig.update_layout(
        height=hauteur,
        margin=dict(l=10, r=10, t=30, b=10),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color=VERT, size=13),
        legend=dict(orientation="h", y=1.12, x=1, xanchor="right"),
        xaxis=dict(showgrid=False),
        yaxis=dict(gridcolor="#e6e8df"),
    )
    return fig


@st.cache_data
def climat_exemple():
    dates = pd.date_range("2020-01-01", "2024-12-01", freq="MS")
    rng = np.random.default_rng(0)
    m = dates.month.values
    return pd.DataFrame({
        "date": dates,
        "temperature": 25 + 8 * np.sin((m - 4) / 12 * 2 * np.pi) + rng.normal(0, 1, len(dates)),
        "precipitation": np.clip(30 + 25 * np.sin((m - 7) / 12 * 2 * np.pi) + rng.normal(0, 8, len(dates)), 0, None),
    })


@st.cache_data
def cultures_exemple():
    return pd.DataFrame({
        "culture": ["Riz", "Mil", "Sorgho", "Maïs", "Blé", "Dattes", "Niébé", "Pastèque"],
        "surface_ha": [12000, 8000, 9500, 4000, 1500, 3000, 2500, 1800],
        "production_t": [54000, 6400, 8100, 14000, 4200, 9000, 1750, 19800],
    })


# ====================== SIDEBAR ======================
with st.sidebar:
    st.markdown('<div class="logo">🌿 <span>Space</span></div>', unsafe_allow_html=True)
    page = st.radio("Navigation", ["🌡️ Climat", "🌾 Cultures"], label_visibility="collapsed")
    st.markdown('<div class="sb-titre">FICHIERS</div>', unsafe_allow_html=True)
    f_climat = st.file_uploader("Données climatiques (CSV)", type="csv")
    f_cultures = st.file_uploader("Données cultures (CSV)", type="csv")
    st.caption("Sans fichier, des données d'exemple sont utilisées.")

# ====================== PAGE 1 : CLIMAT ======================
if page == "🌡️ Climat":
    st.markdown('<p class="bienvenue">Bienvenue,</p><p class="titre-page">Tableau de bord climatique</p>', unsafe_allow_html=True)

    try:
        df = pd.read_csv(f_climat, parse_dates=["date"]) if f_climat else climat_exemple()
    except Exception as e:
        st.error(f"Fichier invalide (colonnes attendues : date, temperature, precipitation). Détail : {e}")
        st.stop()

    c_var, c_date = st.columns([1, 1])
    with c_var:
        var = st.radio("Variable", ["temperature", "precipitation"], horizontal=True,
                       format_func=lambda v: "🌡️ Température" if v == "temperature" else "🌧️ Précipitations")
    with c_date:
        d_min, d_max = df["date"].min().date(), df["date"].max().date()
        plage = st.date_input("Plage de dates", value=(d_min, d_max), min_value=d_min, max_value=d_max)

    if not (isinstance(plage, tuple) and len(plage) == 2):
        st.info("Sélectionnez une date de début et une date de fin.")
        st.stop()

    dff = df[(df["date"].dt.date >= plage[0]) & (df["date"].dt.date <= plage[1])].copy()
    if dff.empty:
        st.warning("Aucune donnée sur cette plage.")
        st.stop()

    unite = "°C" if var == "temperature" else "mm"
    note = f"Du {plage[0]:%d/%m/%Y} au {plage[1]:%d/%m/%Y}"

    # Statistiques descriptives (cartes KPI)
    k1, k2, k3 = st.columns(3)
    with k1:
        kpi("Moyenne", f"{dff[var].mean():.1f} {unite}", note, sombre=True)
    with k2:
        kpi("Minimum", f"{dff[var].min():.1f} {unite}", note)
    with k3:
        kpi("Maximum", f"{dff[var].max():.1f} {unite}", note)

    st.write("")

    # Courbe de tendance
    with st.container(key="card_tendance"):
        st.markdown('<div class="titre-carte">Courbe de tendance</div>'
                    '<div class="desc">Mesures mensuelles et tendance lissée (moyenne mobile sur 6 mois).</div>',
                    unsafe_allow_html=True)
        dff["tendance"] = dff[var].rolling(6, min_periods=1).mean()
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=dff["date"], y=dff[var], name="Mesures", mode="lines",
                                 line=dict(color=VERT, width=2.5, shape="spline"),
                                 fill="tozeroy", fillcolor="rgba(182,224,58,0.30)"))
        fig.add_trace(go.Scatter(x=dff["date"], y=dff["tendance"], name="Tendance (6 mois)", mode="lines",
                                 line=dict(color=ORANGE, width=3, dash="dash")))
        i_max, i_min = dff[var].idxmax(), dff[var].idxmin()
        for i, lib, ay in [(i_max, "Max", -45), (i_min, "Min", 45)]:
            fig.add_annotation(x=dff.loc[i, "date"], y=dff.loc[i, var],
                               text=f"{lib} : {dff.loc[i, var]:.1f} {unite}",
                               showarrow=True, arrowhead=2, ax=0, ay=ay,
                               bgcolor=VERT, bordercolor=VERT, borderpad=6, font=dict(color="white"))
        fig.update_yaxes(title=unite)
        st.plotly_chart(style_fig(fig, 380))

    st.write("")
    b1, b2 = st.columns([1, 1])
    with b1:
        with st.container(key="card_mois"):
            st.markdown('<div class="titre-carte">Moyenne par mois</div>'
                        '<div class="desc">Profil saisonnier sur la période choisie.</div>', unsafe_allow_html=True)
            par_mois = dff.groupby(dff["date"].dt.month)[var].mean().reindex(range(1, 13))
            fig2 = go.Figure(go.Bar(x=MOIS, y=par_mois.values, marker_color=LIME,
                                    text=[f"{v:.0f}" if pd.notna(v) else "" for v in par_mois.values],
                                    textposition="outside"))
            fig2.update_yaxes(title=unite)
            st.plotly_chart(style_fig(fig2, 300))
    with b2:
        with st.container(key="card_donnees"):
            st.markdown('<div class="titre-carte">Données</div>'
                        '<div class="desc">Valeurs filtrées sur la plage de dates.</div>', unsafe_allow_html=True)
            aff = dff[["date", "temperature", "precipitation"]].copy()
            aff["date"] = aff["date"].dt.strftime("%Y-%m")
            st.dataframe(aff.round(1), height=300, hide_index=True)

# ====================== PAGE 2 : CULTURES ======================
else:
    st.markdown('<p class="bienvenue">Bienvenue,</p><p class="titre-page">Comparaison des cultures</p>', unsafe_allow_html=True)

    try:
        dc = pd.read_csv(f_cultures) if f_cultures else cultures_exemple()
        dc["rendement_t_ha"] = dc["production_t"] / dc["surface_ha"]
    except Exception as e:
        st.error(f"Fichier invalide (colonnes attendues : culture, surface_ha, production_t). Détail : {e}")
        st.stop()

    choix = st.multiselect("Cultures à comparer", dc["culture"].tolist(), default=dc["culture"].tolist())
    dsel = dc[dc["culture"].isin(choix)]
    if dsel.empty:
        st.info("Choisissez au moins une culture.")
        st.stop()

    with st.container(key="card_comparaison"):
        h1, h2 = st.columns([3, 1])
        with h1:
            st.markdown('<div class="titre-carte">Comparaison des rendements</div>'
                        '<div class="desc">Tableau des métriques et graphique selon la vue choisie.</div>',
                        unsafe_allow_html=True)
        with h2:
            vue = st.selectbox("Vue du graphique", ["Rendement (t/ha)", "Production totale (t)", "Surface (ha)"],
                               label_visibility="collapsed")

        col_t, col_g = st.columns([1, 1])
        with col_t:
            tab = dsel.set_index("culture")[["surface_ha", "production_t", "rendement_t_ha"]].rename(
                columns={"surface_ha": "Surface (ha)", "production_t": "Production (t)", "rendement_t_ha": "Rendement (t/ha)"}
            ).T
            st.dataframe(tab.style.format("{:,.2f}"))
        with col_g:
            colonne = {"Rendement (t/ha)": "rendement_t_ha", "Production totale (t)": "production_t", "Surface (ha)": "surface_ha"}[vue]
            dtri = dsel.sort_values(colonne, ascending=False)
            fig3 = go.Figure(go.Bar(x=dtri["culture"], y=dtri[colonne], marker_color="#42a5f5",
                                    text=dtri[colonne].round(2), textposition="outside"))
            moy = dtri[colonne].mean()
            fig3.add_hline(y=moy, line_dash="dash", line_color="red",
                           annotation_text=f"Moyenne : {moy:,.2f}", annotation_position="top right")
            fig3.update_yaxes(title=vue)
            st.plotly_chart(style_fig(fig3, 320))

    st.write("")

    # Résumé coloré
    prod_tot = dsel["production_t"].sum()
    surf_tot = dsel["surface_ha"].sum()
    rend_moy = prod_tot / surf_tot
    meilleure = dsel.sort_values("rendement_t_ha", ascending=False).iloc[0]

    st.markdown("### 🚜 Résumé de la production")
    st.markdown("*Vue d'ensemble des cultures sélectionnées.*")
    r1, r2, r3 = st.columns(3)
    with r1:
        resume("vert", "Production totale", f"{prod_tot:,.0f} t", "Toutes cultures sélectionnées")
    with r2:
        resume("bleu", "Surface totale", f"{surf_tot:,.0f} ha", "Surface cumulée")
    with r3:
        resume("orange", "Rendement moyen", f"{rend_moy:.2f} t/ha", "Productivité moyenne")

    st.write("")
    st.success(f"✅ Culture la plus performante : **{meilleure['culture']}** ({meilleure['rendement_t_ha']:.2f} t/ha)")