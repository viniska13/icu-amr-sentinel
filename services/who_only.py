from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
PATH = ROOT / "data" / "who_glass_aggregated.csv"
NOTICE = "WHO-derived historical aggregate surveillance (2017–2020), compiled by qleclerc/GLASS2022. Not individual patients or ICU-specific observations."

@st.cache_data
def _load(path, modified):
    return pd.read_csv(path)

def load_who():
    d = _load(str(PATH), PATH.stat().st_mtime_ns).copy()
    required = ["CountryTerritoryArea", "Year", "Specimen", "PathogenName", "AbTargets", "InterpretableAST", "Resistant", "PercentResistant"]
    if any(c not in d for c in required):
        raise ValueError("Unexpected WHO dataset columns.")
    for c in ["Year", "InterpretableAST", "Resistant", "PercentResistant"]:
        d[c] = pd.to_numeric(d[c], errors="coerce")
    d["valid_counts"] = d.InterpretableAST.gt(0) & d.Resistant.ge(0) & d.Resistant.le(d.InterpretableAST)
    d["resistance_percent"] = (100*d.Resistant/d.InterpretableAST).where(d.valid_counts)
    d["percentage_mismatch"] = (d.resistance_percent-d.PercentResistant).abs().gt(0.01)
    return d

def select_group(d, key):
    a,b = st.columns(2)
    countries = sorted(d.CountryTerritoryArea.dropna().unique())
    country = a.selectbox("Country / territory", countries, index=countries.index("India") if "India" in countries else 0, key=key+"country")
    scoped = d[d.CountryTerritoryArea.eq(country)]
    years = sorted(scoped.Year.dropna().astype(int).unique())
    year = b.selectbox("Reporting year", years, index=len(years)-1, key=key+"year")
    specs = sorted(scoped.Specimen.dropna().unique())
    specimen = a.selectbox("Specimen", specs, key=key+"specimen")
    scoped = scoped[scoped.Specimen.eq(specimen)]
    drugs = sorted(scoped.AbTargets.dropna().unique())
    antibiotic = b.selectbox("Antibiotic / target", drugs, index=drugs.index("Ceftriaxone") if "Ceftriaxone" in drugs else 0, key=key+"drug")
    current = scoped[scoped.Year.eq(year) & scoped.AbTargets.eq(antibiotic)].copy()
    return scoped, current, country, year, specimen, antibiotic

def chart_style(fig):
    fig.update_layout(height=390,paper_bgcolor="#FFFFFF",plot_bgcolor="#FFFFFF",font_color="#063C3A",showlegend=False,margin=dict(l=20,r=25,t=30,b=30))
    return fig

def bar(data, x, y, horizontal=False):
    if data.empty:
        st.info("No reported observations for this selection.")
        return
    fig = px.bar(data,x=x,y=y,orientation="h" if horizontal else "v",text="resistance_percent",hover_data=["InterpretableAST","Resistant"])
    fig.update_traces(marker_color="#18E6A4",marker_line_color="#063C3A",marker_line_width=1,texttemplate="%{text:.1f}%",textposition="outside",cliponaxis=False)
    if horizontal:
        fig.update_xaxes(range=[0,110],title="Resistance (%)")
        fig.update_yaxes(title=None)
    else:
        fig.update_yaxes(range=[0,110],title="Resistance (%)")
        fig.update_xaxes(title=None)
    st.plotly_chart(chart_style(fig),use_container_width=True)

def charts(d, scoped, current, country, year, specimen, antibiotic, key):
    organisms = sorted(scoped.PathogenName.dropna().unique())
    organism = st.selectbox("Organism for antibiotic and country comparisons", organisms, index=organisms.index("Escherichia coli") if "Escherichia coli" in organisms else 0,key=key+"organism")
    left,right = st.columns(2)
    with left:
        st.subheader("Resistance by organism")
        st.caption(f"{country} | {year} | {specimen} | {antibiotic}")
        bar(current[current.valid_counts],"PathogenName","resistance_percent")
    with right:
        st.subheader("Resistance by antibiotic")
        st.caption(f"{country} | {year} | {specimen} | {organism}")
        subset=scoped[scoped.Year.eq(year) & scoped.PathogenName.eq(organism) & scoped.valid_counts]
        bar(subset,"resistance_percent","AbTargets",True)
    st.subheader("Resistance by country")
    st.caption(f"Replaces the unsupported ICU-unit comparison | {year} | {specimen} | {organism} | {antibiotic}. Reporting/testing practices may differ; this is not a country performance ranking.")
    comparison=d[d.Year.eq(year) & d.Specimen.eq(specimen) & d.PathogenName.eq(organism) & d.AbTargets.eq(antibiotic) & d.valid_counts]
    bar(comparison,"CountryTerritoryArea","resistance_percent")
    st.subheader("Resistance trend")
    trend=scoped[scoped.PathogenName.eq(organism) & scoped.AbTargets.eq(antibiotic) & scoped.valid_counts].sort_values("Year")
    if trend.empty:
        st.info("No usable observations.")
    else:
        fig=px.line(trend,x="Year",y="resistance_percent",markers=True,hover_data=["InterpretableAST","Resistant"])
        fig.update_traces(line_color="#00C896",line_width=4,marker_color="#18E6A4",marker_size=8,fill="tozeroy",fillcolor="rgba(24,230,164,0.12)")
        fig.update_yaxes(range=[0,105],title="Resistance (%)")
        fig.update_xaxes(dtick=1,title="Reporting year")
        st.plotly_chart(chart_style(fig),use_container_width=True)
        st.caption("Connecting lines are visual guides, not estimates for missing years. Surveillance coverage may change over time.")
    st.caption("Rates use 100 × Resistant / InterpretableAST. Antibiotic rows may share underlying isolates; no unique-patient total or pooled cross-antibiotic risk is inferred.")

def quality(d):
    st.subheader("Source data quality")
    st.write({"summary_rows":len(d),"missing_cells_in_source":int(d.drop(columns=["valid_counts","resistance_percent","percentage_mismatch"]).isna().sum().sum()),"invalid_count_rows":int((~d.valid_counts).sum()),"percentage_discrepancies":int(d.percentage_mismatch.sum())})
    st.dataframe(d[d.percentage_mismatch],use_container_width=True,hide_index=True)
    st.warning("Tinidazole source labels require verification. Original labels and percentages are retained; numerical checks do not constitute clinical validation.")

def download(d, key):
    st.download_button("Download selected WHO summaries",d.to_csv(index=False).encode("utf-8"),file_name="who_selected_summaries.csv",mime="text/csv",key=key+"csv")
    report=NOTICE+"\n\nResistance percentages recalculated from counts; original percentages retained.\nNo patient IDs, ICU-unit counts, or individual risk predictions are derived.\n\n"+d.to_string(index=False)
    st.download_button("Download surveillance report",report.encode("utf-8"),file_name="who_surveillance_report.txt",mime="text/plain",key=key+"report")

def dashboard():
    st.header("Dashboard")
    st.caption(NOTICE)
    try:
        d=load_who()
    except Exception as e:
        st.error(str(e)); return
    overview,status,upload=st.tabs(["Overview","Dataset status","Upload dataset"])
    with overview:
        scoped,current,country,year,specimen,antibiotic=select_group(d,"dashboard_")
        cols=st.columns(4)
        cols[0].metric("WHO summary rows",f"{len(d):,}")
        cols[1].metric("Countries / territories",d.CountryTerritoryArea.nunique())
        cols[2].metric("Organism categories",d.PathogenName.nunique())
        cols[3].metric("Antibiotic / target labels",d.AbTargets.nunique())
        st.divider()
        charts(d,scoped,current,country,year,specimen,antibiotic,"dashboard_")
        st.subheader("Data review notes")
        st.info("Patient and ICU-unit metrics are unavailable in this WHO aggregate file. No synthetic records are loaded by these views.")
    with status:
        st.subheader("Active WHO dataset")
        st.caption("Source file: who_glass_aggregated.csv | original compilation: github.com/qleclerc/GLASS2022")
        st.dataframe(d,use_container_width=True,hide_index=True)
        download(d,"dashboard_")
    with upload:
        st.info("WHO-only mode loads data/who_glass_aggregated.csv. The old synthetic S/I/R uploader is disabled to prevent mixing incompatible sources. Keep the source CSV backed up before replacing it.")
    st.caption("Descriptive surveillance only. Not diagnosis, prescribing guidance, or individual clinical risk prediction.")

def page(kind):
    titles={"records":"Surveillance Records","patterns":"Resistance Patterns","quality":"Data Quality","alerts":"Alerts","analytics":"AMR Analytics","report":"Surveillance Report"}
    st.title(titles[kind]); st.caption(NOTICE)
    try:
        d=load_who()
    except Exception as e:
        st.error(str(e)); return
    if kind=="quality":
        quality(d); return
    if kind=="alerts":
        st.info("These are data-review flags, not outbreak detection or patient-care alerts.")
        quality(d); return
    scoped,current,country,year,specimen,antibiotic=select_group(d,kind+"_")
    if kind in ["patterns","analytics"]:
        charts(d,scoped,current,country,year,specimen,antibiotic,kind+"_")
    else:
        st.dataframe(current,use_container_width=True,hide_index=True)
        if kind=="records":
            st.caption("Each row is an aggregate surveillance summary, not one patient.")
        download(current,kind+"_")
