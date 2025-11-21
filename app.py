"""
Cold Email Generator - Streamlit Web Application
Main application for generating personalized cold emails using AI.
"""

import streamlit as st
import os
from datetime import datetime
import json
from typing import Dict, List, Optional

# Import custom modules
from utils.llm_config import LLMManager
from utils.web_scraper import WebScraper
from utils.vector_store import PortfolioVectorStore
from utils.portfolio_manager import PortfolioManager
from chains.email_generator import EmailGenerator, EmailTemplateGenerator


# Page configuration
st.set_page_config(
    page_title="AI Cold Email Generator",
    page_icon="✉️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1E88E5;
        text-align: center;
        padding: 1rem 0;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        text-align: center;
        padding-bottom: 2rem;
    }
    .email-box {
        background-color: #f8f9fa;
        padding: 1.5rem;
        border-radius: 10px;
        border-left: 4px solid #1E88E5;
        margin: 1rem 0;
    }
    .subject-line {
        background-color: #e3f2fd;
        padding: 0.8rem;
        border-radius: 5px;
        margin: 0.5rem 0;
        font-weight: 500;
    }
    .stButton>button {
        width: 100%;
    }
    .success-box {
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        padding: 1rem;
        border-radius: 5px;
        margin: 1rem 0;
    }
    </style>
""", unsafe_allow_html=True)


# Initialize session state
def init_session_state():
    """Initialize session state variables."""
    if 'llm_manager' not in st.session_state:
        st.session_state.llm_manager = None
    if 'email_generator' not in st.session_state:
        st.session_state.email_generator = None
    if 'vector_store' not in st.session_state:
        st.session_state.vector_store = None
    if 'portfolio_manager' not in st.session_state:
        st.session_state.portfolio_manager = None
    if 'generated_email' not in st.session_state:
        st.session_state.generated_email = None
    if 'subject_lines' not in st.session_state:
        st.session_state.subject_lines = []
    if 'job_info' not in st.session_state:
        st.session_state.job_info = None
    if 'portfolio_loaded' not in st.session_state:
        st.session_state.portfolio_loaded = False


@st.cache_resource
def load_components():
    """Load and cache all necessary components."""
    try:
        llm_manager = LLMManager()
        email_generator = EmailGenerator(llm_manager.llm)
        template_generator = EmailTemplateGenerator(llm_manager.llm)
        vector_store = PortfolioVectorStore(collection_name="portfolio_main")
        portfolio_manager = PortfolioManager()
        
        return llm_manager, email_generator, template_generator, vector_store, portfolio_manager
    except Exception as e:
        st.error(f"Error loading components: {e}")
        return None, None, None, None, None


def load_portfolio_to_vector_store(vector_store, portfolio_manager):
    """Load portfolio data into vector store."""
    try:
        # Check if already loaded
        stats = vector_store.get_collection_stats()
        if stats['total_items'] > 0:
            return True
        
        # Load from CSV
        portfolio_items = portfolio_manager.get_portfolio_items()
        vector_store.add_multiple_items(portfolio_items)
        return True
    except Exception as e:
        st.error(f"Error loading portfolio: {e}")
        return False


def extract_job_from_url(url: str, scraper: WebScraper) -> Optional[Dict]:
    """Extract job information from URL."""
    try:
        job_data = scraper.extract_job_info(url)
        if 'error' not in job_data:
            return job_data
        return None
    except Exception as e:
        st.error(f"Error scraping URL: {e}")
        return None


def main():
    """Main application function."""
    init_session_state()
    
    # Header
    st.markdown('<div class="main-header">✉️ AI Cold Email Generator</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Generate personalized cold emails powered by AI</div>', unsafe_allow_html=True)
    
    # Load components
    with st.spinner("Loading AI models and components..."):
        llm_manager, email_gen, template_gen, vector_store, portfolio_mgr = load_components()
    
    if not llm_manager:
        st.error("Failed to load components. Please check your API key and try again.")
        return
    
    # Load portfolio data
    if not st.session_state.portfolio_loaded:
        with st.spinner("Loading portfolio data..."):
            if load_portfolio_to_vector_store(vector_store, portfolio_mgr):
                st.session_state.portfolio_loaded = True
                st.success("✓ Portfolio loaded successfully!")
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ Settings")
        
        # Candidate information
        st.subheader("Your Information")
        candidate_name = st.text_input("Your Name", value="Alex Johnson", key="candidate_name")
        
        # Email customization
        st.subheader("Email Customization")
        
        tone = st.selectbox(
            "Email Tone",
            options=["professional", "friendly", "enthusiastic", "confident", "casual", "humble"],
            index=0,
            help="Choose the tone of your email"
        )
        
        length = st.selectbox(
            "Email Length",
            options=["short", "medium", "long"],
            index=1,
            help="short: 150-200 words, medium: 200-300 words, long: 300-400 words"
        )
        
        num_matches = st.slider(
            "Portfolio Matches",
            min_value=1,
            max_value=5,
            value=3,
            help="Number of portfolio items to include"
        )
        
        st.divider()
        
        # Portfolio stats
        st.subheader("📊 Portfolio Stats")
        if st.session_state.portfolio_loaded:
            stats = vector_store.get_collection_stats()
            summary = portfolio_mgr.get_summary()
            st.metric("Total Projects", summary['total_items'])
            st.metric("Categories", len(summary['categories']))
            st.metric("Skills", summary['total_skills'])
    
    # Main content area
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.header("📝 Job Input")
        
        # Input method selection
        input_method = st.radio(
            "Choose input method:",
            options=["Paste Job Description", "Enter Job URL"],
            horizontal=True
        )
        
        job_content = ""
        
        if input_method == "Paste Job Description":
            job_content = st.text_area(
                "Job Description",
                height=300,
                placeholder="Paste the complete job description here...",
                help="Copy and paste the job posting text"
            )
        else:
            job_url = st.text_input(
                "Job Posting URL",
                placeholder="https://example.com/job-posting",
                help="Enter the URL of the job posting"
            )
            
            if job_url and st.button("🔍 Fetch Job Info"):
                with st.spinner("Extracting job information from URL..."):
                    scraper = WebScraper()
                    job_data = extract_job_from_url(job_url, scraper)
                    
                    if job_data:
                        job_content = job_data.get('page_content', '')
                        st.success("✓ Job information extracted!")
                        
                        # Display extracted info
                        with st.expander("View Extracted Information"):
                            st.write(f"**Title:** {job_data.get('title', 'N/A')}")
                            st.write(f"**Company:** {job_data.get('company', 'N/A')}")
                            st.write(f"**Skills Found:** {', '.join(job_data.get('skills', [])[:10])}")
        
        # Generate button
        generate_button = st.button("🚀 Generate Cold Email", type="primary", use_container_width=True)
        
        if generate_button and job_content:
            with st.spinner("🤖 AI is crafting your personalized email..."):
                try:
                    # Extract job information
                    job_info = llm_manager.extract_job_information(job_content)
                    st.session_state.job_info = job_info
                    
                    # Find relevant portfolio matches
                    query = f"{job_info.get('job_title', '')} {' '.join(job_info.get('skills', []))}"
                    results = vector_store.query_relevant_items(query, n_results=num_matches)
                    portfolio_matches = vector_store.format_results_for_email(results)
                    
                    # Generate email
                    email = email_gen.generate_cold_email(
                        job_info=job_info,
                        portfolio_matches=portfolio_matches,
                        candidate_name=candidate_name,
                        tone=tone,
                        length=length
                    )
                    st.session_state.generated_email = email
                    
                    # Generate subject lines
                    subjects = email_gen.generate_subject_lines(job_info, email, num_options=5)
                    st.session_state.subject_lines = subjects
                    
                    st.success("✓ Email generated successfully!")
                    
                except Exception as e:
                    st.error(f"Error generating email: {e}")
        
        elif generate_button:
            st.warning("⚠️ Please provide job information first!")
    
    with col2:
        st.header("✉️ Generated Email")
        
        if st.session_state.generated_email:
            # Subject lines
            st.subheader("📧 Subject Line Options")
            
            selected_subject = None
            if st.session_state.subject_lines:
                selected_subject = st.radio(
                    "Choose a subject line:",
                    options=st.session_state.subject_lines,
                    index=0
                )
            
            st.divider()
            
            # Email body
            st.subheader("📄 Email Body")
            
            # Display in a nice box
            st.markdown(f'<div class="email-box">{st.session_state.generated_email}</div>', unsafe_allow_html=True)
            
            # Action buttons
            st.divider()
            col_btn1, col_btn2, col_btn3 = st.columns(3)
            
            with col_btn1:
                if st.button("📋 Copy Email"):
                    full_email = f"Subject: {selected_subject}\n\n{st.session_state.generated_email}"
                    st.code(full_email, language=None)
                    st.success("Email ready to copy!")
            
            with col_btn2:
                if st.button("💾 Download"):
                    full_email = f"Subject: {selected_subject}\n\n{st.session_state.generated_email}"
                    st.download_button(
                        label="Download as TXT",
                        data=full_email,
                        file_name=f"cold_email_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                        mime="text/plain"
                    )
            
            with col_btn3:
                if st.button("🔄 Regenerate"):
                    st.rerun()
            
            # Email customization options
            st.divider()
            st.subheader("✨ Customize Email")
            
            col_custom1, col_custom2 = st.columns(2)
            
            with col_custom1:
                if st.button("🎨 Change Tone"):
                    with st.spinner("Adjusting tone..."):
                        new_tone = st.selectbox(
                            "Select new tone:",
                            options=["professional", "friendly", "enthusiastic", "confident", "casual", "humble"],
                            key="new_tone_select"
                        )
                        if st.button("Apply Tone", key="apply_tone"):
                            adjusted = email_gen.adjust_tone(st.session_state.generated_email, new_tone)
                            st.session_state.generated_email = adjusted
                            st.success(f"✓ Tone changed to {new_tone}")
                            st.rerun()
            
            with col_custom2:
                if st.button("✏️ Improve Email"):
                    focus_area = st.selectbox(
                        "Focus on:",
                        options=["clarity", "impact", "personalization", "brevity", "enthusiasm", "professionalism"],
                        key="focus_select"
                    )
                    if st.button("Apply Improvement", key="apply_improve"):
                        with st.spinner("Improving email..."):
                            improved = email_gen.improve_email(st.session_state.generated_email, focus=focus_area)
                            st.session_state.generated_email = improved
                            st.success(f"✓ Email improved with focus on {focus_area}")
                            st.rerun()
            
            # Job info display
            if st.session_state.job_info:
                with st.expander("📊 View Job Analysis"):
                    job_info = st.session_state.job_info
                    st.write(f"**Job Title:** {job_info.get('job_title', 'N/A')}")
                    st.write(f"**Company:** {job_info.get('company', 'N/A')}")
                    st.write(f"**Job Type:** {job_info.get('job_type', 'N/A')}")
                    st.write(f"**Experience Level:** {job_info.get('experience_level', 'N/A')}")
                    
                    if job_info.get('skills'):
                        st.write("**Skills Required:**")
                        st.write(", ".join(job_info['skills'][:10]))
                    
                    if job_info.get('requirements'):
                        st.write("**Key Requirements:**")
                        for i, req in enumerate(job_info['requirements'][:5], 1):
                            st.write(f"{i}. {req}")
        
        else:
            st.info("👈 Enter job information and click 'Generate Cold Email' to get started!")
            
            # Sample preview
            st.subheader("📖 How it works")
            st.markdown("""
            1. **Input Job Information**: Paste a job description or enter a job URL
            2. **AI Analysis**: Our AI extracts key requirements and matches with your portfolio
            3. **Email Generation**: Get a personalized cold email tailored to the job
            4. **Customize**: Adjust tone, length, and improve the email
            5. **Send**: Copy or download your email and send it!
            """)
            
            st.subheader("✨ Features")
            st.markdown("""
            - 🎯 **Personalized Content** based on job requirements
            - 🤖 **AI-Powered** matching with your portfolio
            - 🎨 **Multiple Tones** (professional, friendly, enthusiastic, etc.)
            - 📏 **Length Control** (short, medium, long)
            - ✏️ **Email Improvement** with focus areas
            - 📧 **Subject Line Suggestions**
            - 💾 **Download & Copy** functionality
            """)
    
    # Footer
    st.divider()
    st.markdown("""
        <div style='text-align: center; color: #666; padding: 2rem 0;'>
            <p>Built with ❤️ using Streamlit, LangChain, and Groq AI</p>
            <p style='font-size: 0.9rem;'>💡 Tip: Update your portfolio in data/portfolio.csv for better matches</p>
        </div>
    """, unsafe_allow_html=True)


# Additional pages
def portfolio_page():
    """Portfolio management page."""
    st.title("📁 Portfolio Management")
    
    portfolio_mgr = PortfolioManager()
    portfolio_mgr.load_portfolio()
    
    # Display current portfolio
    st.header("Current Portfolio")
    summary = portfolio_mgr.get_summary()
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Items", summary['total_items'])
    with col2:
        st.metric("Projects", summary['projects'])
    with col3:
        st.metric("Experience", summary['experience'])
    with col4:
        st.metric("Skills", summary['total_skills'])
    
    # Display portfolio items
    st.subheader("Portfolio Items")
    df = portfolio_mgr.df
    st.dataframe(df, use_container_width=True)
    
    # Add new item
    st.header("Add New Portfolio Item")
    
    with st.form("add_portfolio_item"):
        title = st.text_input("Title")
        category = st.text_input("Category")
        skills = st.text_input("Skills (comma-separated)")
        item_type = st.selectbox("Type", options=["project", "experience"])
        content = st.text_area("Description")
        
        submitted = st.form_submit_button("Add Item")
        
        if submitted:
            try:
                skills_list = [s.strip() for s in skills.split(',')]
                portfolio_mgr.add_portfolio_item(
                    title=title,
                    category=category,
                    skills=skills_list,
                    item_type=item_type,
                    content=content
                )
                st.success("✓ Portfolio item added successfully!")
                st.rerun()
            except Exception as e:
                st.error(f"Error adding item: {e}")


if __name__ == "__main__":
    # Multipage setup
    pages = {
        "Email Generator": main,
        "Portfolio Manager": portfolio_page
    }
    
    # Simple page selector
    page = st.sidebar.selectbox("Navigate", list(pages.keys()))
    pages[page]()
