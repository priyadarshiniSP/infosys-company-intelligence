"""Infosys Company Intelligence Platform — Streamlit entry point."""
from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from processing.validator import validate_records
from utils.data_loader import load_json, load_table, refresh_pipeline
from utils.helpers import project_root

st.set_page_config(page_title="Infosys Intelligence", page_icon="◈", layout="wide", initial_sidebar_state="expanded")
ROOT = project_root()

st.markdown("""
<style>
:root{--navy:#102c4b;--blue:#0876b9;--teal:#47c1bc;--ink:#24364b;--muted:#6c7d90;--line:#e3eaf0;--canvas:#f4f7fa}
html,body,[class*="css"]{font-family:"Segoe UI",Aptos,Arial,sans-serif;color:var(--ink);background:var(--canvas)}
h1,h2,h3,h4{color:var(--navy);letter-spacing:-.02em}
.block-container{max-width:1320px;padding-top:1.35rem;padding-bottom:2.5rem}
section[data-testid="stSidebar"]{width:292px!important;min-width:292px!important}section[data-testid="stSidebar"]>div:first-child{width:292px!important}div[data-testid="stSidebar"]{background:#f2f6f8;border-right:1px solid var(--line)}
div[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p{color:#516477}
.brand-row{display:flex;align-items:center;gap:11px;padding:5px 0 2px}.brand-mark{width:38px;height:38px;display:grid;place-items:center;background:linear-gradient(145deg,#0876b9,#27a9bd);color:white;border-radius:12px;font-weight:800;font-size:1.2rem;box-shadow:0 5px 13px #0876b933}.brand{font-weight:750;font-size:1rem;color:var(--navy);margin:0}.brand-sub{font-size:.64rem;letter-spacing:.10em;color:#748394;font-weight:700;margin:2px 0 0}
div[role="radiogroup"]>label{padding:7px 9px;border-radius:8px;transition:background .15s ease}
div[role="radiogroup"]>label:hover{background:#e7eef3}
.hero{position:relative;overflow:hidden;background:radial-gradient(ellipse at 92% 4%,#3bc1c4 0%,transparent 33%),linear-gradient(112deg,#102c4b 0%,#145b85 58%,#167b99 100%);border:0;border-radius:20px;padding:31px 35px;margin:0 0 23px;box-shadow:0 14px 34px #102c4b20}
.hero-kicker,.page-kicker{font-size:.68rem;text-transform:uppercase;letter-spacing:.14em;color:#bce8ec;font-weight:750}.hero-title{font-size:2.25rem;font-weight:760;color:#fff;margin:.42rem 0}.hero-copy{color:#e1f0f5;max-width:760px;margin:0;font-size:.98rem;line-height:1.6}
.pill{display:inline-block;background:#ffffff18;border:1px solid #ffffff3b;color:#fff;border-radius:99px;padding:6px 11px;font-size:.73rem;margin-top:14px}
.page-kicker{display:flex;align-items:center;gap:9px;background:linear-gradient(100deg,#102c4b,#146b91);color:#e7f5fa;border-radius:12px;padding:14px 17px;margin:2px 0 22px;box-shadow:0 5px 15px #102c4b12}.page-kicker:before{content:"I";width:26px;height:26px;border-radius:8px;display:grid;place-items:center;background:#ffffff21;font-weight:800;color:white}
.section-intro{color:#687b8e;font-size:.93rem;margin-top:-.45rem;margin-bottom:1rem;line-height:1.5}
div[data-testid="stMetric"]{background:white;border:1px solid var(--line);border-radius:14px;padding:16px 18px;box-shadow:0 5px 14px #15385b0b;transition:transform .18s ease,box-shadow .18s ease}div[data-testid="stMetric"]:hover{transform:translateY(-2px);box-shadow:0 9px 20px #15385b15}
div[data-testid="stMetricLabel"]{color:#687b8e}
.fact-card{height:100%;background:#fff;border:1px solid var(--line);border-radius:12px;padding:15px 16px;margin:0 0 10px;box-shadow:0 2px 6px #15385b06}
.fact-label{font-size:.7rem;text-transform:uppercase;letter-spacing:.08em;color:#708296;font-weight:700}.fact-title{font-weight:700;color:var(--navy);margin:.4rem 0}.fact-copy{font-size:.9rem;color:#586b7d;line-height:1.5}
.network-card{height:100%;min-height:142px;background:linear-gradient(145deg,#fff,#f8fbfd);border:1px solid var(--line);border-radius:14px;padding:16px 17px;margin:0 0 12px;box-shadow:0 4px 12px #15385b08}.network-card h4{font-size:1rem;color:var(--navy);margin:0 0 9px}.network-card p{font-size:.85rem;line-height:1.48;color:#586b7d;margin:0}
.source-strip{background:#eff5f7;border-left:3px solid var(--teal);border-radius:0 9px 9px 0;padding:11px 14px;color:#526779;font-size:.84rem;margin:9px 0 16px}
div.stButton>button[kind="primary"]{background:var(--blue);border:0;border-radius:8px;font-weight:650}
div[data-testid="stLinkButton"]>a{border-radius:8px}
div[data-testid="stDataFrame"]{border:1px solid var(--line);border-radius:10px;overflow:hidden;background:white}
div[data-testid="stTabs"] button[role="tab"]{font-weight:600}
@media(max-width:700px){.block-container{padding:1rem 1rem 2rem}.hero{padding:20px}.hero-title{font-size:1.65rem}div[data-testid="stMetric"]{padding:12px}}
</style>
""", unsafe_allow_html=True)

company = load_json("company.json", {})
leaders = load_table("leadership.csv")
founders = load_table("founders.csv")
locations = load_table("locations.csv")
relationships = load_table("relationships.csv")
investors = load_table("investors.csv")
raw = load_table("raw_records.csv")
status = load_json("pipeline_status.json", {})
references = load_json("references.json", [])

PAGES = ["Overview", "People", "Global network", "Analytics", "Data workflow"]

def leadership_category(title: str) -> str:
    value = str(title).casefold()
    if "independent director" in value:
        return "Independent director"
    if "director" in value or "chairman" in value:
        return "Other board member"
    if any(word in value for word in ["chief", "ceo", "cfo", "cto", "evp", "executive", "president", "global head"]):
        return "Executive"
    return "Other leadership"

def job_family(title: str) -> str:
    value = str(title).casefold()
    if any(term in value for term in ["chief executive", "ceo designate", "managing director"]):
        return "Executive leadership"
    groups = [
        (["independent director", "chairman", "vice chairman", "director"], "Board and governance"),
        (["finance", "financial", "cfo", "treasury", "tax"], "Finance"),
        (["human resources", "chief human", "people"], "HR and people"),
        (["legal", "compliance"], "Legal and compliance"),
        (["delivery"], "Delivery"),
        (["banking"], "Banking and financial services"),
        (["manufacturing"], "Manufacturing"),
        (["chief technology officer", "cto"], "Technology and AI"),
        (["communications", "media", "technology"], "Communications, media and technology"),
        (["consumer", "retail", "logistics", "cpg"], "Consumer, retail and logistics"),
        (["strategy", "planning", "operations"], "Strategy and operations"),
        (["energy", "utilities", "resources"], "Energy and utilities"),
        (["marketing"], "Marketing"),
    ]
    for terms, label in groups:
        if any(term in value for term in terms):
            return label
    return "Other executive leadership"

def service_group(name: str) -> str:
    value = str(name).casefold()
    if any(term in value for term in ["topaz", "data and ai", "applied ai", "generative ai"]): return "AI and data"
    if "cobalt" in value or "cloud" in value: return "Cloud"
    if "aster" in value: return "Digital experience"
    if "cyber" in value: return "Cybersecurity"
    if "engineering" in value: return "Engineering"
    if "consult" in value: return "Consulting"
    if "business process" in value: return "Business process management"
    return "Other services"
with st.sidebar:
    st.markdown('<div class="brand-row"><div class="brand-mark">I</div><div><p class="brand">Infosys Intelligence</p><p class="brand-sub">INFOSYS LIMITED · STAGE-X</p></div></div>', unsafe_allow_html=True)
    st.divider()
    page = st.radio("Explore", PAGES, label_visibility="collapsed")
    st.divider()
    st.markdown("**Collection status**")
    last_run=str(status.get('completed_at','Not run')).split('T')[0]
    st.caption(f"Last run · {last_run}")
    succeeded = int(status.get("sources_succeeded", 0) or 0)
    st.caption(f"Live sources reached · {succeeded}/{status.get('sources_attempted', 0)}")
    if st.button("↻ Refresh public sources", type="primary", use_container_width=True):
        with st.spinner("Checking robots.txt and requesting public Infosys pages…"):
            try:
                result = refresh_pipeline()
                st.session_state["refresh_notice"] = ("Refresh could not reach the public pages. The dated reviewed snapshot remains available." if not result.get("sources_succeeded") else "Refresh completed. Review the collection log and validation results.")
                st.rerun()
            except Exception as exc:
                st.error(f"Refresh failed: {exc}")
    st.caption("This collector respects robots.txt and server access controls.")
    st.divider()
    with st.expander("Official company links"):
        st.markdown("[Website](https://www.infosys.com/) · [LinkedIn](https://www.linkedin.com/company/infosys/) · [YouTube](https://www.youtube.com/user/infosys) · [X](https://x.com/Infosys)")

if page == "Overview":
    st.markdown(f'<section class="hero"><div class="hero-kicker">Company research · Bengaluru, India</div><div class="hero-title">Infosys Limited</div><p class="hero-copy">Company profile, leadership and public information from reviewed sources.</p><span class="pill">Snapshot · {company.get("snapshot_date", "date not recorded")}</span></section>', unsafe_allow_html=True)
else:
    st.markdown(f'<div class="page-kicker">Infosys Limited &nbsp; / &nbsp; {page}</div>', unsafe_allow_html=True)
if "refresh_notice" in st.session_state:
    st.info(st.session_state.pop("refresh_notice"))
if page == "Overview" and company.get("data_note"):
    st.caption(f"Source-reviewed snapshot · {company.get('snapshot_date','date not recorded')} · Automated access to Infosys pages returned HTTP 403 on the last refresh.")

if page == "Overview":
    st.subheader("Company at a glance")
    st.markdown('<p class="section-intro">Key profile facts, offerings and the sources behind this research snapshot.</p>', unsafe_allow_html=True)
    k1,k2,k3,k4=st.columns(4)
    k1.metric("Founded",company.get("founded","—"))
    k2.metric("Headquarters", "Bengaluru")
    k2.caption("Karnataka, India")
    k3.metric("Countries present",company.get("countries_present","59"))
    k4.metric("Global locations",company.get("global_locations","290"))
    l,r=st.columns([1.35,1])
    with l:
        st.markdown("### Profile")
        st.write(company.get("description","Company description unavailable."))
        st.markdown(f"**Industry:** {company.get('industry','Technology services and consulting')}")
        st.markdown(f"**Official website:** [{company.get('website','www.infosys.com')}]({company.get('website_url','https://www.infosys.com/')})")
        st.markdown(f"**Company history:** [Read official history ↗](https://www.infosys.com/about/history.html)")
        st.markdown(f"**Source:** [Infosys About Us ↗]({company.get('source_url','https://www.infosys.com/about/')})")
    with r:
        st.markdown("### Business and offerings")
        services=company.get("services",[])
        if services:
            for i in range(0,len(services),2):
                cols=st.columns(2)
                for col,service in zip(cols,services[i:i+2]):
                    with col: st.markdown(f'<div class="fact-card"><div class="fact-title">{service}</div><div class="fact-copy">Official Infosys offering</div></div>',unsafe_allow_html=True)
        st.markdown("[Browse official services ↗](https://www.infosys.com/services.html)")
    st.caption("Board members and founders are under **People**. Office locations and subsidiaries are under **Global network**.")

elif page == "People":
    st.subheader("People")
    leaders_tab,founders_tab=st.tabs(["Leadership","Founders"])
    with leaders_tab:
        st.markdown('<p class="section-intro">Search by name and filter by role. Each profile links to its official Infosys biography.</p>',unsafe_allow_html=True)
        if leaders.empty: st.info("No leadership records found. Try a source refresh.")
        else:
            search_col,filter_col=st.columns([2,1])
            query=search_col.text_input("Search people",placeholder="Name or role")
            role_filter=filter_col.selectbox("Role type",["All roles","Executive","Independent director","Other board member","Other leadership"])
            view=leaders.copy()
            if query: view=view[view.astype(str).apply(lambda col:col.str.contains(query,case=False,na=False)).any(axis=1)]
            view=view[view["designation"].map(leadership_category).eq(role_filter)] if role_filter!="All roles" else view
            st.caption(f"Showing {len(view)} of {len(leaders)} leadership records")
            for start in range(0,len(view),3):
                cols=st.columns(3)
                for col,(_,row) in zip(cols,view.iloc[start:start+3].iterrows()):
                    with col:
                        st.markdown(f'<div class="fact-card"><div class="fact-label">{row.get("designation","")}</div><div class="fact-title">{row.get("name","")}</div></div>',unsafe_allow_html=True)
                        if row.get("profile_url") and str(row["profile_url"]).startswith("http"):
                            st.link_button("View official bio",row["profile_url"],use_container_width=True)
                        else:
                            st.caption("Background: Not collected")
                        with st.expander("Sources and profile details"):
                            st.write("**Background:** Open the official biography above for career information." if row.get("profile_url") else "**Background:** Not collected")
                            linkedin=row.get("linkedin_url") or "Not collected"
                            if str(linkedin).startswith("http"):
                                st.markdown(f"**LinkedIn:** [Open profile]({linkedin})")
                            else:
                                st.write(f"**LinkedIn:** {linkedin}")
                            source=row.get("source_url")
                            if source:
                                st.markdown(f"**Source used:** [Open source page]({source})")
                            note=row.get("source_note")
                            if note and row.get("name")=="Arun Hoskere":
                                st.caption(note)
                                comparison=row.get("comparison_source_url")
                                if comparison: st.markdown(f"[Compare with FY2025–26 annual report]({comparison})")
            st.info("CTO: Mohammed Rafee Tarafdar is included with his Infosys profile. COO: no current Infosys Limited COO title was found in the current Executive Committee directory or the FY2025–26 senior-management report. COO titles at subsidiaries are separate.")
            st.caption("[Executive Committee source](https://www.infosys.com/about/management-profiles/executive-committee.html) · [FY2025–26 senior-management report](https://www.infosys.com/investors/reports-filings/annual-report/annual/documents/infosys-ar-26.pdf#page=117)")
    with founders_tab:
        st.write("Infosys was founded in Pune in 1981 by N. R. Narayana Murthy and six fellow software professionals.")
        if not founders.empty:
            st.dataframe(founders[["name","role"]],width="stretch",hide_index=True)
        st.markdown("[Official founders page ↗](https://www.infosys.com/about/management-profiles/founders.html)")

elif page == "Global network":
    st.subheader("Global network")
    locations_tab,entities_tab,investors_tab=st.tabs(["Office locations","Subsidiaries and partners","Major shareholders"])
    with locations_tab:
        st.markdown('<p class="section-intro">Infosys reports 290 locations in 59 countries as of 31 March 2026. The table is a sample of listed cities.</p>',unsafe_allow_html=True)
        a,b=st.columns(2); a.metric("Locations reported",company.get("global_locations","290")); b.metric("Countries reported",company.get("countries_present","59"))
        if not locations.empty:
            st.dataframe(locations,width="stretch",hide_index=True,column_config={"source_url":st.column_config.LinkColumn("Source")})
            st.caption(f"These {len(locations)} city rows are a sample, not a complete distribution of the reported 290 locations.")
        st.markdown("[Official locations report ↗](https://www.infosys.com/investors/reports-filings/documents/global-presence2026.pdf)")
    with entities_tab:
        st.markdown('<p class="section-intro">Selected subsidiaries and strategic alliances verified from Infosys public pages. This is a sample, not a complete legal-entity or partner register.</p>',unsafe_allow_html=True)
        if relationships.empty: st.info("No company-network records are available.")
        else:
            for rel_type, records in relationships.groupby("relationship_type", sort=False):
                st.markdown(f"#### {rel_type}")
                card_cols=st.columns(3)
                for index, record in enumerate(records.to_dict(orient="records")):
                    with card_cols[index % 3]:
                        st.markdown(f'<div class="network-card"><h4>{record["organization"]}</h4><p>{record["description"]}</p></div>',unsafe_allow_html=True)
                        st.markdown(f'[View official source ↗]({record["source_url"]})')
                if rel_type == "Subsidiary": st.caption("Infosys reported 30 direct and 84 step-down subsidiaries at 31 March 2026; listed rows are selected examples.")
        st.markdown("[Official subsidiaries page ↗](https://www.infosys.com/about/subsidiaries.html) · [Official alliances and partnerships ↗](https://www.infosys.com/about/alliances.html)")
    with investors_tab:
        st.markdown('<p class="section-intro">Public shareholders above 1% listed in the FY2025–26 annual report.</p>',unsafe_allow_html=True)
        st.caption("The report's table covers non-promoter, non-ADR holders and is dated 31 March 2026. It is a dated snapshot, not a live holdings feed.")
        if investors.empty: st.info("Major shareholder records have not been loaded.")
        else:
            st.dataframe(investors,width="stretch",hide_index=True,column_config={"holding_percent":st.column_config.NumberColumn("Holding (%)",format="%.2f"),"shares_held":st.column_config.NumberColumn("Shares held",format="%d"),"source_url":st.column_config.LinkColumn("Source")})
        st.markdown("[Annual-report shareholder table ↗](https://www.infosys.com/investors/reports-filings/annual-report/annual/documents/infosys-ar-26.pdf#page=123)")

elif page == "Analytics":
    st.subheader("Analytics")
    st.markdown('<p class="section-intro">Charts summarize the records and offerings in this project dataset. They are not company-wide staffing, revenue, or market-share totals.</p>',unsafe_allow_html=True)
    if not leaders.empty:
        role=leaders.copy(); role["category"]=role["designation"].fillna("Unspecified").map(lambda x:"Independent directors" if "independent director" in x.lower() else ("Executive leadership" if any(k in x.lower() for k in ["chief","ceo","executive","president","evp","global head"]) else "Other board roles"))
        counts=role.groupby("category",as_index=False).size().sort_values("size",ascending=False)
        counts["legend_label"]=counts.apply(lambda row:f"{row['category']} · {row['size']}",axis=1)
        fig=px.pie(counts,names="legend_label",values="size",hole=.58,title="Leadership records by role category",color_discrete_sequence=["#1769aa","#30a8ad","#93a4b8"])
        fig.update_traces(textinfo="none",hovertemplate="%{label}<extra></extra>")
        fig.update_layout(paper_bgcolor="white",showlegend=True,legend_title_text="Role · records",legend=dict(orientation="h",y=-.08,x=0),margin=dict(t=60,b=25))
        st.plotly_chart(fig,width="stretch")
        st.markdown("#### Leadership by business function")
        leadership_groups=leaders.assign(function=leaders["designation"].map(job_family)).groupby("function",as_index=False).size().sort_values("size",ascending=False)
        function_fig=px.bar(leadership_groups,x="function",y="size",text="size",title="Leadership records by grouped function",color="function",color_discrete_sequence=["#1769aa","#30a8ad","#93a4b8"])
        function_fig.update_layout(showlegend=False,xaxis_title="Grouped function",yaxis_title="Records",plot_bgcolor="white",paper_bgcolor="white",xaxis_tickangle=-25,margin=dict(t=55,b=65))
        st.plotly_chart(function_fig,width="stretch")
    if not locations.empty:
        geo=locations.groupby("country",as_index=False).size().sort_values("size",ascending=False)
        geo_fig=px.bar(geo,x="country",y="size",text="size",title="Sample office records by country · sample only",color="country",color_discrete_sequence=["#1769aa","#30a8ad","#93a4b8"])
        geo_fig.update_layout(showlegend=False,xaxis_title="Country",yaxis_title="Rows in office sample",plot_bgcolor="white",paper_bgcolor="white",margin=dict(t=55,b=20))
        st.markdown("#### Office location sample")
        st.caption(f"Counts here come from {len(locations)} named city rows only; they are not the full company-wide totals.")
        st.plotly_chart(geo_fig,width="stretch")
    services=company.get("services",[])
    if services:
        business=pd.DataFrame({"Offering":services})
        business["Business category"]=business["Offering"].map(service_group)
        business_counts=business.groupby("Business category",as_index=False).size().sort_values("size",ascending=False)
        st.markdown("#### Industry and business categories")
        st.caption("Counts are the number of named service offerings grouped into each category; they do not show revenue or market share.")
        business_fig=px.bar(business_counts,x="Business category",y="size",text="size",title="Infosys offerings by business category",color="Business category",color_discrete_sequence=["#1769aa","#30a8ad","#93a4b8"])
        business_fig.update_layout(showlegend=False,xaxis_title="Business category",yaxis_title="Named offerings",plot_bgcolor="white",paper_bgcolor="white",xaxis_tickangle=-20,margin=dict(t=55,b=60))
        st.plotly_chart(business_fig,width="stretch")

else:
    st.subheader("Data workflow")
    st.markdown('<p class="section-intro">Collection status, data checks, sources and downloads.</p>',unsafe_allow_html=True)
    checks=validate_records(company,leaders.to_dict(orient="records"),founders.to_dict(orient="records"),locations.to_dict(orient="records"),relationships.to_dict(orient="records"),investors.to_dict(orient="records"))
    validation_summary=f"{sum(1 for check in checks if check['passed'])}/{len(checks)} checks passed"
    a,b,c=st.columns(3); a.metric("Source URLs attempted",status.get("sources_attempted",0)); b.metric("Live source requests succeeded",status.get("sources_succeeded",0)); c.metric("Rows from last automated run",status.get("records_collected",0))
    st.markdown(f"**Last run:** {status.get('completed_at','Not run')}  \n**Processing mode:** {status.get('ai_mode','Rule-based extraction')}  \n**Current dataset validation:** {validation_summary}")
    if status.get("errors"):
        has_403=any("403" in error for error in status["errors"])
        access_note="Infosys returned HTTP 403 (access forbidden) to the attempted Requests pages." if has_403 else "The attempted public pages could not be reached during this run."
        st.warning(f"**Fresh collection unavailable.** {access_note} This run added **{status.get('records_collected',0)} fresh records**. The tables elsewhere on this site show the saved, source-reviewed dataset (snapshot dated {company.get('snapshot_date','date not recorded')}), so those rows are not new results from this run.")
        with st.expander("Details about the failed refresh"):
            for error in status["errors"]: st.write(f"- {error}")
    st.markdown("### Validation checks")
    st.dataframe(pd.DataFrame(checks),width="stretch",hide_index=True)
    st.markdown("### Browse and export datasets")
    tables={"Leadership":leaders,"Founders":founders,"Global locations sample":locations,"Company network":relationships,"Major shareholders":investors,"Raw extracted records":raw}
    selected=st.selectbox("Dataset",list(tables))
    frame=tables[selected]
    if frame.empty: st.info(f"{selected} has no rows in the current dataset.")
    else:
        q=st.text_input("Filter records",placeholder="Search any field")
        filtered=frame
        if q: filtered=frame[frame.astype(str).apply(lambda col:col.str.contains(q,case=False,na=False)).any(axis=1)]
        st.caption(f"Showing {len(filtered)} of {len(frame)} rows")
        st.dataframe(filtered,width="stretch",hide_index=True)
        stem=selected.lower().replace(" ","_")
        st.download_button("Download CSV",filtered.to_csv(index=False).encode("utf-8-sig"),file_name=f"{stem}.csv",mime="text/csv")
        st.download_button("Download JSON",filtered.to_json(orient="records",indent=2,force_ascii=False).encode("utf-8"),file_name=f"{stem}.json",mime="application/json")
    with st.expander("Methodology and known limitations"):
        st.markdown("""
**Collection:** Requests and BeautifulSoup target a small set of public Infosys pages. The collector checks `robots.txt`, keeps source URLs and timestamps, and does not bypass blocks. Infosys currently returns HTTP 403 to the tested Requests collector, so the dated source-reviewed snapshot is retained.

**Processing:** Pandas cleans, deduplicates and stores CSV/JSON. Validation checks required profile fields, source links and duplicate leadership identities. AI extraction is optional and source-bounded; deterministic processing remains the default and no AI-generated claim is presented as evidence.

**Interpretation:** Office rows are a documented sample. The annual-report totals (290 locations / 59 countries at 31 March 2026) are company-reported totals, not calculated from the sample.
""")
    st.markdown("### Sources and AI")
    st.write("AI-assisted extraction is optional; the default uses deterministic parsing. Claude and Codex assisted with development. Extracted facts remain linked to their public sources.")
    if references:
        st.dataframe(pd.DataFrame(references),width="stretch",hide_index=True,column_config={"url":st.column_config.LinkColumn("Source")})
    if status.get("sources"):
        with st.expander("Latest refresh log"):
            st.dataframe(pd.DataFrame(status["sources"]),width="stretch",hide_index=True,column_config={"url":st.column_config.LinkColumn("Source")})

st.divider()
st.caption("Infosys Company Intelligence · Educational research project · Public information with source attribution")
