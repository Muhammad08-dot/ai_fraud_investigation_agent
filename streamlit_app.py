import os
import sys

# Ensure project root is in sys.path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime

# Root-relative imports
from backend.app.schemas import SubjectInput, InvestigationReport
from backend.app.agent import run_investigation, get_risk_tier_color
from backend.app.db import save_investigation, get_investigations, get_investigation

# Page Configuration
st.set_page_config(
    page_title="AI Fraud Investigation Dashboard",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Premium CSS Styling
st.markdown("""
<style>
    /* Custom Google Font - Outfit & Inter */
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;700&family=Inter:wght@300;400;500;600&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }
    
    h1, h2, h3, h4, h5, h6 {
        font-family: 'Outfit', sans-serif;
        font-weight: 600;
        color: #1E293B;
    }

    /* Glassmorphism card container */
    .metric-card {
        background: rgba(255, 255, 255, 0.7);
        backdrop-filter: blur(10px);
        -webkit-backdrop-filter: blur(10px);
        border: 1px solid rgba(226, 232, 240, 0.8);
        border-radius: 16px;
        padding: 24px;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05), 0 2px 4px -1px rgba(0, 0, 0, 0.03);
        margin-bottom: 20px;
    }
    
    .metric-title {
        font-size: 0.875rem;
        color: #64748B;
        font-weight: 500;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin-bottom: 6px;
    }
    
    .metric-value {
        font-size: 2.25rem;
        font-weight: 700;
        color: #0F172A;
    }

    /* Severity badges */
    .badge {
        display: inline-flex;
        align-items: center;
        padding: 4px 12px;
        border-radius: 9999px;
        font-size: 0.75rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.025em;
    }
    
    .badge-critical {
        background-color: #FEE2E2;
        color: #991B1B;
        border: 1px solid #FCA5A5;
    }
    
    .badge-high {
        background-color: #FFEDD5;
        color: #9A3412;
        border: 1px solid #FDBA74;
    }
    
    .badge-medium {
        background-color: #FEF9C3;
        color: #854D0E;
        border: 1px solid #FDE047;
    }
    
    .badge-low {
        background-color: #F1F5F9;
        color: #334155;
        border: 1px solid #CBD5E1;
    }
    
    .badge-approve {
        background-color: #DCFCE7;
        color: #166534;
        border: 1px solid #86EFAC;
    }
    
    .badge-review {
        background-color: #FEF9C3;
        color: #854D0E;
        border: 1px solid #FDE047;
    }
    
    .badge-decline {
        background-color: #FEE2E2;
        color: #991B1B;
        border: 1px solid #FCA5A5;
    }
</style>
""", unsafe_allow_html=True)

# Helper function to render risk/severity badges
def get_severity_badge_html(severity: str):
    severity = severity.lower()
    if severity == "critical":
        return f'<span class="badge badge-critical">Critical</span>'
    elif severity == "high":
        return f'<span class="badge badge-high">High</span>'
    elif severity == "medium":
        return f'<span class="badge badge-medium">Medium</span>'
    else:
        return f'<span class="badge badge-low">{severity.capitalize()}</span>'

def get_action_badge_html(action: str):
    action_lower = action.lower()
    if "approve" in action_lower:
        return f'<span class="badge badge-approve">Approve</span>'
    elif "decline" in action_lower:
        return f'<span class="badge badge-decline">Decline</span>'
    else:
        return f'<span class="badge badge-review">Manual Review</span>'

# Sidebar navigation
st.sidebar.title("🛡️ Fraud Guard AI")
st.sidebar.markdown("---")
navigation = st.sidebar.radio(
    "Navigation",
    ["New Investigation", "Historical Reports", "Database Info"]
)

st.sidebar.markdown("---")
st.sidebar.info(
    "💡 **Pydantic AI** is actively driving this investigation workflow. "
    "If `GEMINI_API_KEY` is not present, a local calculation fallback will process the registries."
)

if navigation == "New Investigation":
    st.title("🔍 Subject Fraud Investigation")
    st.markdown("Initiate a comprehensive compliance audit across business registration, licensing, court, and adverse news registries.")

    # Form to input subject details
    with st.form("investigation_form"):
        col1, col2 = st.columns(2)
        with col1:
            business_name = st.text_input("Business Name *", value="", placeholder="e.g. Acme Solutions LLC")
            owner_name = st.text_input("Owner Name *", value="", placeholder="e.g. John Smith")
            address = st.text_input("Operational Address *", value="", placeholder="e.g. 123 Main St, Phoenix, AZ 85001")
            ein = st.text_input("EIN / Tax ID", value="", placeholder="e.g. 12-3456789")
            state = st.text_input("Registration State (2 letters)", value="AZ", max_chars=2)
        
        with col2:
            license_number = st.text_input("Professional License Number", value="", placeholder="e.g. AZ-ROC-123456")
            license_type = st.text_input("License Type", value="", placeholder="e.g. General Contractor")
            phone = st.text_input("Phone Number", value="", placeholder="e.g. 602-555-0199")
            website = st.text_input("Website URL", value="", placeholder="e.g. https://acmesolutions.com")
            
            sub_col1, sub_col2 = st.columns(2)
            with sub_col1:
                years_in_op = st.number_input("Claimed Years in Operation", min_value=0, max_value=100, value=3)
            with sub_col2:
                revenue = st.number_input("Claimed Annual Revenue ($)", min_value=0.0, value=500000.0, step=50000.0)

        depth = st.selectbox("Investigation Depth", ["full", "quick"])
        
        submitted = st.form_submit_with_clicks = st.form_submit_button("Run AI Investigation", type="primary")

    if submitted:
        if not business_name and not owner_name and not address:
            st.error("❌ Business Name, Owner Name, or Address is required to initiate an investigation.")
        else:
            with st.spinner("🕵️‍♂️ Gathering and cross-referencing records (Pydantic AI executing tools)..."):
                try:
                    subject = SubjectInput(
                        businessName=business_name or None,
                        ownerName=owner_name or None,
                        address=address or None,
                        ein=ein or None,
                        licenseNumber=license_number or None,
                        licenseType=license_type or None,
                        phone=phone or None,
                        website=website or None,
                        claimedYearsInOperation=years_in_op,
                        claimedAnnualRevenue=revenue,
                        state=state or None
                    )
                    
                    # Run investigation
                    report = run_investigation(subject, depth=depth)
                    
                    # Save results
                    save_investigation(report.model_dump())
                    
                    # Store report in session state to display it
                    st.session_state["latest_report"] = report
                    st.success("✅ Investigation complete! Report generated and stored.")
                except Exception as e:
                    st.error(f"Failed to execute investigation: {e}")

    # Display Report if it exists in session state
    if "latest_report" in st.session_state:
        report: InvestigationReport = st.session_state["latest_report"]
        
        st.markdown("---")
        st.subheader(f"📊 Report: {report.investigationId}")
        
        # Grid layout for high-level metrics
        col_m1, col_m2, col_m3, col_m4 = st.columns(4)
        
        with col_m1:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-title">Overall Fraud Score</div>
                <div class="metric-value" style="color: {report.riskTierColor};">{report.overallFraudScore}%</div>
            </div>
            """, unsafe_allow_html=True)
            
        with col_m2:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-title">Risk Tier</div>
                <div class="metric-value">{report.riskTier}</div>
            </div>
            """, unsafe_allow_html=True)
            
        with col_m3:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-title">Recommended Action</div>
                <div style="margin-top: 10px;">{get_action_badge_html(report.recommendedAction)}</div>
            </div>
            """, unsafe_allow_html=True)
            
        with col_m4:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-title">Red Flags Found</div>
                <div class="metric-value">{len(report.redFlags)}</div>
            </div>
            """, unsafe_allow_html=True)

        # Executive Summary Section
        st.info(f"**Executive Summary:** {report.executiveSummary}")

        # Core Analysis Columns
        col_left, col_right = st.columns([1, 1])
        
        with col_left:
            st.subheader("🕸️ Risk Dimension Analysis")
            
            # Prepare radar chart for Dimension Scores
            scores = report.dimensionScores
            categories = [
                'Identity Integrity', 'Address Legitimacy', 'License Validity', 
                'Legal History', 'Digital Authenticity', 'Business Legitimacy', 'Network Risk'
            ]
            score_values = [
                scores.identityIntegrity, scores.addressLegitimacy, scores.licenseValidity,
                scores.legalHistory, scores.digitalAuthenticity, scores.businessLegitimacy,
                scores.networkRisk
            ]
            
            fig = go.Figure()
            fig.add_trace(go.Scatterpolar(
                r=score_values,
                theta=categories,
                fill='toself',
                fillcolor='rgba(99, 102, 241, 0.3)',
                line=dict(color='rgb(99, 102, 241)', width=2),
                name='Score'
            ))
            
            fig.update_layout(
                polar=dict(
                    radialaxis=dict(
                        visible=True,
                        range=[0, 100]
                    )
                ),
                showlegend=False,
                margin=dict(l=40, r=40, t=20, b=20),
                height=350,
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)'
            )
            
            st.plotly_chart(fig, use_container_width=True)

        with col_right:
            st.subheader("🚩 Red Flags and Violations")
            if not report.redFlags:
                st.success("No red flags detected during cross-referencing.")
            else:
                for flag in report.redFlags:
                    st.markdown(f"""
                    <div style="padding: 12px; border-left: 4px solid {get_risk_tier_color(flag.severity)}; background: #F8FAFC; margin-bottom: 8px; border-radius: 0 8px 8px 0;">
                        <div style="display: flex; justify-content: space-between; align-items: center;">
                            <strong>{flag.id} - {flag.category.upper()}</strong>
                            {get_severity_badge_html(flag.severity)}
                        </div>
                        <div style="font-size: 0.9rem; color: #334155; margin-top: 4px;">{flag.description}</div>
                        <div style="font-size: 0.75rem; color: #64748B; margin-top: 6px;">Evidence Ref: {', '.join(flag.evidenceRefs)}</div>
                    </div>
                    """, unsafe_allow_html=True)

        # Tabs for detailed traces
        tab_patterns, tab_evidence, tab_tools = st.tabs(["Pattern Matches", "Evidence Chain", "Tool Call Log"])
        
        with tab_patterns:
            if not report.fraudPatternMatches:
                st.success("No established fraud typologies matched this entity.")
            else:
                for pattern in report.fraudPatternMatches:
                    st.markdown(f"""
                    <div style="padding: 16px; background: rgba(99, 102, 241, 0.05); border: 1px solid rgba(99, 102, 241, 0.2); border-radius: 12px; margin-bottom: 12px;">
                        <h4 style="margin: 0; color: #4F46E5;">{pattern.patternName}</h4>
                        <p style="margin: 4px 0; color: #475569;">{pattern.patternDescription}</p>
                        <div style="margin-top: 8px;">
                            <strong>Confidence:</strong> {int(pattern.confidence * 100)}% | 
                            <strong>Historical Fraud Rate:</strong> {int(pattern.historicalFraudRate * 100)}%
                        </div>
                        <div style="margin-top: 8px;">
                            <strong>Matching Indicators:</strong> {', '.join(pattern.matchingIndicators)}
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                    
        with tab_evidence:
            st.markdown("Chronological list of verified facts extracted from registry check outputs:")
            for item in report.evidenceChain:
                st.markdown(f"- **{item.type.replace('_', ' ').title()}**: `{item.value}` — *Source: {item.source}*")
                
        with tab_tools:
            st.markdown("Audited record of sub-agent tool invocations and execution latencies:")
            for tc in report.toolCallLog:
                with st.expander(f"🔧 Tool {tc.toolNumber}: {tc.tool} ({tc.status.upper()})"):
                    st.markdown(f"**Tool ID:** `{tc.id}` | **Started At:** `{tc.startedAt}`")
                    st.markdown("**Input Arguments:**")
                    st.json(tc.input)
                    st.markdown("**Output Result:**")
                    st.json(tc.output)

        # Download Report JSON
        json_data = report.model_dump_json(indent=2)
        st.download_button(
            label="Download Complete Report (JSON)",
            data=json_data,
            file_name=f"fraud_report_{report.investigationId}.json",
            mime="application/json",
            type="secondary"
        )

elif navigation == "Historical Reports":
    st.title("📂 Investigation Database")
    st.markdown("Browse previous entity investigations saved to the Firebase / fallback JSON datastore.")
    
    try:
        records = get_investigations()
        
        if not records:
            st.info("No investigations found in the database. Run your first investigation to populate the history.")
        else:
            # Map for list viewing
            history_data = []
            for r in records:
                metadata = r.get("metadata", {})
                completed_at = metadata.get("completedAt") or r.get("createdAt") or ""
                
                subject = r.get("subject", {})
                business_name = subject.get("businessName") or "N/A"
                owner_name = subject.get("ownerName") or "N/A"
                
                history_data.append({
                    "Investigation ID": r.get("investigationId"),
                    "Business Name": business_name,
                    "Owner Name": owner_name,
                    "Overall Score": f"{r.get('overallFraudScore', 0)}%",
                    "Risk Tier": r.get("riskTier", "Low"),
                    "Completed At": completed_at[:19].replace("T", " "),
                    "Red Flags": len(r.get("redFlags", []))
                })
                
            df = pd.DataFrame(history_data)
            st.dataframe(df, use_container_width=True, hide_index=True)
            
            # Select specific investigation to review
            selected_id = st.selectbox("Select Investigation ID to view detailed report:", df["Investigation ID"])
            
            if st.button("Load Report Detail", type="primary"):
                report_data = get_investigation(selected_id)
                if report_data:
                    # Validate and convert back to InvestigationReport model
                    full_report = InvestigationReport(**report_data)
                    st.session_state["latest_report"] = full_report
                    st.success(f"Loaded investigation {selected_id}. Scroll up or navigate to 'New Investigation' tab to view.")
                else:
                    st.error("Failed to load investigation details.")
    except Exception as e:
        st.error(f"Error reading database: {e}")

else:
    st.title("🗄️ Database Connections")
    st.markdown("Review the active data storage layer details.")
    
    # Check Firebase admin connection status
    from backend.app.db import is_firebase_active
    
    if is_firebase_active:
        st.success("🔥 Connected: **Firebase Firestore** is currently active and serving as the primary datastore.")
        st.info("Investigations are synchronized directly with your remote cloud database.")
    else:
        st.warning("⚠️ Fallback Active: Using **local JSON datastore**.")
        st.info(f"Firestore credentials were not detected. Writing results locally to: `{os.path.abspath('backend/db_fallback.json')}`")
        
        # Show fallback DB size
        if os.path.exists("backend/db_fallback.json"):
            size_kb = os.path.getsize("backend/db_fallback.json") / 1024.0
            st.metric("Local Database Size", f"{size_kb:.2f} KB")
