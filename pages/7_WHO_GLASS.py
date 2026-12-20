from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st

PATH = Path(__file__).resolve().parents[1] / "data" / "who_glass_aggregated.csv"
st.title("WHO GLASS Surveillance")
st.caption("WHO-derived third-party compilation | 2017–2020 | Aggregated surveillance, not ICU patient records")
st.info("Source: qleclerc/GLASS2022 compilation. This is a historical extract, not the complete or latest WHO database. Synthetic patient records remain separate.")

@st.cache_data
def load_data(path, modified):
    return pd.read_csv(path)

if not PATH.exists():
    st.error("WHO dataset missing. Run install_who.py from your project folder.")
    st.stop()
df = load_data(str(PATH), PATH.stat().st_mtime_ns).copy()
required = ["Year", "CountryTerritoryArea", "Specimen", "PathogenName", "AbTargets", "InterpretableAST", "Resistant", "PercentResistant"]
if any(c not in df.columns for c in required):
    st.error("Unexpected dataset columns.")
    st.stop()
for col in ["Year", "InterpretableAST", "Resistant", "PercentResistant"]:
    df[col] = pd.to_numeric(df[col], errors="coerce")
valid = df.InterpretableAST.gt(0) & df.Resistant.ge(0) & df.Resistant.le(df.InterpretableAST)
df["recalculated_percent"] = (100 * df.Resistant / df.InterpretableAST).where(valid)
df["percentage_mismatch"] = (df.recalculated_percent - df.PercentResistant).abs().gt(0.01)

st.subheader("Choose a comparable surveillance group")
a,b = st.columns(2)
with a:
    country_names = sorted(df.CountryTerritoryArea.dropna().unique())
    country = st.selectbox("Country / territory", country_names, index=country_names.index("India") if "India" in country_names else 0)
    scope = df[df.CountryTerritoryArea.eq(country)]
    years = sorted(scope.Year.dropna().astype(int).unique())
    year = st.selectbox("Year", years, index=len(years)-1)
with b:
    specimens = sorted(scope.Specimen.dropna().unique())
    specimen = st.selectbox("Specimen", specimens)
    scoped = scope[scope.Specimen.eq(specimen)]
    organisms = sorted(scoped.PathogenName.dropna().unique())
    organism = st.selectbox("Organism", organisms, index=organisms.index("Escherichia coli") if "Escherichia coli" in organisms else 0)

base = scoped[scoped.PathogenName.eq(organism)]
current = base[base.Year.eq(year)].copy()
labels = sorted(base.AbTargets.dropna().unique())
antibiotic = st.selectbox("Antibiotic / target for yearly trend", labels)
st.caption("Each chart keeps country, specimen and organism fixed. Different antibiotics are not pooled into a single patient resistance rate.")

overview, quality, report = st.tabs(["WHO overview", "Data quality", "Download report"])

def style(fig):
    fig.update_layout(paper_bgcolor="#FFFFFF", plot_bgcolor="#FFFFFF", font_color="#063C3A", height=420, showlegend=False, margin=dict(l=15,r=25,t=25,b=20))
    fig.update_yaxes(gridcolor="#E3F3ED")
    return fig

with overview:
    cols=st.columns(3)
    cols[0].metric("Source summary rows", f"{len(df):,}")
    cols[1].metric("Countries / territories", df.CountryTerritoryArea.nunique())
    cols[2].metric("Selected-year antibiotic rows", len(current))
    st.subheader(f"Resistance by antibiotic — {year}")
    if current.empty:
        st.info("No rows for this selection and year. Choose another year.")
    else:
        chart=current[valid.loc[current.index]].sort_values("recalculated_percent")
        fig=px.bar(chart, x="recalculated_percent", y="AbTargets", orientation="h", text="recalculated_percent", hover_data=["InterpretableAST","Resistant"])
        fig.update_traces(marker_color="#18E6A4", marker_line_color="#063C3A", marker_line_width=1, texttemplate="%{text:.1f}%", textposition="outside", cliponaxis=False)
        fig.update_xaxes(title="Resistance (%) from counts",range=[0,110])
        fig.update_yaxes(title=None)
        st.plotly_chart(style(fig),use_container_width=True)
    st.subheader("Yearly resistance — selected antibiotic")
    trend=base[base.AbTargets.eq(antibiotic) & valid.loc[base.index]].sort_values("Year")
    if trend.empty:
        st.info("No usable observations for this selection.")
    else:
        fig=px.line(trend,x="Year",y="recalculated_percent",markers=True,hover_data=["InterpretableAST","Resistant"])
        fig.update_traces(line_color="#00C896",line_width=4,marker_color="#18E6A4",marker_size=9,fill="tozeroy",fillcolor="rgba(24,230,164,0.12)")
        fig.update_yaxes(title="Resistance (%)",range=[0,105])
        fig.update_xaxes(dtick=1,title="Reporting year")
        st.plotly_chart(style(fig),use_container_width=True)
    st.caption("Rates are recalculated as 100 × Resistant / InterpretableAST. Connecting lines do not establish values in unreported years. Changing surveillance coverage can affect comparisons.")
    st.dataframe(current,use_container_width=True,hide_index=True)

with quality:
    st.write("Checks cover the complete source file, not only the selected group.")
    st.write({"rows":len(df),"exact_duplicate_rows":int(df[required].duplicated().sum()),"invalid_count_rows":int((~valid).sum()),"percentage_discrepancies_over_0_01_points":int(df.percentage_mismatch.sum())})
    st.subheader("Reported percentages requiring review")
    st.dataframe(df[df.percentage_mismatch],use_container_width=True,hide_index=True)
    st.warning("Source labels include Tinidazole entries. These require verification against the compilation and original source; labels have not been silently corrected. Numerical checks do not validate clinical interpretation.")
    st.caption("No patient IDs or ICU units are present. Tested counts across antibiotic rows must not be reported as a unique-patient total.")

with report:
    st.download_button("Download selected WHO summaries",data=current.to_csv(index=False).encode("utf-8"),file_name="who_selected_summaries.csv",mime="text/csv")
    text=(f"WHO-derived GLASS surveillance extract\nCountry: {country}\nYear: {year}\nSpecimen: {specimen}\nOrganism: {organism}\n\n" + current[["AbTargets","InterpretableAST","Resistant","PercentResistant","recalculated_percent"]].to_string(index=False) + "\n\nSource: qleclerc/GLASS2022, compilation of WHO GLASS reports. Historical aggregate data, not ICU patient records. Percentages recalculated from counts; reported percentages retained. No diagnosis or treatment recommendation. Preserve source attribution and consult source licensing before redistribution.")
    st.text_area("Report preview",text,height=350)
    st.download_button("Download WHO report",data=text.encode("utf-8"),file_name="who_surveillance_report.txt",mime="text/plain")
st.caption("Descriptive population surveillance only. No patient-level risk predictions, prescribing decisions, or ICU-unit claims are derived from this dataset.")
