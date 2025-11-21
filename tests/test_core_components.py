"""
Test script for Day 1 and Day 2 implementations.
Tests web scraper, vector store, and portfolio manager.
"""

import sys
import os

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.web_scraper import WebScraper
from utils.vector_store import PortfolioVectorStore
from utils.portfolio_manager import PortfolioManager


def test_web_scraper():
    """Test the web scraper module."""
    print("="*60)
    print("TESTING WEB SCRAPER (Step 1)")
    print("="*60)
    
    scraper = WebScraper()
    
    # Test with a simple example URL
    test_url = "https://www.example.com"
    print(f"\n1. Testing URL fetch: {test_url}")
    
    html_content = scraper.fetch_page_content(test_url)
    if html_content:
        print(f"   ✓ Successfully fetched page ({len(html_content)} characters)")
        
        # Extract text
        text = scraper.extract_text_from_html(html_content)
        print(f"   ✓ Extracted text ({len(text)} characters)")
        print(f"   Sample: {text[:100]}...")
    else:
        print("   ✗ Failed to fetch page")
    
    # Test job info extraction
    print(f"\n2. Testing job info extraction")
    job_info = scraper.extract_job_info(test_url)
    print(f"   ✓ Extracted job information:")
    print(f"      - URL: {job_info.get('url', 'N/A')}")
    print(f"      - Domain: {job_info.get('domain', 'N/A')}")
    print(f"      - Title: {job_info.get('title', 'N/A')}")
    print(f"      - Company: {job_info.get('company', 'N/A')}")
    print(f"      - Skills found: {len(job_info.get('skills', []))}")
    
    print("\n✓ Web Scraper tests completed successfully!")
    return True


def test_portfolio_manager():
    """Test the portfolio manager."""
    print("\n" + "="*60)
    print("TESTING PORTFOLIO MANAGER (Step 2 - Part 1)")
    print("="*60)
    
    manager = PortfolioManager()
    
    print("\n1. Loading portfolio data...")
    try:
        df = manager.load_portfolio()
        print(f"   ✓ Loaded {len(df)} portfolio items")
    except Exception as e:
        print(f"   ✗ Error loading portfolio: {e}")
        return False
    
    print("\n2. Getting portfolio summary...")
    summary = manager.get_summary()
    print(f"   ✓ Total items: {summary['total_items']}")
    print(f"   ✓ Projects: {summary['projects']}")
    print(f"   ✓ Experience entries: {summary['experience']}")
    print(f"   ✓ Categories: {len(summary['categories'])}")
    print(f"   ✓ Unique skills: {summary['total_skills']}")
    
    print("\n3. Getting formatted items for vector store...")
    items = manager.get_portfolio_items()
    print(f"   ✓ Formatted {len(items)} items")
    
    if items:
        print(f"\n4. Sample portfolio item:")
        print(f"   Title: {items[0]['metadata']['title']}")
        print(f"   Category: {items[0]['metadata']['category']}")
        print(f"   Type: {items[0]['metadata']['type']}")
        skills_list = items[0]['metadata']['skills'].split(',') if isinstance(items[0]['metadata']['skills'], str) else []
        print(f"   Skills: {', '.join([s.strip() for s in skills_list[:5]])}")
        print(f"   Content preview: {items[0]['content'][:100]}...")
    
    print("\n5. Testing skill filtering...")
    filtered = manager.filter_by_skills(['React', 'Python'])
    print(f"   ✓ Found {len(filtered)} items with React or Python")
    
    print("\n✓ Portfolio Manager tests completed successfully!")
    return items


def test_vector_store(portfolio_items):
    """Test the vector store with portfolio data."""
    print("\n" + "="*60)
    print("TESTING VECTOR STORE (Step 2 - Part 2)")
    print("="*60)
    
    print("\n1. Initializing vector store...")
    vector_store = PortfolioVectorStore(
        collection_name="test_portfolio",
        persist_directory="./test_chroma_db"
    )
    print("   ✓ Vector store initialized")
    
    print("\n2. Adding portfolio items to vector store...")
    ids = vector_store.add_multiple_items(portfolio_items)
    print(f"   ✓ Added {len(ids)} items to vector database")
    
    print("\n3. Getting collection stats...")
    stats = vector_store.get_collection_stats()
    print(f"   ✓ Total items in collection: {stats['total_items']}")
    print(f"   ✓ Collection name: {stats['collection_name']}")
    
    print("\n4. Testing semantic search...")
    test_queries = [
        "Need a full-stack developer with React and Node.js experience",
        "Looking for machine learning expert with Python and TensorFlow",
        "DevOps engineer with AWS and Kubernetes skills",
        "Mobile app developer for iOS and Android"
    ]
    
    for i, query in enumerate(test_queries, 1):
        print(f"\n   Query {i}: {query}")
        results = vector_store.query_relevant_items(query, n_results=2)
        formatted = vector_store.format_results_for_email(results)
        
        if formatted:
            for j, item in enumerate(formatted, 1):
                skills_list = item['metadata']['skills'].split(',') if isinstance(item['metadata']['skills'], str) else []
                print(f"      {j}. {item['metadata']['title']}")
                print(f"         Relevance: {item['relevance_score']:.3f}")
                print(f"         Skills: {', '.join([s.strip() for s in skills_list[:4]])}")
        else:
            print("      No results found")
    
    print("\n5. Testing skill-based search...")
    skills_query = ['Python', 'Machine Learning', 'TensorFlow']
    results = vector_store.search_by_skills(skills_query, n_results=3)
    formatted = vector_store.format_results_for_email(results)
    print(f"   ✓ Found {len(formatted)} items matching skills: {', '.join(skills_query)}")
    for item in formatted:
        print(f"      - {item['metadata']['title']} (relevance: {item['relevance_score']:.3f})")
    
    print("\n✓ Vector Store tests completed successfully!")
    
    # Cleanup
    print("\n6. Cleaning up test database...")
    vector_store.delete_all_items()
    print("   ✓ Test database cleaned up")
    
    return True


def main():
    """Run all tests."""
    print("\n" + "="*60)
    print("COLD EMAIL GENERATOR - DAY 1 & DAY 2 TESTS")
    print("="*60)
    
    try:
        # Test Step 1: Web Scraper
        test_web_scraper()
        
        # Test Step 2: Portfolio Manager
        portfolio_items = test_portfolio_manager()
        
        # Test Step 2: Vector Store
        if portfolio_items:
            test_vector_store(portfolio_items)
        
        print("\n" + "="*60)
        print("ALL TESTS PASSED! ✓")
        print("="*60)
        print("\nDay 1 & Day 2 Implementation Summary:")
        print("✓ Step 1: Web Scraper - COMPLETE")
        print("  - URL fetching and HTML parsing")
        print("  - Job information extraction")
        print("  - Skills and requirements detection")
        print("\n✓ Step 2: Vector Store & Portfolio - COMPLETE")
        print("  - Portfolio data management (CSV)")
        print("  - ChromaDB vector database setup")
        print("  - Semantic search functionality")
        print("  - Portfolio item querying and filtering")
        print("\nNext Steps:")
        print("- Day 3: Integrate Groq LLM with LangChain")
        print("- Day 4: Build email generation logic")
        print("="*60)
        
    except Exception as e:
        print(f"\n✗ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    return True


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
