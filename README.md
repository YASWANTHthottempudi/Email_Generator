# Cold Email Generator

A GenAI-powered cold email generator that creates personalized outreach emails by analyzing job postings and matching them with portfolio data using vector embeddings and LLM capabilities.

## 🚀 Features

- **Web Scraping**: Extract job information from career page URLs
- **Vector Database**: Store and query portfolio data using ChromaDB with semantic search
- **Portfolio Management**: Manage projects, skills, and experience in CSV format
- **AI-Powered**: Groq LLM integration for intelligent email generation
- **Interactive UI**: Streamlit web interface for easy access

## 📋 Prerequisites

- Python 3.9+
- Virtual environment
- Groq API key

## 🛠️ Installation

1. **Clone the repository**
   ```bash
   cd Email_Generated
   ```

2. **Create and activate virtual environment**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On macOS/Linux
   # or
   venv\Scripts\activate  # On Windows
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   
   Create a `.env` file in the root directory:
   ```
   GROQ_API_KEY=your_groq_api_key_here
   ```

## 📁 Project Structure

```
Email_Generated/
├── .env                          # Environment variables (API keys)
├── .gitignore                    # Git ignore file
├── requirements.txt              # Python dependencies
├── IMPLEMENTATION_PLAN.md        # Detailed implementation plan
├── README.md                     # This file
├── app.py                        # Main Streamlit application (coming soon)
├── data/
│   └── portfolio.csv             # Portfolio data (15 sample entries)
├── utils/
│   ├── __init__.py              # Package initialization
│   ├── web_scraper.py           # Web scraping utilities
│   ├── vector_store.py          # ChromaDB integration
│   ├── llm_config.py            # Groq/LangChain setup (coming soon)
│   └── portfolio_manager.py     # Portfolio management
├── chains/
│   └── email_generator.py       # Email generation logic (coming soon)
├── prompts/
│   ├── extraction_prompts.py    # Job extraction prompts (coming soon)
│   └── email_prompts.py         # Email generation prompts (coming soon)
└── tests/
    └── test_day1_day2.py        # Day 1 & 2 test suite
```

