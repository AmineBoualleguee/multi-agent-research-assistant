# app.py

import streamlit as st
import os
from dotenv import load_dotenv
from graph import app
import time

# Load environment variables
load_dotenv()

# --- Page Configuration ---
st.set_page_config(
    page_title="Multi-Agent Research Assistant",
    page_icon=":material/hub:",
    layout="wide"
)

# --- Global Styling (visual only; no functional changes) ---
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Source+Serif+4:opsz,wght@8..60,400;8..60,500;8..60,600;8..60,700&family=Inter:wght@400;500;600&display=swap');

    :root {
        --clay:        #C96442;   /* warm terracotta accent */
        --clay-deep:   #A64B2A;
        --clay-soft:   #F3E6DF;
        --ink:         #2B2A27;   /* warm near-black */
        --ink-muted:   #6B675E;
        --paper:       #FAF9F5;   /* cream background */
        --surface:     #FFFFFF;
        --surface-2:   #F5F3EC;
        --border:      #E7E3D8;   /* warm hairline */
        --shadow:      0 1px 2px rgba(60, 54, 44, 0.04), 0 4px 16px rgba(60, 54, 44, 0.05);
        --radius:      14px;
    }

    /* --- Force the cream canvas regardless of Streamlit's light/dark base --- */
    .stApp,
    [data-testid="stAppViewContainer"],
    [data-testid="stMain"],
    [data-testid="stMainBlockContainer"] {
        background-color: var(--paper) !important;
    }

    /* Blend / hide Streamlit's default top chrome for a cleaner app */
    header[data-testid="stHeader"] {
        background: transparent !important;
        height: 0 !important;
    }
    [data-testid="stToolbar"],
    [data-testid="stDecoration"],
    [data-testid="stStatusWidget"] { display: none !important; }
    #MainMenu { visibility: hidden; }

    /* Body: humanist sans; Headings: warm serif */
    html, body, [class*="css"], .stApp, .stMarkdown, p, li, span, label, input, textarea {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
        color: var(--ink);
    }
    h1, h2, h3, h4, h5, h6 {
        font-family: 'Source Serif 4', Georgia, 'Times New Roman', serif !important;
        color: var(--ink) !important;
    }
    /* Ensure body copy in the main area is readable on cream */
    [data-testid="stMarkdownContainer"] p,
    [data-testid="stMarkdownContainer"] li { color: var(--ink) !important; }

    /* Comfortable reading measure on large screens */
    .block-container {
        max-width: 1080px;
        padding-top: 2.6rem;
        padding-bottom: 4rem;
    }

    /* --- Typography & hierarchy --- */
    h1 {
        font-weight: 600 !important;
        letter-spacing: -0.02em !important;
        font-size: 2.6rem !important;
        line-height: 1.15 !important;
    }
    h2 {
        font-weight: 600 !important;
        letter-spacing: -0.01em !important;
        font-size: 1.7rem !important;
        margin-top: 0.6rem !important;
    }
    h3 { font-weight: 600 !important; font-size: 1.3rem !important; }
    p, li { line-height: 1.65; color: var(--ink); }

    /* --- Hero intro --- */
    .hero-card {
        background: var(--surface);
        border: 1px solid var(--border);
        border-radius: var(--radius);
        padding: 1.6rem 1.8rem;
        box-shadow: var(--shadow);
        margin-bottom: 0.5rem;
    }
    .hero-card p {
        color: var(--ink-muted);
        font-size: 1.06rem;
        line-height: 1.6;
        margin-bottom: 1.1rem;
    }
    .agent-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
        gap: 0.75rem;
        margin-top: 0.4rem;
    }
    .agent-chip {
        background: var(--surface-2);
        border: 1px solid var(--border);
        border-left: 3px solid var(--clay);
        border-radius: 10px;
        padding: 0.75rem 0.95rem;
        font-size: 0.94rem;
        line-height: 1.45;
        color: var(--ink-muted);
        transition: background .15s ease, transform .15s ease;
    }
    .agent-chip:hover { background: var(--clay-soft); transform: translateY(-1px); }
    .agent-chip b {
        font-family: 'Source Serif 4', Georgia, serif;
        font-weight: 600;
        color: var(--ink);
        font-size: 1.02rem;
    }

    /* --- Buttons: restrained, warm --- */
    .stButton > button,
    .stDownloadButton > button {
        border-radius: 10px !important;
        font-family: 'Inter', sans-serif !important;
        font-weight: 500 !important;
        padding: 0.62rem 1.25rem !important;
        border: 1px solid transparent !important;
        transition: background .15s ease, transform .12s ease, box-shadow .15s ease !important;
    }
    /* Primary + download: solid clay (covers all Streamlit markup variants) */
    .stButton > button[kind="primary"],
    .stButton > button[data-testid="baseButton-primary"],
    .stDownloadButton > button,
    .stDownloadButton > button[data-testid="baseButton-secondary"] {
        background: var(--clay) !important;
        color: #FFFFFF !important;
        box-shadow: 0 1px 2px rgba(166, 75, 42, 0.25) !important;
    }
    .stButton > button[kind="primary"] *,
    .stDownloadButton > button * { color: #FFFFFF !important; }
    .stButton > button[kind="primary"]:hover,
    .stDownloadButton > button:hover {
        background: var(--clay-deep) !important;
        transform: translateY(-1px) !important;
        border-color: transparent !important;
    }
    /* Secondary buttons */
    .stButton > button[kind="secondary"] {
        background: var(--surface) !important;
        border: 1px solid var(--border) !important;
        color: var(--ink) !important;
    }
    .stButton > button[kind="secondary"]:hover {
        border-color: var(--clay) !important;
        color: var(--clay-deep) !important;
    }

    /* --- Slider recolor (fallback if theme primaryColor not yet loaded) --- */
    [data-testid="stSlider"] [data-baseweb="slider"] div[role="slider"] {
        background-color: var(--clay) !important;
        border-color: var(--clay) !important;
    }
    [data-testid="stSlider"] [data-baseweb="slider"] > div > div > div:first-child {
        background: var(--clay) !important;
    }
    [data-testid="stSlider"] [data-testid="stThumbValue"] { color: var(--clay-deep) !important; }

    /* --- Text input --- */
    .stTextInput > div > div > input {
        border-radius: 10px !important;
        border: 1px solid var(--border) !important;
        padding: 0.72rem 0.95rem !important;
        background: var(--surface) !important;
        font-size: 1rem !important;
    }
    .stTextInput > div > div > input:focus {
        border-color: var(--clay) !important;
        box-shadow: 0 0 0 3px rgba(201, 100, 66, 0.14) !important;
    }

    /* --- Alert / info boxes as soft cards --- */
    div[data-testid="stAlert"] {
        border-radius: 10px !important;
        border: 1px solid var(--border) !important;
        box-shadow: none !important;
    }

    /* --- Metrics as quiet tiles --- */
    div[data-testid="stMetric"] {
        background: var(--surface);
        border: 1px solid var(--border);
        border-radius: 12px;
        padding: 1rem 1.15rem;
        box-shadow: var(--shadow);
    }
    div[data-testid="stMetricValue"] {
        font-family: 'Source Serif 4', Georgia, serif;
        color: var(--clay-deep);
        font-weight: 600;
    }

    /* --- Expanders --- */
    div[data-testid="stExpander"] {
        border: 1px solid var(--border) !important;
        border-radius: 10px !important;
        box-shadow: none !important;
        overflow: hidden;
    }

    /* --- Sidebar --- */
    section[data-testid="stSidebar"] {
        background: var(--surface-2);
        border-right: 1px solid var(--border);
    }

    /* --- Progress bar --- */
    .stProgress > div > div > div > div {
        background: var(--clay) !important;
    }

    /* --- Dividers: lighter, less noisy --- */
    hr { border-color: var(--border) !important; opacity: 0.8; }

    /* --- Responsive: stack columns & soften spacing on mobile --- */
    @media (max-width: 640px) {
        h1 { font-size: 2rem !important; }
        .block-container { padding-top: 1.5rem; }
        .agent-grid { grid-template-columns: 1fr; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# --- Check for API Keys ---
def check_api_keys():
    """Check if required API keys are present."""
    together_key = os.environ.get("TOGETHER_API_KEY")
    tavily_key = os.environ.get("TAVILY_API_KEY")
    
    if not together_key or not tavily_key:
        st.error("API keys not found. Please set TOGETHER_API_KEY and TAVILY_API_KEY in your .env file.")
        return False

    st.success("API keys loaded successfully.")
    return True

# --- Header ---
st.title("Multi-Agent Research Assistant")
st.markdown("""
<div class="hero-card">
    <p>Enter a research topic, and a team of specialized agents will collaborate
    to produce a comprehensive, well-reviewed report.</p>
    <div class="agent-grid">
        <div class="agent-chip"><b>Supervisor</b><br>Manages the workflow and coordinates tasks</div>
        <div class="agent-chip"><b>Researcher</b><br>Gathers information using web search</div>
        <div class="agent-chip"><b>Writer</b><br>Creates and revises the research report</div>
        <div class="agent-chip"><b>Critiquer</b><br>Reviews drafts and provides feedback</div>
    </div>
</div>
""", unsafe_allow_html=True)

st.divider()


# --- Check API Keys ---
if not check_api_keys():
    st.stop()

# --- Main Application ---
st.header("Start Your Research")

# User input
topic = st.text_input(
    "Enter your research topic:",
    placeholder="e.g., Impact of quantum computing on cybersecurity",
    key="topic_input"
)

# Sidebar configuration
with st.sidebar:
    st.header("Configuration")
    max_iterations = st.slider(
        "Max Workflow Iterations",
        min_value=5,
        max_value=25,
        value=15,
        help="Maximum number of agent interactions"
    )
    
    st.divider()
    st.subheader("How it works")
    st.markdown("""
    1. **Supervisor** analyzes the task
    2. **Researcher** gathers information
    3. **Writer** creates a draft
    4. **Critiquer** reviews quality
    5. Loop continues until approved
    """)

# Start button
if st.button("Start Research", type="primary", use_container_width=True):
    if not topic:
        st.error("Please enter a research topic.")
    else:
        # Define the initial state
        initial_state = {
            "main_task": topic,
            "research_findings": [],
            "draft": "",
            "critique_notes": "",
            "revision_number": 0,
            "next_step": "",
            "current_sub_task": ""
        }
        
        # Configuration
        config = {"recursion_limit": max_iterations}
        
        st.info("Agents are starting their work...")
        
        # Create containers for live updates
        progress_bar = st.progress(0)
        status_placeholder = st.empty()
        
        # Container for step-by-step progress
        progress_container = st.container()
        
        final_state = None
        step_count = 0
        all_states = []  # Keep track of all states
        
        try:
            # Stream the graph execution
            with progress_container:
                st.subheader("Agent Activity Log")
                
                for step in app.stream(initial_state, config=config):
                    step_count += 1
                    progress_bar.progress(min(step_count / max_iterations, 1.0))
                    
                    # Get node name and output
                    node_name = list(step.keys())[0]
                    node_output = step[node_name]
                    
                    # Store the complete state
                    all_states.append((node_name, node_output))
                    final_state = node_output  # Keep updating final state
                    
                    # Display node output with expandable previews
                    with st.container():
                        col1, col2 = st.columns([3, 1])
                        
                        with col1:
                            st.markdown(f"### Agent: `{node_name.upper()}`")
                        
                        with col2:
                            st.caption(f"Step {step_count}")
                        
                        if node_name == "supervisor":
                            next_step = node_output.get('next_step', 'N/A')
                            task = node_output.get('current_sub_task', 'N/A')
                            st.markdown(f"**Decision:** {next_step}")
                            st.markdown(f"**Task:** {task}")
                        
                        elif node_name == "researcher":
                            findings = node_output.get('research_findings', [])
                            if findings:
                                latest = findings[-1]
                                st.success("✓ Research completed")
                                
                                # Preview with "Show More" button
                                preview_length = 300
                                if len(latest) > preview_length:
                                    st.markdown("**Research Preview:**")
                                    st.info(latest[:preview_length] + "...")
                                    
                                    # Unique key for each expander
                                    with st.expander(f"Show full research (Step {step_count})"):
                                        st.markdown(latest)
                                else:
                                    st.markdown("**Research:**")
                                    st.info(latest)
                        
                        elif node_name == "writer":
                            draft = node_output.get('draft', '')
                            revision = node_output.get('revision_number', 0)
                            st.success(f"✓ Draft {revision} generated ({len(draft)} chars)")
                            
                            # Preview with "Show More" button
                            preview_length = 400
                            if len(draft) > preview_length:
                                st.markdown("**Draft Preview:**")
                                st.info(draft[:preview_length] + "...")
                                
                                # Unique key for each expander
                                with st.expander(f"Show full draft (Step {step_count})"):
                                    st.markdown(draft)
                            else:
                                st.markdown("**Draft:**")
                                st.info(draft)
                        
                        elif node_name == "critiquer":
                            critique = node_output.get('critique_notes', '')
                            if "APPROVED" in critique.upper():
                                st.success("Draft approved")
                            else:
                                st.warning("Revisions requested")
                            
                            # Preview with "Show More" button
                            preview_length = 300
                            if len(critique) > preview_length:
                                st.markdown("**Critique Preview:**")
                                st.info(critique[:preview_length] + "...")
                                
                                # Unique key for each expander
                                with st.expander(f"Show full critique (Step {step_count})"):
                                    st.markdown(critique)
                            else:
                                st.markdown("**Critique:**")
                                st.info(critique)
                        
                        st.divider()
                    
                    time.sleep(0.3)
            
            # Update status when done
            status_placeholder.success("Research complete")
            progress_bar.progress(1.0)
            
            # Debug: Print final state info
            print(f"Final state type: {type(final_state)}")
            print(f"Final state keys: {final_state.keys() if isinstance(final_state, dict) else 'Not a dict'}")
            print(f"Draft exists: {bool(final_state.get('draft') if isinstance(final_state, dict) else False)}")
            print(f"Draft length: {len(final_state.get('draft', '')) if isinstance(final_state, dict) else 0}")
            
        except Exception as e:
            status_placeholder.error("Error occurred")
            st.error(f"An error occurred: {str(e)}")
            st.exception(e)
            final_state = None
        
        # Display final report - IMPROVED LOGIC
        st.divider()
        
        # Try to get the draft from final_state
        final_draft = None
        if final_state and isinstance(final_state, dict):
            final_draft = final_state.get("draft", "")
        
        # If no draft in final_state, search through all states
        if not final_draft or len(final_draft.strip()) < 50:
            print("Searching for draft in all states...")
            for node_name, state in reversed(all_states):
                if isinstance(state, dict) and state.get("draft"):
                    draft_candidate = state.get("draft", "")
                    if len(draft_candidate.strip()) > 50:
                        final_draft = draft_candidate
                        final_state = state
                        print(f"Found draft in {node_name} state")
                        break
        
        if final_draft and len(final_draft.strip()) > 50:
            st.header("Final Research Report")

            # Display report in a nice container
            with st.container():
                st.markdown(final_draft)
            
            st.divider()
            
            # Display metadata
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("Report Statistics")
                revision_count = final_state.get("revision_number", 0) if isinstance(final_state, dict) else 0
                research_count = len(final_state.get("research_findings", [])) if isinstance(final_state, dict) else 0
                word_count = len(final_draft.split())
                
                st.metric("Revisions", revision_count)
                st.metric("Research Sources", research_count)
                st.metric("Word Count", word_count)
                st.metric("Character Count", len(final_draft))
            
            with col2:
                st.subheader("Research Findings")
                if isinstance(final_state, dict) and final_state.get("research_findings"):
                    # Use expander here (safe, outside of workflow)
                    with st.expander("View all research data", expanded=False):
                        for idx, finding in enumerate(final_state.get("research_findings", []), 1):
                            st.markdown(f"**Finding {idx}:**")
                            st.write(finding)
                            if idx < len(final_state.get("research_findings", [])):
                                st.divider()
                else:
                    st.info("No research findings available")
            
            # Download button
            st.download_button(
                label="Download report",
                data=final_draft,
                file_name=f"research_report_{topic.replace(' ', '_')}.txt",
                mime="text/plain",
                use_container_width=True
            )
        else:
            st.error("No report was generated. Please try again.")
            if final_state:
                with st.expander("Debug: view final state"):
                    st.json(final_state if isinstance(final_state, dict) else {"error": "State is not a dictionary"})

# Footer
st.divider()
st.markdown("""
<div style='text-align: center; color: #8A867C; font-size: 0.9rem; padding-top: 0.5rem;'>
    <p>Powered by LangChain, LangGraph, Together AI &amp; Tavily</p>
</div>
""", unsafe_allow_html=True)