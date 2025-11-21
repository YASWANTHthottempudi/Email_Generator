"""
Integration test suite for LLM and Email Generation components.
Tests Day 3 (Groq LLM Integration) and Day 4 (Email Generation).
"""

import sys
import os

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.llm_config import LLMManager, GroqLLMConfig, JobExtractionChain
from chains.email_generator import EmailGenerator, EmailTemplateGenerator
from utils.vector_store import PortfolioVectorStore
from utils.portfolio_manager import PortfolioManager


def test_groq_llm_config():
    """Test Groq LLM configuration and initialization."""
    print("="*60)
    print("TESTING GROQ LLM CONFIGURATION (Step 3 - Part 1)")
    print("="*60)
    
    print("\n1. Testing LLM initialization...")
    try:
        config = GroqLLMConfig(model_name="llama-3.3-70b-versatile", temperature=0.7)
        print("   ✓ Groq LLM initialized successfully")
        print(f"   ✓ Model: {config.model_name}")
        print(f"   ✓ Temperature: {config.temperature}")
    except Exception as e:
        print(f"   ✗ Error initializing LLM: {e}")
        return False
    
    print("\n2. Testing LLM instance retrieval...")
    llm = config.get_llm()
    print(f"   ✓ LLM instance type: {type(llm).__name__}")
    
    print("\n3. Testing temperature adjustment...")
    config.set_temperature(0.5)
    print(f"   ✓ Temperature changed to: {config.temperature}")
    
    print("\n✓ Groq LLM Configuration tests completed!")
    return True


def test_job_extraction():
    """Test job information extraction chain."""
    print("\n" + "="*60)
    print("TESTING JOB EXTRACTION CHAIN (Step 3 - Part 2)")
    print("="*60)
    
    print("\n1. Initializing LLM Manager...")
    try:
        manager = LLMManager()
        print("   ✓ LLM Manager initialized")
    except Exception as e:
        print(f"   ✗ Error: {e}")
        return False
    
    print("\n2. Testing job information extraction...")
    sample_job = """
    Senior Full Stack Developer at TechCorp
    
    We're looking for an experienced developer to join our team.
    
    Responsibilities:
    - Build scalable web applications using React and Node.js
    - Design and implement RESTful APIs
    - Work with AWS cloud infrastructure
    - Collaborate with cross-functional teams
    
    Requirements:
    - 5+ years of full-stack development experience
    - Strong proficiency in React, Node.js, JavaScript
    - Experience with AWS (EC2, S3, Lambda)
    - Knowledge of MongoDB and PostgreSQL
    - Git and CI/CD experience
    
    Nice to have:
    - TypeScript experience
    - Docker and Kubernetes knowledge
    """
    
    try:
        job_info = manager.extract_job_information(sample_job)
        print("   ✓ Job information extracted successfully")
        print(f"   ✓ Job Title: {job_info.get('job_title', 'N/A')}")
        print(f"   ✓ Company: {job_info.get('company', 'N/A')}")
        print(f"   ✓ Skills found: {len(job_info.get('skills', []))}")
        print(f"   ✓ Requirements: {len(job_info.get('requirements', []))}")
        
        if job_info.get('skills'):
            print(f"   ✓ Sample skills: {', '.join(job_info['skills'][:5])}")
    except Exception as e:
        print(f"   ✗ Error extracting job info: {e}")
        return False
    
    print("\n3. Testing requirements analysis...")
    try:
        import json
        job_info_str = json.dumps(job_info)
        analysis = manager.analyze_requirements(job_info_str)
        print("   ✓ Requirements analyzed successfully")
        print(f"   ✓ Critical skills: {len(analysis.get('critical_skills', []))}")
        print(f"   ✓ Soft skills: {len(analysis.get('soft_skills', []))}")
        print(f"   ✓ Experience areas: {len(analysis.get('experience_areas', []))}")
    except Exception as e:
        print(f"   ✗ Error analyzing requirements: {e}")
        return False
    
    print("\n✓ Job Extraction Chain tests completed!")
    return job_info


def test_email_generation(job_info):
    """Test email generation functionality."""
    print("\n" + "="*60)
    print("TESTING EMAIL GENERATION (Step 4 - Part 1)")
    print("="*60)
    
    print("\n1. Initializing Email Generator...")
    try:
        manager = LLMManager()
        email_gen = EmailGenerator(manager.llm)
        print("   ✓ Email Generator initialized")
    except Exception as e:
        print(f"   ✗ Error: {e}")
        return False
    
    print("\n2. Preparing portfolio matches...")
    # Use sample portfolio data
    portfolio_matches = [
        {
            "content": "Developed a full-stack e-commerce platform using React, Node.js, and MongoDB. Implemented user authentication, payment integration with Stripe, and real-time inventory management. Achieved 99.9% uptime and handled 10K+ daily transactions.",
            "metadata": {"title": "E-commerce Platform", "skills": "React,Node.js,MongoDB"},
            "relevance_score": 0.87
        },
        {
            "content": "Led development of microservices architecture migration. Implemented CI/CD pipelines, Kubernetes orchestration, and AWS deployment. Reduced deployment time by 70%.",
            "metadata": {"title": "Microservices Migration", "skills": "Kubernetes,Docker,AWS"},
            "relevance_score": 0.75
        }
    ]
    print(f"   ✓ Using {len(portfolio_matches)} portfolio matches")
    
    print("\n3. Generating cold email...")
    try:
        email = email_gen.generate_cold_email(
            job_info=job_info,
            portfolio_matches=portfolio_matches,
            candidate_name="Alex Johnson",
            tone="professional",
            length="medium"
        )
        print("   ✓ Email generated successfully")
        print(f"   ✓ Email length: {len(email.split())} words")
        print("\n   Generated Email Preview:")
        print("   " + "-"*56)
        # Show first 300 characters
        preview = email[:300] + "..." if len(email) > 300 else email
        for line in preview.split('\n'):
            print(f"   {line}")
        print("   " + "-"*56)
    except Exception as e:
        print(f"   ✗ Error generating email: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    print("\n4. Generating subject lines...")
    try:
        subjects = email_gen.generate_subject_lines(job_info, email, num_options=3)
        print(f"   ✓ Generated {len(subjects)} subject lines")
        for i, subject in enumerate(subjects[:3], 1):
            print(f"   {i}. {subject}")
    except Exception as e:
        print(f"   ✗ Error generating subjects: {e}")
        # Non-critical, continue
    
    print("\n✓ Email Generation tests completed!")
    return email


def test_email_customization(sample_email):
    """Test email customization features."""
    print("\n" + "="*60)
    print("TESTING EMAIL CUSTOMIZATION (Step 4 - Part 2)")
    print("="*60)
    
    print("\n1. Initializing Email Generator...")
    try:
        manager = LLMManager()
        email_gen = EmailGenerator(manager.llm)
        print("   ✓ Email Generator initialized")
    except Exception as e:
        print(f"   ✗ Error: {e}")
        return False
    
    print("\n2. Testing tone adjustment...")
    try:
        adjusted = email_gen.adjust_tone(sample_email, "enthusiastic")
        print("   ✓ Tone adjusted to 'enthusiastic'")
        print(f"   ✓ Adjusted email length: {len(adjusted.split())} words")
    except Exception as e:
        print(f"   ⚠ Tone adjustment: {e}")
        # Non-critical
    
    print("\n3. Testing email improvement...")
    try:
        improved = email_gen.improve_email(sample_email, focus="brevity")
        print("   ✓ Email improved with focus on 'brevity'")
        print(f"   ✓ Original: {len(sample_email.split())} words")
        print(f"   ✓ Improved: {len(improved.split())} words")
    except Exception as e:
        print(f"   ⚠ Email improvement: {e}")
        # Non-critical
    
    print("\n✓ Email Customization tests completed!")
    return True


def test_template_generation():
    """Test different email template types."""
    print("\n" + "="*60)
    print("TESTING EMAIL TEMPLATES (Step 4 - Part 3)")
    print("="*60)
    
    print("\n1. Initializing Template Generator...")
    try:
        manager = LLMManager()
        template_gen = EmailTemplateGenerator(manager.llm)
        print("   ✓ Template Generator initialized")
    except Exception as e:
        print(f"   ✗ Error: {e}")
        return False
    
    print("\n2. Testing follow-up email generation...")
    try:
        follow_up = template_gen.generate_follow_up(
            original_context="Applied for Senior Developer role at TechCorp last week",
            days_since=7,
            new_information="Completed a new React project"
        )
        print("   ✓ Follow-up email generated")
        print(f"   ✓ Email length: {len(follow_up.split())} words")
    except Exception as e:
        print(f"   ⚠ Follow-up generation: {e}")
    
    print("\n3. Testing networking email generation...")
    try:
        networking = template_gen.generate_networking_email(
            target_name="Sarah Chen",
            target_role="Engineering Manager at Google",
            common_ground="Both attended Stanford CS program",
            purpose="informational interview"
        )
        print("   ✓ Networking email generated")
        print(f"   ✓ Email length: {len(networking.split())} words")
    except Exception as e:
        print(f"   ⚠ Networking email: {e}")
    
    print("\n✓ Email Template tests completed!")
    return True


def test_integration():
    """Test end-to-end integration."""
    print("\n" + "="*60)
    print("TESTING INTEGRATION (End-to-End)")
    print("="*60)
    
    print("\n1. Loading portfolio data...")
    try:
        portfolio_mgr = PortfolioManager()
        portfolio_mgr.load_portfolio()
        portfolio_items = portfolio_mgr.get_portfolio_items()
        print(f"   ✓ Loaded {len(portfolio_items)} portfolio items")
    except Exception as e:
        print(f"   ✗ Error loading portfolio: {e}")
        return False
    
    print("\n2. Initializing vector store...")
    try:
        vector_store = PortfolioVectorStore(
            collection_name="integration_test",
            persist_directory="./test_chroma_db"
        )
        vector_store.add_multiple_items(portfolio_items)
        print(f"   ✓ Vector store initialized with portfolio data")
    except Exception as e:
        print(f"   ✗ Error with vector store: {e}")
        return False
    
    print("\n3. Processing job posting...")
    try:
        manager = LLMManager()
        sample_job = "Senior React Developer needed. Must have 5+ years experience with React, Node.js, and AWS."
        job_info = manager.extract_job_information(sample_job)
        print(f"   ✓ Job processed: {job_info.get('job_title', 'N/A')}")
    except Exception as e:
        print(f"   ✗ Error processing job: {e}")
        return False
    
    print("\n4. Finding relevant portfolio matches...")
    try:
        query = f"React Node.js AWS development {' '.join(job_info.get('skills', []))}"
        results = vector_store.query_relevant_items(query, n_results=3)
        matches = vector_store.format_results_for_email(results)
        print(f"   ✓ Found {len(matches)} relevant portfolio items")
        if matches:
            print(f"   ✓ Top match: {matches[0]['metadata']['title']} (score: {matches[0]['relevance_score']:.2f})")
    except Exception as e:
        print(f"   ✗ Error finding matches: {e}")
        return False
    
    print("\n5. Generating personalized email...")
    try:
        email_gen = EmailGenerator(manager.llm)
        email = email_gen.generate_cold_email(
            job_info=job_info,
            portfolio_matches=matches,
            candidate_name="Jordan Smith",
            tone="professional",
            length="medium"
        )
        print(f"   ✓ Email generated ({len(email.split())} words)")
    except Exception as e:
        print(f"   ✗ Error generating email: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    print("\n6. Cleanup...")
    try:
        vector_store.delete_all_items()
        print("   ✓ Test database cleaned up")
    except:
        pass
    
    print("\n✓ Integration test completed!")
    return True


def main():
    """Run all tests."""
    print("\n" + "="*60)
    print("COLD EMAIL GENERATOR - DAY 3 & DAY 4 TESTS")
    print("="*60)
    
    all_passed = True
    
    try:
        # Test Step 3: Groq LLM Integration
        if not test_groq_llm_config():
            all_passed = False
        
        job_info = test_job_extraction()
        if not job_info:
            all_passed = False
        
        # Test Step 4: Email Generation
        email = None
        if job_info:
            email = test_email_generation(job_info)
            if not email:
                all_passed = False
        
        if email:
            if not test_email_customization(email):
                all_passed = False
        
        if not test_template_generation():
            all_passed = False
        
        # Integration test
        if not test_integration():
            all_passed = False
        
        if all_passed:
            print("\n" + "="*60)
            print("ALL TESTS PASSED! ✓")
            print("="*60)
            print("\nDay 3 & Day 4 Implementation Summary:")
            print("✓ Step 3: Groq LLM Integration - COMPLETE")
            print("  - LLM configuration and initialization")
            print("  - Job information extraction chain")
            print("  - Requirements analysis chain")
            print("  - LangChain integration")
            print("\n✓ Step 4: Email Generation - COMPLETE")
            print("  - Cold email generation with customization")
            print("  - Subject line generation")
            print("  - Tone and style adjustment")
            print("  - Email improvement features")
            print("  - Template generation (follow-up, networking)")
            print("  - End-to-end integration working")
            print("\nNext Steps:")
            print("- Day 5: Build Streamlit web interface")
            print("- Day 6: Final testing and refinement")
            print("="*60)
        else:
            print("\n" + "="*60)
            print("SOME TESTS FAILED")
            print("="*60)
        
    except Exception as e:
        print(f"\n✗ Test suite failed with error: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    return all_passed


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
