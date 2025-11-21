"""
Web scraper module for extracting job postings and company information from career pages.
"""

import requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse
import re
import json
from typing import Dict, List, Optional


class WebScraper:
    """Web scraper for extracting job information from URLs."""
    
    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
    
    def fetch_page_content(self, url: str) -> Optional[str]:
        """
        Fetch HTML content from a URL.
        
        Args:
            url: The URL to fetch
            
        Returns:
            HTML content as string, or None if fetch fails
        """
        try:
            response = requests.get(url, headers=self.headers, timeout=10)
            response.raise_for_status()
            return response.text
        except requests.RequestException as e:
            print(f"Error fetching URL {url}: {e}")
            return None
    
    def extract_text_from_html(self, html_content: str) -> str:
        """
        Extract clean text from HTML content.
        
        Args:
            html_content: Raw HTML string
            
        Returns:
            Cleaned text content
        """
        soup = BeautifulSoup(html_content, 'lxml')
        
        # Remove script and style elements
        for script in soup(["script", "style", "header", "footer", "nav"]):
            script.decompose()
        
        # Get text and clean it up
        text = soup.get_text(separator=' ', strip=True)
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        return text.strip()
    
    def extract_job_info(self, url: str) -> Dict:
        """
        Extract job posting information from a URL.
        
        Args:
            url: URL of the job posting
            
        Returns:
            Dictionary containing extracted job information
        """
        html_content = self.fetch_page_content(url)
        if not html_content:
            return {"error": "Failed to fetch page content"}
        
        soup = BeautifulSoup(html_content, 'lxml')
        
        # Extract text content
        page_text = self.extract_text_from_html(html_content)
        
        # Try to extract common job posting elements
        job_info = {
            "url": url,
            "domain": urlparse(url).netloc,
            "page_content": page_text,
            "title": self._extract_title(soup),
            "company": self._extract_company(soup, url),
            "description": self._extract_description(soup),
            "requirements": self._extract_requirements(page_text),
            "skills": self._extract_skills(page_text)
        }
        
        return job_info
    
    def _extract_title(self, soup: BeautifulSoup) -> str:
        """Extract job title from page."""
        # Try common title tags
        title_tag = soup.find('title')
        if title_tag:
            return title_tag.get_text().strip()
        
        # Try h1 tags
        h1_tag = soup.find('h1')
        if h1_tag:
            return h1_tag.get_text().strip()
        
        return "Title not found"
    
    def _extract_company(self, soup: BeautifulSoup, url: str) -> str:
        """Extract company name from page or URL."""
        # Try meta tags
        og_site = soup.find('meta', property='og:site_name')
        if og_site and og_site.get('content'):
            return og_site['content']
        
        # Extract from URL domain
        domain = urlparse(url).netloc
        company = domain.replace('www.', '').split('.')[0]
        return company.capitalize()
    
    def _extract_description(self, soup: BeautifulSoup) -> str:
        """Extract job description from page."""
        # Try meta description
        meta_desc = soup.find('meta', attrs={'name': 'description'})
        if meta_desc and meta_desc.get('content'):
            return meta_desc['content']
        
        # Try common class names for job descriptions
        common_classes = ['job-description', 'description', 'job-details', 'content']
        for class_name in common_classes:
            desc_div = soup.find('div', class_=re.compile(class_name, re.I))
            if desc_div:
                return desc_div.get_text(separator=' ', strip=True)[:500]
        
        return "Description not found"
    
    def _extract_requirements(self, text: str) -> List[str]:
        """Extract job requirements from text."""
        requirements = []
        
        # Look for requirements section
        req_pattern = r'(?:requirements?|qualifications?|what (?:you\'ll need|we\'re looking for))[:\s]+(.*?)(?:responsibilities|benefits|what (?:you\'ll do|we offer)|$)'
        match = re.search(req_pattern, text, re.IGNORECASE | re.DOTALL)
        
        if match:
            req_text = match.group(1)
            # Split by common delimiters
            items = re.split(r'[•\n\-\*]', req_text)
            requirements = [item.strip() for item in items if item.strip() and len(item.strip()) > 10][:10]
        
        return requirements
    
    def _extract_skills(self, text: str) -> List[str]:
        """Extract skills mentioned in the job posting."""
        # Common tech skills and keywords
        skill_keywords = [
            'python', 'java', 'javascript', 'react', 'node', 'angular', 'vue',
            'sql', 'nosql', 'mongodb', 'postgresql', 'mysql',
            'aws', 'azure', 'gcp', 'cloud', 'docker', 'kubernetes',
            'machine learning', 'ai', 'deep learning', 'nlp',
            'data science', 'data analysis', 'analytics',
            'api', 'rest', 'graphql', 'microservices',
            'agile', 'scrum', 'devops', 'ci/cd',
            'git', 'github', 'gitlab',
            'html', 'css', 'typescript', 'c++', 'c#', 'ruby', 'php', 'go', 'rust'
        ]
        
        text_lower = text.lower()
        found_skills = []
        
        for skill in skill_keywords:
            if skill in text_lower:
                found_skills.append(skill)
        
        return list(set(found_skills))[:15]  # Return unique skills, max 15
    
    def scrape_multiple_jobs(self, urls: List[str]) -> List[Dict]:
        """
        Scrape multiple job posting URLs.
        
        Args:
            urls: List of job posting URLs
            
        Returns:
            List of dictionaries containing job information
        """
        jobs = []
        for url in urls:
            print(f"Scraping: {url}")
            job_info = self.extract_job_info(url)
            jobs.append(job_info)
        
        return jobs
    
    def save_to_json(self, data: Dict, filepath: str):
        """Save extracted data to JSON file."""
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        print(f"Data saved to {filepath}")


# Example usage
if __name__ == "__main__":
    scraper = WebScraper()
    
    # Test with a sample URL
    test_url = "https://jobs.nike.com/job/R-33460"
    job_data = scraper.extract_job_info(test_url)
    
    print("Extracted Job Info:")
    print(f"Title: {job_data.get('title', 'N/A')}")
    print(f"Company: {job_data.get('company', 'N/A')}")
    print(f"Skills Found: {', '.join(job_data.get('skills', []))}")
    print(f"\nFull Data:\n{json.dumps(job_data, indent=2)}")
