from src.ai.clustering import cluster_incidents
from src.ai.duplicates import find_duplicate_candidates
import streamlit as st
import pandas as pd
from src.db import init_db, save_reports, get_reports, report_count
from src.data.nyc311 import fetch_nyc311
from src.ai.correlation import find_related_reports
from src.ai.text import make_text, classify_priority
from src.ai.risk_scoring import calculate_risk_score
from src.ai.advanced_search import filter_reports
from src.db import (
    save_duplicate_review,
    get_duplicate_review,
    get_duplicate_reviews,
    duplicate_review_count
)
from src.ai.analytics import (
    prepare_analytics_dataframe,
    get_incident_trends,
    get_top_locations,
    get_top_categories,
    get_priority_distribution,
    detect_incident_spikes,
)
from src.ai.alerts import generate_smart_alerts
from src.ai.reports import (
    prepare_report_dataframe,
    export_to_csv,
    export_to_pdf,
)



st.set_page_config(
    page_title="ATHAR AI | Incident Intelligence",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

:root {
    --athar-bg: #080D19;
    --athar-panel: #101A2B;
    --athar-panel-2: #142238;
    --athar-border: rgba(148, 163, 184, .16);
    --athar-text: #E8EEF8;
    --athar-muted: #91A2BA;
    --athar-blue: #4F8CFF;
    --athar-purple: #8B5CF6;
}

.stApp {
    background:
        radial-gradient(circle at 78% 0%, rgba(79,140,255,.12), transparent 28%),
        radial-gradient(circle at 8% 18%, rgba(139,92,246,.09), transparent 24%),
        var(--athar-bg);
    color: var(--athar-text);
    font-family: 'Inter', sans-serif;
}
.block-container {
    max-width: 1500px;
    padding-top: 2.1rem;
    padding-bottom: 3rem;
}
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #101A2B 0%, #0B1322 100%);
    border-right: 1px solid var(--athar-border);
}
[data-testid="stSidebar"] > div {
    padding: 1.4rem 1rem 2rem 1rem;
}
[data-testid="stSidebar"] h1 {
    color: #FFFFFF !important;
    font-size: 1.55rem !important;
    font-weight: 800 !important;
    letter-spacing: -.6px;
}
[data-testid="stSidebar"] [data-testid="stRadio"] > label {
    color: var(--athar-muted);
    font-size: .78rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: .12em;
}
[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] {
    gap: .32rem;
}
[data-testid="stSidebar"] [data-testid="stRadio"] label {
    border: 1px solid transparent;
    border-radius: 10px;
    padding: .52rem .68rem;
    transition: all .18s ease;
}
[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
    background: rgba(79,140,255,.10);
    border-color: rgba(79,140,255,.22);
}
[data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) {
    background: linear-gradient(100deg, rgba(79,140,255,.22), rgba(139,92,246,.14));
    border-color: rgba(96,165,250,.36);
}

/* Main navigation: horizontal, scrollable pill-style menu */
div[data-testid="stRadio"] > div[role="radiogroup"] {
    display: flex;
    flex-direction: row;
    flex-wrap: nowrap;
    gap: .35rem;
    overflow-x: auto;
    overflow-y: hidden;
    white-space: nowrap;
    padding: .45rem .25rem .75rem .25rem;
    scrollbar-width: thin;
}
div[data-testid="stRadio"] > div[role="radiogroup"] > label {
    flex: 0 0 auto;
    border: 1px solid var(--athar-border);
    border-radius: 999px;
    background: rgba(16,26,43,.78);
    padding: .48rem .85rem;
    transition: all .18s ease;
}
div[data-testid="stRadio"] > div[role="radiogroup"] > label:hover {
    border-color: rgba(96,165,250,.45);
    background: rgba(79,140,255,.12);
}
div[data-testid="stRadio"] > div[role="radiogroup"] > label:has(input:checked) {
    background: linear-gradient(100deg, #3478F6, #7655E8);
    border-color: rgba(147,197,253,.35);
}
h1, h2, h3 {
    color: #F8FAFC !important;
    font-weight: 750 !important;
    letter-spacing: -.035em;
}
h1 { font-size: 2rem !important; }
h2 { font-size: 1.45rem !important; }
h3 { font-size: 1.12rem !important; }
p, label, .stMarkdown { color: var(--athar-text); }
[data-testid="stMetric"] {
    background: linear-gradient(145deg, rgba(20,34,56,.96), rgba(15,25,42,.96));
    border: 1px solid var(--athar-border);
    border-radius: 16px;
    padding: 17px 18px;
    box-shadow: 0 10px 28px rgba(0,0,0,.12);
}
[data-testid="stMetricLabel"] { color: #9DB2D0 !important; }
[data-testid="stMetricValue"] { color: #FFFFFF !important; font-weight: 750; }
[data-testid="stMetricDelta"] { font-size: .78rem; }
.stButton > button, .stDownloadButton > button, button[kind="primary"] {
    background: linear-gradient(100deg, #3478F6, #7655E8);
    color: #FFFFFF !important;
    border: 1px solid rgba(147,197,253,.18);
    border-radius: 10px;
    min-height: 42px;
    font-weight: 650;
    transition: transform .16s ease, filter .16s ease, box-shadow .16s ease;
}
.stButton > button:hover, .stDownloadButton > button:hover {
    filter: brightness(1.12);
    transform: translateY(-1px);
    box-shadow: 0 8px 22px rgba(79,140,255,.18);
}
div[data-testid="stDataFrame"], div[data-testid="stTable"] {
    border: 1px solid var(--athar-border);
    border-radius: 12px;
    overflow: hidden;
}
div[data-testid="stExpander"] {
    background: rgba(16,26,43,.62);
    border: 1px solid var(--athar-border);
    border-radius: 12px;
}
div[data-testid="stAlert"] { border-radius: 12px; }
.stTextInput input, .stTextArea textarea, .stSelectbox div[data-baseweb="select"] > div,
.stNumberInput input {
    background: #111D30 !important;
    border-color: var(--athar-border) !important;
    border-radius: 10px !important;
    color: #F8FAFC !important;
}
hr { border-color: var(--athar-border); }
.athar-eyebrow {
    color: #83B5FF;
    font-size: .76rem;
    font-weight: 800;
    letter-spacing: .16em;
    text-transform: uppercase;
    margin-bottom: .35rem;
}
.athar-hero {
    background: linear-gradient(115deg, rgba(25,48,82,.94), rgba(34,28,70,.82));
    border: 1px solid rgba(125,164,255,.22);
    border-radius: 20px;
    padding: 1.55rem 1.7rem;
    margin: .2rem 0 1.3rem 0;
    box-shadow: 0 18px 45px rgba(0,0,0,.16);
}
.athar-hero h2 { margin: .15rem 0 .45rem 0; font-size: 1.8rem !important; }
.athar-hero p { color: #B8C8E0; margin: 0; }
.athar-section-note { color: var(--athar-muted); font-size: .9rem; }
@media (max-width: 768px) {
    .block-container { padding-left: 1rem; padding-right: 1rem; }
    h1 { font-size: 1.6rem !important; }
}
</style>
""", unsafe_allow_html=True)

init_db()

st.sidebar.markdown(
    """
    <div style="padding: .3rem .25rem 1rem .25rem;">
      <div style="font-size:.72rem;letter-spacing:.2em;color:#83B5FF;font-weight:800;">INTELLIGENCE PLATFORM</div>
      <div style="font-size:1.55rem;font-weight:850;color:#FFFFFF;margin-top:.25rem;">ATHAR <span style="color:#8B9CFF;">AI</span></div>
      <div style="font-size:.82rem;color:#91A2BA;">أثــر · Every report matters</div>
    </div>
    """,
    unsafe_allow_html=True
)
language = st.sidebar.radio("Language / اللغة", ["English", "العربية"], horizontal=True)
ar = language == "العربية"

pages = [
    "Overview",
    "Live Data",
    "Submit Report",
    "Incident Intelligence",
    "Incident Clustering",
    "Duplicate Detection",
    "Investigation & Timeline",
    "Risk Assessment",
    "Incident Analytics",
    "Smart Alerts",
    "Advanced Search",
    "Reports & Export",
]
page_labels_en = {
    "Overview": "◈  Overview",
    "Live Data": "◉  Live Data",
    "Submit Report": "＋  Submit Report",
    "Incident Intelligence": "⌁  Incident Intelligence",
    "Incident Clustering": "▦  Incident Clustering",
    "Duplicate Detection": "⧉  Duplicate Detection",
    "Investigation & Timeline": "◎  Investigation & Timeline",
    "Risk Assessment": "◈  Risk Assessment",
    "Incident Analytics": "▥  Incident Analytics",
    "Smart Alerts": "♢  Smart Alerts",
    "Advanced Search": "⌕  Advanced Search",
    "Reports & Export": "⇩  Reports & Export",
}
page_labels_ar = {
    "Overview": "◈  الرئيسية",
    "Live Data": "◉  البيانات العامة",
    "Submit Report": "＋  إضافة بلاغ",
    "Incident Intelligence": "⌁  تحليل الحوادث",
    "Incident Clustering": "▦  تجميع الحوادث",
    "Duplicate Detection": "⧉  اكتشاف التكرار",
    "Investigation & Timeline": "◎  التحقيق والتسلسل الزمني",
    "Risk Assessment": "◈  تقييم الخطورة",
    "Incident Analytics": "▥  تحليلات الحوادث",
    "Smart Alerts": "♢  التنبيهات الذكية",
    "Advanced Search": "⌕  البحث المتقدم",
    "Reports & Export": "⇩  التقارير والتصدير",
}
st.sidebar.markdown("---")
st.sidebar.caption("ATHAR AI · Prototype build")

st.markdown(
    f'<div class="athar-eyebrow">{"التنقل الرئيسي" if ar else "MAIN NAVIGATION"}</div>',
    unsafe_allow_html=True
)
page = st.radio(
    "Navigate",
    pages,
    format_func=lambda value: (page_labels_ar if ar else page_labels_en)[value],
    horizontal=True,
    label_visibility="collapsed",
    key="athar_page_navigation",
)
st.markdown("---")

reports = get_reports()
total = len(reports)
critical = sum(1 for r in reports if r["priority"] == "Critical")
related = sum(1 for r in reports if r["related_to"])

st.markdown(
    f'<div class="athar-eyebrow">{"منصة ذكاء الحوادث" if ar else "INCIDENT INTELLIGENCE PLATFORM"}</div>',
    unsafe_allow_html=True
)
st.title("ATHAR AI — ذكاء الحوادث" if ar else "ATHAR AI — Incident Intelligence")
st.caption("كل بلاغ مهم، وكل علاقة لها معنى." if ar else "Every report matters. Every connection counts.")

if page == "Overview":
    st.markdown(
        f"""
        <div class="athar-hero">
          <div class="athar-eyebrow">{"لوحة التحكم" if ar else "COMMAND CENTER"}</div>
          <h2>{"مرحبًا بك في ATHAR AI" if ar else "See the signals. Understand the incidents."}</h2>
          <p>{"منصة موحدة لتحليل البلاغات واكتشاف العلاقات ودعم اتخاذ القرار." if ar else "A unified workspace to explore reports, discover relationships, and support informed decisions."}</p>
        </div>
        """,
        unsafe_allow_html=True
    )
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Total Reports" if not ar else "إجمالي البلاغات", total)
    k2.metric("Critical Priority" if not ar else "أولوية حرجة", critical)
    k3.metric("Linked Reports" if not ar else "بلاغات مرتبطة", related)
    k4.metric("Duplicate Reviews" if not ar else "مراجعات التكرار", duplicate_review_count())
    st.divider()
    left, right = st.columns([1.35, 1])
    with left:
        st.subheader("Recent Reports" if not ar else "أحدث البلاغات")
        if reports:
            overview_df = pd.DataFrame(reports)
            overview_cols = [c for c in ["id", "created_at", "description", "category", "location", "priority", "status"] if c in overview_df.columns]
            st.dataframe(overview_df[overview_cols].head(8), use_container_width=True, hide_index=True)
        else:
            st.info("No reports yet. Import public data or submit a report." if not ar else "لا توجد بلاغات حتى الآن. استورد بيانات أو أضف بلاغًا.")
    with right:
        st.subheader("Priority Snapshot" if not ar else "ملخص الأولويات")
        priority_counts = pd.Series([str(r.get("priority") or "Unknown") for r in reports]).value_counts()
        if not priority_counts.empty:
            st.bar_chart(priority_counts)
        else:
            st.info("Priority distribution will appear when reports are available." if not ar else "سيظهر توزيع الأولويات عند توفر البلاغات.")
    st.caption("ATHAR AI is a decision-support prototype. Similarity, risk scores, and alerts require human interpretation." if not ar else "ATHAR AI نموذج أولي لدعم القرار. نتائج التشابه وتقييم الخطورة والتنبيهات تحتاج إلى مراجعة بشرية.")



if page == "Investigation & Timeline":
    st.subheader(
        "Incident Investigation & Timeline"
        if not ar else
        "التحقيق في الحوادث والتسلسل الزمني"
    )

    st.write(
        "Select a report to investigate its potentially related reports, "
        "review decisions, and chronological activity."
        if not ar else
        "اختر بلاغًا لعرض البلاغات المرتبطة به المحتملة وقرارات المراجعة "
        "والتسلسل الزمني للأحداث."
    )

    investigation_records = get_reports()

    if not investigation_records:
        st.info(
            "No reports are available yet. Import public data or submit a report."
            if not ar else
            "لا توجد بلاغات حتى الآن. استورد بيانات أو أضف بلاغًا جديدًا."
        )
    else:
        report_by_id = {
            int(record["id"]): record
            for record in investigation_records
        }

        report_ids = sorted(report_by_id.keys(), reverse=True)

        selected_report_id = st.selectbox(
            "Select report to investigate / اختر رقم البلاغ",
            options=report_ids,
            format_func=lambda report_id: (
                f"#{report_id} — "
                f"{str(report_by_id[report_id].get('description', ''))[:85]}"
            ),
            key="investigation_selected_report"
        )

        selected_report = report_by_id[int(selected_report_id)]
        all_matches = st.session_state.get("matches", [])

        connected_matches = [
            match for match in all_matches
            if int(match.get("left_id", -1)) == int(selected_report_id)
            or int(match.get("right_id", -1)) == int(selected_report_id)
        ]

        related_report_ids = set()

        for match in connected_matches:
            left_id = int(match["left_id"])
            right_id = int(match["right_id"])

            related_id = (
                right_id
                if left_id == int(selected_report_id)
                else left_id
            )

            if related_id in report_by_id:
                related_report_ids.add(related_id)

        investigation_ids = {int(selected_report_id)} | related_report_ids

        investigation_items = [
            report_by_id[report_id]
            for report_id in investigation_ids
            if report_id in report_by_id
        ]

        st.divider()

        st.markdown(
            f"### {'Selected report' if not ar else 'البلاغ المحدد'} "
            f"#{selected_report_id}"
        )

        info1, info2, info3 = st.columns(3)

        info1.metric(
            "Priority" if not ar else "الأولوية",
            selected_report.get("priority") or "Unknown"
        )

        info2.metric(
            "Status" if not ar else "الحالة",
            selected_report.get("status") or "Unknown"
        )

        info3.metric(
            "Potential connections" if not ar else "الارتباطات المحتملة",
            len(related_report_ids)
        )

        detail_col1, detail_col2 = st.columns(2)

        with detail_col1:
            st.markdown("**Description / وصف البلاغ**")
            st.write(selected_report.get("description") or "No description")

            st.markdown("**Category / التصنيف**")
            st.write(selected_report.get("category") or "Not available")

        with detail_col2:
            st.markdown("**Location / الموقع**")
            st.write(selected_report.get("location") or "Not available")

            st.markdown("**Created at / تاريخ الإنشاء**")
            st.write(selected_report.get("created_at") or "Not available")

        st.divider()

        st.subheader(
            "Related reports"
            if not ar else
            "البلاغات المرتبطة المحتملة"
        )

        if connected_matches and related_report_ids:
            related_rows = []

            for match in connected_matches:
                left_id = int(match["left_id"])
                right_id = int(match["right_id"])

                related_id = (
                    right_id
                    if left_id == int(selected_report_id)
                    else left_id
                )

                if related_id not in report_by_id:
                    continue

                pair_review = get_duplicate_review(left_id, right_id)
                related_record = report_by_id[related_id]

                related_rows.append({
                    "Report ID": related_id,
                    "Correlation": (
                        f"{float(match.get('score', 0)) * 100:.1f}%"
                    ),
                    "_score": float(match.get("score", 0)),
                    "Priority": related_record.get("priority"),
                    "Status": related_record.get("status"),
                    "Location": related_record.get("location"),
                    "Duplicate review": (
                        pair_review["decision"]
                        if pair_review else "Not reviewed"
                    )
                })

            if related_rows:
                related_df = pd.DataFrame(related_rows).sort_values(
                    "_score",
                    ascending=False
                ).drop(columns=["_score"])

                st.dataframe(
                    related_df,
                    use_container_width=True,
                    hide_index=True
                )
            else:
                st.info(
                    "No related report details are available in the current report set."
                    if not ar else
                    "لا تتوفر تفاصيل البلاغات المرتبطة ضمن مجموعة البلاغات الحالية."
                )
        else:
            st.info(
                "No correlation results are available for this report. Run AI correlation first."
                if not ar else
                "لا توجد نتائج ترابط لهذا البلاغ. شغّل تحليل الترابط أولًا."
            )

        st.divider()

        st.subheader(
            "Incident Timeline"
            if not ar else
            "التسلسل الزمني للبلاغات"
        )

        timeline_rows = []

        for record in investigation_items:
            record_id = int(record["id"])
            relation_score = None

            review_decision = (
                "Central report"
                if record_id == int(selected_report_id)
                else "Not reviewed"
            )

            if record_id != int(selected_report_id):
                matching_edges = [
                    match for match in connected_matches
                    if record_id in (
                        int(match["left_id"]),
                        int(match["right_id"])
                    )
                ]

                if matching_edges:
                    best_edge = max(
                        matching_edges,
                        key=lambda item: item.get("score", 0)
                    )

                    relation_score = (
                        f"{float(best_edge.get('score', 0)) * 100:.1f}%"
                    )

                    review = get_duplicate_review(
                        best_edge["left_id"],
                        best_edge["right_id"]
                    )

                    if review:
                        review_decision = review["decision"]

            timeline_rows.append({
                "Created at": record.get("created_at"),
                "Report ID": record_id,
                "Type": (
                    "Selected report"
                    if record_id == int(selected_report_id)
                    else "Related report"
                ),
                "Category": record.get("category"),
                "Priority": record.get("priority"),
                "Status": record.get("status"),
                "Location": record.get("location"),
                "Correlation": relation_score or "—",
                "Review": review_decision,
                "Description": record.get("description")
            })

        timeline_df = pd.DataFrame(timeline_rows)

        timeline_df["_sort_time"] = pd.to_datetime(
            timeline_df["Created at"],
            errors="coerce",
            utc=True
        )

        timeline_df = timeline_df.sort_values(
            "_sort_time",
            ascending=True,
            na_position="last"
        ).drop(columns=["_sort_time"])

        if not timeline_df.empty:
            st.dataframe(
                timeline_df,
                use_container_width=True,
                hide_index=True
            )

            st.caption(
                "Timeline order is based on each report's created_at value. "
                "Correlation scores indicate possible relationships, not proof "
                "that reports describe one confirmed incident."
                if not ar else
                "ترتيب الخط الزمني يعتمد على created_at لكل بلاغ. درجات الترابط "
                "تشير إلى علاقات محتملة وليست دليلًا قاطعًا على أنها حادثة واحدة."
            )

        with st.expander(
            "Show all reports in this investigation / عرض تفاصيل جميع البلاغات"
        ):
            for record in sorted(
                investigation_items,
                key=lambda item: str(item.get("created_at") or "")
            ):
                st.markdown(
                    f"**Report #{record['id']}** — "
                    f"{record.get('priority') or 'Unknown'} — "
                    f"{record.get('status') or 'Unknown'}"
                )

                st.write(record.get("description") or "No description")

                st.caption(
                    f"Created: {record.get('created_at') or 'Unknown'} | "
                    f"Location: {record.get('location') or 'Unknown'}"
                )

                st.divider()


if page == "Live Data":
    st.subheader("NYC 311 public service requests" if not ar else "بلاغات NYC 311 العامة")
    st.write(
        "Fetch a small, recent sample from the official NYC Open Data API. These are real public service requests, not emergency dispatch records."
        if not ar else
        "اسحب عينة حديثة من واجهة بيانات مدينة نيويورك الرسمية. هذه طلبات خدمة عامة منشورة وليست سجلات استجابة طوارئ."
    )
    limit = st.select_slider("Rows to fetch / عدد السجلات", options=[50, 100, 200, 300], value=100)
    if st.button("Fetch public data / جلب البيانات", type="primary"):
        with st.spinner("Fetching from NYC Open Data..."):
            try:
                incoming = fetch_nyc311(limit=limit)
                if incoming.empty:
                    st.warning("No rows returned. Try again later.")
                else:
                    save_reports(incoming.to_dict("records"))
                    st.success(f"Imported {len(incoming)} public reports.")
                    st.rerun()
            except Exception as e:
                st.error(f"Could not fetch data: {e}")

if page == "Submit Report":
    st.subheader("Create a report" if not ar else "إضافة بلاغ")
    with st.form("report_form"):
        description = st.text_area("Description / وصف البلاغ", placeholder="Example: Water leak near the main entrance...")
        location = st.text_input("Location / الموقع", placeholder="Building A / Street...")
        lang = st.selectbox("Language / اللغة", ["English", "Arabic", "Unknown"])
        submitted = st.form_submit_button("Analyze and save / تحليل وحفظ")
    if submitted:
        if not description.strip():
            st.warning("Please enter a description.")
        else:
            priority = classify_priority(description)
            save_reports([{
                "source": "manual",
                "external_id": None,
                "created_at": pd.Timestamp.utcnow().isoformat(),
                "description": description.strip(),
                "category": "User submitted",
                "location": location.strip(),
                "language": lang,
                "priority": priority,
                "status": "New"
            }])
            st.success("Report saved. Run correlation in the Intelligence tab.")
            st.rerun()


if page == "Incident Intelligence":
    st.subheader(
        "Related report detection"
        if not ar else "اكتشاف البلاغات المرتبطة"
    )

    st.write(
        "Analyze reports using text, location, and time."
        if not ar else
        "حلل البلاغات باستخدام النص والموقع والتوقيت."
    )

    threshold = st.slider(
        "Minimum correlation score",
        min_value=0.1,
        max_value=0.9,
        value=0.35,
        step=0.05
    )

    if st.button(
        "Run AI correlation / تشغيل تحليل الترابط",
        type="primary"
    ):

        records = get_reports()

        if len(records) < 2:
            st.info(
                "Add or import at least two reports."
                if not ar else
                "أضف أو استورد بلاغين على الأقل."
            )

        else:
            matches = find_related_reports(
                records,
                threshold=threshold
            )

            st.session_state["matches"] = matches

            st.success(
                f"Analysis complete. {len(matches)} potential relationships found."
                if not ar else
                f"اكتمل التحليل. تم اكتشاف {len(matches)} علاقة محتملة."
            )

    matches = st.session_state.get("matches", [])

    if matches:

        st.divider()

        st.subheader(
            "Potentially related reports"
            if not ar else
            "البلاغات المحتمل ارتباطها"
        )

        for m in matches[:30]:

            score_percent = m["score"] * 100

            with st.expander(
                f"Correlation {score_percent:.1f}% — "
                f"Reports {m['left_id']} & {m['right_id']}"
            ):

                col1, col2 = st.columns(2)

                with col1:
                    st.metric(
                        "Text similarity",
                        f"{m['text_score'] * 100:.1f}%"
                    )

                with col2:
                    st.metric(
                        "Final correlation",
                        f"{score_percent:.1f}%"
                    )

                st.divider()

                st.markdown("**Report A**")
                st.write(m["left_text"])

                st.markdown("**Report B**")
                st.write(m["right_text"])

                st.divider()

                st.markdown("**Correlation details**")

                detail_col1, detail_col2 = st.columns(2)

                with detail_col1:

                    st.write(
                        "Location score:",
                        f"{m['location_score'] * 100:.1f}%"
                    )

                    if m["distance_km"] is not None:
                        st.write(
                            "Distance:",
                            f"{m['distance_km']} km"
                        )
                    else:
                        st.write("Distance: Not available")

                with detail_col2:

                    st.write(
                        "Time score:",
                        f"{m['time_score'] * 100:.1f}%"
                    )

                    if m["time_diff_hours"] is not None:
                        st.write(
                            "Time difference:",
                            f"{m['time_diff_hours']} hours "
                            f"({m['time_diff_hours'] * 60:.0f} minutes)"
                        )
                    else:
                        st.write("Time difference: Not available")

                st.divider()

                st.markdown("**Why were these reports connected?**")

                if m["reasons"]:
                    for reason in m["reasons"]:
                        st.write(f"• {reason}")
                else:
                    st.write(
                        "No strong individual factor was identified."
                    )

                st.caption(
                    "AI correlation is a screening signal, not proof "
                    "that reports describe the same incident."
                )

    else:
        st.info(
            "Run AI correlation to discover potentially related reports."
            if not ar else
            "شغّل تحليل الترابط لاكتشاف البلاغات المحتمل ارتباطها."
        )

    st.divider()

    st.subheader(
        "Recent reports"
        if not ar else
        "أحدث البلاغات"
    )

    if reports:

        df = pd.DataFrame(reports)

        display_cols = [
            "id",
            "created_at",
            "description",
            "category",
            "location",
            "priority",
            "status"
        ]

        st.dataframe(
            df[display_cols],
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info(
            "No reports yet. Fetch public data or submit a report."
            if not ar else
            "لا توجد بلاغات حتى الآن."
        )

if page == "Incident Clustering":
    st.subheader("Incident Clustering / تجميع الحوادث")

    st.write(
        "Group potentially related reports into incident clusters."
    )

    eps = st.slider(
        "Clustering sensitivity",
        min_value=0.10,
        max_value=0.80,
        value=0.35,
        step=0.05,
        help="Lower values create stricter clusters."
    )

    min_samples = st.number_input(
        "Minimum reports per incident",
        min_value=2,
        max_value=10,
        value=2,
        step=1
    )

    if st.button(
        "Run Incident Clustering",
        type="primary"
    ):
        records = get_reports()

        if len(records) < min_samples:
            st.warning("Not enough reports to run clustering.")

        else:
            result = cluster_incidents(
                records,
                eps=eps,
                min_samples=int(min_samples)
            )

            st.session_state["clustering_result"] = result

            st.success("Incident clustering completed!")

    result = st.session_state.get("clustering_result")

    if result:

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Total Reports",
            result["total_reports"]
        )

        col2.metric(
            "Incident Clusters",
            result["total_clusters"]
        )

        col3.metric(
            "Unclustered Reports",
            len(result["noise"])
        )

        st.divider()

        st.subheader("Detected Incident Clusters")

        if result["clusters"]:

            for cluster in result["clusters"]:

                with st.expander(
                    f"Incident #{cluster['cluster_id']} "
                    f"— {cluster['report_count']} Reports"
                ):

                    st.write(
                        "Average distance:",
                        f"{cluster['average_distance_km']} km"
                    )

                    cluster_df = pd.DataFrame(
                        cluster["reports"]
                    )

                    display_cols = [
                        "id",
                        "created_at",
                        "description",
                        "category",
                        "location",
                        "priority",
                        "status"
                    ]

                    st.dataframe(
                        cluster_df[display_cols],
                        use_container_width=True,
                        hide_index=True
                    )

        else:
            st.info("No incident clusters found.")

        st.divider()

        st.subheader("Unclustered Reports")

        if result["noise"]:

            noise_df = pd.DataFrame(result["noise"])

            display_cols = [
                "id",
                "created_at",
                "description",
                "category",
                "location",
                "priority",
                "status"
            ]

            st.dataframe(
                noise_df[display_cols],
                use_container_width=True,
                hide_index=True
            )

        else:
            st.success("All eligible reports belong to a cluster.")

        st.caption(
            "Clusters indicate potential relationships, "
            "not confirmed incidents."
        )


if page == "Duplicate Detection":

    st.subheader("Duplicate Reports Detection")
    st.write(
        "Identify and review reports that may describe the same incident."
    )

    matches = st.session_state.get("matches", [])

    if not matches:

        st.info(
            "Run Incident Intelligence first to generate correlation results."
        )

    else:

        duplicates = find_duplicate_candidates(matches)

        reviews = get_duplicate_reviews()

        confirmed_count = sum(
            1 for review in reviews
            if review["decision"] == "Confirmed Duplicate"
        )

        rejected_count = sum(
            1 for review in reviews
            if review["decision"] == "Not Duplicate"
        )

        pending = []

        for duplicate in duplicates:

            review = get_duplicate_review(
                duplicate["report_a_id"],
                duplicate["report_b_id"]
            )

            duplicate["review"] = review

            if review is None:
                pending.append(duplicate)

        # Dashboard metrics
        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "Analyzed Correlations",
            len(matches)
        )

        col2.metric(
            "Potential Duplicates",
            len(duplicates)
        )

        col3.metric(
            "Pending Review",
            len(pending)
        )

        col4.metric(
            "Confirmed Duplicates",
            confirmed_count
        )

        st.divider()

        # Duplicate candidates
        st.subheader("Potential Duplicate Reports")

        if not duplicates:

            st.success("No potential duplicates detected.")

        else:

            for index, duplicate in enumerate(duplicates):

                report_a = duplicate["report_a_id"]
                report_b = duplicate["report_b_id"]
                review = duplicate["review"]

                if review is None:
                    status = "Pending Review"
                else:
                    status = review["decision"]

                with st.expander(
                    f"Reports #{report_a} & #{report_b} "
                    f"— {duplicate['final_score']:.1f}% "
                    f"— {status}"
                ):

                    st.markdown("**Report A**")
                    st.write(duplicate["report_a_text"])

                    st.markdown("**Report B**")
                    st.write(duplicate["report_b_text"])

                    st.divider()

                    c1, c2, c3 = st.columns(3)

                    c1.metric(
                        "Text Similarity",
                        f"{duplicate['text_score']:.1f}%"
                    )

                    c2.metric(
                        "Location Score",
                        f"{duplicate['location_score']:.1f}%"
                    )

                    c3.metric(
                        "Time Score",
                        f"{duplicate['time_score']:.1f}%"
                    )

                    distance = duplicate["distance_km"]
                    time_diff = duplicate["time_diff_hours"]

                    st.write(
                        "Distance:",
                        f"{distance:.3f} km"
                        if distance is not None
                        else "Unavailable"
                    )

                    st.write(
                        "Time Difference:",
                        f"{time_diff:.2f} hours"
                        if time_diff is not None
                        else "Unavailable"
                    )

                    st.markdown("**Why were these reports connected?**")

                    for reason in duplicate["reasons"]:
                        st.write(f"• {reason}")

                    st.divider()

                    if review is None:

                        st.warning("Pending Human Review")

                    elif status == "Confirmed Duplicate":

                        st.success(
                            f"Confirmed Duplicate — "
                            f"Reviewed at {review['reviewed_at']}"
                        )

                    else:

                        st.error(
                            f"Not Duplicate — "
                            f"Reviewed at {review['reviewed_at']}"
                        )

                    notes_key = f"duplicate_notes_{report_a}_{report_b}"

                    notes = st.text_area(
                        "Review notes",
                        value=review["notes"] if review else "",
                        key=notes_key,
                        placeholder="Write your review notes here..."
                    )

                    col_confirm, col_reject = st.columns(2)

                    with col_confirm:

                        if st.button(
                            "Confirm Duplicate",
                            key=f"confirm_{report_a}_{report_b}",
                            type="primary",
                            use_container_width=True
                        ):

                            save_duplicate_review(
                                report_a,
                                report_b,
                                "Confirmed Duplicate",
                                notes
                            )

                            st.success("Review saved successfully!")
                            st.rerun()

                    with col_reject:

                        if st.button(
                            "Not Duplicate",
                            key=f"reject_{report_a}_{report_b}",
                            use_container_width=True
                        ):

                            save_duplicate_review(
                                report_a,
                                report_b,
                                "Not Duplicate",
                                notes
                            )

                            st.success("Review saved successfully!")
                            st.rerun()

        # Review history
        st.divider()

        st.subheader("Review History")

        all_reviews = get_duplicate_reviews()

        if all_reviews:

            history_df = pd.DataFrame(all_reviews)

            st.dataframe(
                history_df[
                    [
                        "report_a_id",
                        "report_b_id",
                        "decision",
                        "notes",
                        "reviewed_at"
                    ]
                ],
                use_container_width=True,
                hide_index=True
            )

        else:

            st.info("No reports have been reviewed yet.")

        st.caption(
            "AI suggestions require human review. "
            "Original reports are never deleted or merged automatically."
        )

if page == "Risk Assessment":
    st.subheader(
        "AI Incident Risk Assessment"
        if not ar else
        "تقييم خطورة الحوادث بالذكاء الاصطناعي"
    )

    st.write(
        "Evaluate reports and rank them according to their calculated risk scores."
        if not ar else
        "تقييم البلاغات وترتيبها حسب درجات الخطورة المحسوبة."
    )

    risk_records = get_reports()

    if not risk_records:
        st.info(
            "No reports available."
            if not ar else
            "لا توجد بلاغات متاحة."
        )

    else:
        risk_results = []

        for record in risk_records:
            report_id = int(record["id"])

            related_matches = [
                match for match in st.session_state.get("matches", [])
                if report_id in (
                    int(match.get("left_id", -1)),
                    int(match.get("right_id", -1))
                )
            ]

            related_count = len(related_matches)

            correlation_score = (
                max(float(match.get("score", 0)) for match in related_matches)
                if related_matches else 0
            )

            location = str(record.get("location") or "").strip().lower()

            location_count = sum(
                1 for other in risk_records
                if location
                and str(other.get("location") or "").strip().lower() == location
            )

            risk = calculate_risk_score(
                priority=record.get("priority"),
                related_reports_count=related_count,
                location_reports_count=location_count,
                correlation_score=correlation_score
            )

            risk_results.append({
                "Report ID": report_id,
                "Description": record.get("description"),
                "Priority": record.get("priority"),
                "Risk Score": risk["risk_score"],
                "Risk Level": risk["risk_level"],
                "Related Reports": related_count,
                "Location Activity": location_count,
                "Correlation Points": risk["correlation_score"]
            })

        risk_df = pd.DataFrame(risk_results)

        risk_df = risk_df.sort_values(
            "Risk Score",
            ascending=False
        ).reset_index(drop=True)

        st.divider()

        total_reports = len(risk_df)

        critical_count = len(
            risk_df[risk_df["Risk Level"] == "Critical"]
        )

        high_count = len(
            risk_df[risk_df["Risk Level"] == "High"]
        )

        medium_count = len(
            risk_df[risk_df["Risk Level"] == "Medium"]
        )

        low_count = len(
            risk_df[risk_df["Risk Level"] == "Low"]
        )

        metric1, metric2, metric3 = st.columns(3)

        metric1.metric("Total Reports", total_reports)
        metric2.metric("Critical Risk", critical_count)
        metric3.metric("High Risk", high_count)

        metric4, metric5 = st.columns(2)

        metric4.metric("Medium Risk", medium_count)
        metric5.metric("Low Risk", low_count)

        st.divider()

        st.subheader("Risk Distribution")

        distribution_df = pd.DataFrame({
            "Risk Level": ["Critical", "High", "Medium", "Low"],
            "Reports": [
                critical_count,
                high_count,
                medium_count,
                low_count
            ]
        })

        st.bar_chart(
            distribution_df.set_index("Risk Level")
        )

        st.divider()

        st.subheader("Highest Risk Reports")

        st.dataframe(
            risk_df,
            use_container_width=True,
            hide_index=True
        )

        st.divider()

        st.subheader("Investigate Risk Details")

        selected_risk_id = st.selectbox(
            "Select Report",
            options=risk_df["Report ID"].tolist(),
            format_func=lambda report_id: (
                f"Report #{report_id}"
            ),
            key="risk_selected_report"
        )

        selected_risk = next(
            item for item in risk_results
            if item["Report ID"] == selected_risk_id
        )

        st.metric(
            "Calculated Risk Score",
            f"{selected_risk['Risk Score']} / 100"
        )

        st.metric(
            "Risk Classification",
            selected_risk["Risk Level"]
        )

        st.write(
            "Priority:",
            selected_risk["Priority"]
        )

        st.write(
            "Related Reports:",
            selected_risk["Related Reports"]
        )

        st.write(
            "Reports in Same Location:",
            selected_risk["Location Activity"]
        )

        st.write(
            "Correlation Points:",
            selected_risk["Correlation Points"]
        )

        st.info(
            "Risk scores are rule-based estimates for prioritization, "
            "not confirmed safety assessments. Location activity uses "
            "exact location-text matches."
        )
if page == "Incident Analytics":
    st.header("Incident Analytics & Trends")
    st.caption("Descriptive analytics based on the reports stored in ATHAR AI.")

    try:
        records = get_reports()
        df = prepare_analytics_dataframe(records)

        if df.empty:
            st.info("No incident records available yet.")
        else:
            total = len(df)
            dated = df["created_at"].notna().sum()
            locations = df["location"].nunique()
            categories = df["category"].nunique()

            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Total Reports", total)
            c2.metric("Reports With Dates", int(dated))
            c3.metric("Locations", int(locations))
            c4.metric("Categories", int(categories))

            st.divider()

            st.subheader("Incident Trends")

            frequency_label = st.selectbox(
                "Time grouping",
                ["Daily", "Weekly", "Monthly"],
                key="analytics_frequency"
            )

            frequency_map = {
                "Daily": "D",
                "Weekly": "W",
                "Monthly": "ME",
            }

            frequency = frequency_map[frequency_label]
            trends = get_incident_trends(df, frequency)

            if not trends.empty:
                st.line_chart(
                    trends.set_index("period")["incidents"]
                )
            else:
                st.warning("No valid incident dates are available.")

            st.divider()

            col1, col2 = st.columns(2)

            with col1:
                st.subheader("Top Locations")
                top_locations = get_top_locations(df)
                st.dataframe(
                    top_locations,
                    use_container_width=True,
                    hide_index=True
                )
                if not top_locations.empty:
                    st.bar_chart(
                        top_locations.set_index("location")["incidents"]
                    )

            with col2:
                st.subheader("Top Categories")
                top_categories = get_top_categories(df)
                st.dataframe(
                    top_categories,
                    use_container_width=True,
                    hide_index=True
                )
                if not top_categories.empty:
                    st.bar_chart(
                        top_categories.set_index("category")["incidents"]
                    )

            st.divider()

            col3, col4 = st.columns(2)

            with col3:
                st.subheader("Priority Distribution")
                priority_data = get_priority_distribution(df)

                if not priority_data.empty:
                    st.bar_chart(
                        priority_data.set_index("priority")["incidents"]
                    )
                    st.dataframe(
                        priority_data,
                        use_container_width=True,
                        hide_index=True
                    )

            with col4:
                st.subheader("Incident Spike Detection")
                spikes = detect_incident_spikes(df, frequency)

                if not spikes.empty and spikes["is_spike"].any():
                    st.warning("Potential incident spikes detected.")

                    st.dataframe(
                        spikes[spikes["is_spike"]],
                        use_container_width=True,
                        hide_index=True
                    )
                else:
                    st.success("No statistical spikes detected in this period.")

            st.caption(
                "Spike detection uses a statistical threshold "
                "(mean + 2 standard deviations). It is an exploratory "
                "alert, not a predictive or trained ML model. "
                "Locations are grouped by exact text matches."
            )

    except Exception as e:
        st.error(f"Analytics error: {e}")
if page == "Smart Alerts":
    st.header("Smart Alerts & Early Warning")
    st.caption("Rule-based monitoring of incident reports.")

    try:
        records = get_reports()
        alerts = generate_smart_alerts(records)

        if not alerts:
            st.success("No alerts detected.")
            st.info(
                "Alerts will appear when high-priority reports "
                "or unusual increases in report volume are detected."
            )
        else:
            st.metric("Active Alerts", len(alerts))

            for index, alert in enumerate(alerts, start=1):
                severity = alert["severity"]

                with st.expander(
                    f"{index}. {alert['title']} — {severity}",
                    expanded=True
                ):
                    if severity == "High":
                        st.error(alert["message"])
                    else:
                        st.warning(alert["message"])

                    st.write(f"**Type:** {alert['type']}")
                    st.write(f"**Category:** {alert['category']}")
                    st.write(f"**Location:** {alert['location']}")

                    if alert["report_id"] is not None:
                        st.write(f"**Report ID:** {alert['report_id']}")

        st.caption(
            "These alerts are rule-based indicators for human review. "
            "They do not confirm an emergency or predict future incidents."
        )

    except Exception as e:
        st.error(f"Smart Alerts error: {e}")        

if page == "Advanced Search":
    st.header("Advanced Search & Filtering")
    st.caption("Search and filter incident reports.")

    try:
        records = get_reports()

        if not records:
            st.info("No reports available.")
        else:
            df_all = pd.DataFrame(records)

            for column in ["category", "location", "priority", "status"]:
                if column not in df_all.columns:
                    df_all[column] = "Unknown"

            st.subheader("Search Criteria")

            search_query = st.text_input(
                "Search by description, category, location or ID",
                key="advanced_search_query"
            )

            report_id = st.text_input(
                "Report ID",
                key="advanced_search_id"
            )

            col1, col2 = st.columns(2)

            with col1:
                categories = sorted(
                    df_all["category"].fillna("Unknown").astype(str).unique()
                )
                selected_category = st.selectbox(
                    "Category",
                    ["All"] + categories,
                    key="advanced_search_category"
                )

                priorities = sorted(
                    df_all["priority"].fillna("Unknown").astype(str).unique()
                )
                selected_priority = st.selectbox(
                    "Priority",
                    ["All"] + priorities,
                    key="advanced_search_priority"
                )

            with col2:
                locations = sorted(
                    df_all["location"].fillna("Unknown").astype(str).unique()
                )
                selected_location = st.selectbox(
                    "Location",
                    ["All"] + locations,
                    key="advanced_search_location"
                )

                statuses = sorted(
                    df_all["status"].fillna("Unknown").astype(str).unique()
                )
                selected_status = st.selectbox(
                    "Status",
                    ["All"] + statuses,
                    key="advanced_search_status"
                )

            results = filter_reports(
                records,
                search_query=search_query,
                report_id=report_id,
                category=selected_category,
                location=selected_location,
                priority=selected_priority,
                status=selected_status,
            )

            st.divider()
            st.subheader("Search Results")

            st.metric("Matching Reports", len(results))

            if results.empty:
                st.warning("No matching reports found.")
            else:
                display_columns = [
                    col for col in [
                        "id", "created_at", "description",
                        "category", "location", "priority", "status"
                    ]
                    if col in results.columns
                ]

                st.dataframe(
                    results[display_columns],
                    use_container_width=True,
                    hide_index=True
                )

    except Exception as e:
        st.error(f"Search error: {e}")

if page == "Reports & Export":
    st.header("Reports & Export")
    st.caption("Generate downloadable ATHAR AI incident reports.")

    try:
        records = get_reports()
        report_df = prepare_report_dataframe(records)

        if report_df.empty:
            st.info("No reports available for export.")
        else:
            st.metric("Total Reports", len(report_df))

            st.subheader("Preview")
            st.dataframe(
                report_df.head(20),
                use_container_width=True,
                hide_index=True
            )

            st.divider()
            st.subheader("Download Reports")

            csv_data = export_to_csv(report_df)
            pdf_data = export_to_pdf(report_df)

            col1, col2 = st.columns(2)

            with col1:
                st.download_button(
                    "Download CSV",
                    data=csv_data,
                    file_name="athar_incident_report.csv",
                    mime="text/csv",
                    use_container_width=True,
                )

            with col2:
                st.download_button(
                    "Download PDF",
                    data=pdf_data,
                    file_name="athar_incident_report.pdf",
                    mime="application/pdf",
                    use_container_width=True,
                )

    except Exception as e:
        st.error(f"Export error: {e}")
