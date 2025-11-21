"""
LLM Configuration module for Groq API integration with LangChain.
"""

import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate, PromptTemplate
from langchain_core.output_parsers import StrOutputParser, JsonOutputParser
from typing import Dict, Optional
import json

# Load environment variables
load_dotenv()


class GroqLLMConfig:
    """Configuration and setup for Groq LLM with LangChain."""
    
    def __init__(
        self,
        model_name: str = "llama-3.3-70b-versatile",
        temperature: float = 0.7,
        api_key: Optional[str] = None
    ):
        """
        Initialize Groq LLM configuration.
        
        Args:
            model_name: Name of the Groq model to use
            temperature: Temperature for generation (0.0 to 1.0)
            api_key: Groq API key (defaults to environment variable)
        """
        self.api_key = api_key or os.getenv("GROQ_API_KEY")
        if not self.api_key:
            raise ValueError("GROQ_API_KEY not found in environment variables or provided")
        
        self.model_name = model_name
        self.temperature = temperature
        self.llm = self._initialize_llm()
    
    def _initialize_llm(self) -> ChatGroq:
        """Initialize the Groq LLM instance."""
        return ChatGroq(
            groq_api_key=self.api_key,
            model_name=self.model_name,
            temperature=self.temperature
        )
    
    def get_llm(self) -> ChatGroq:
        """Get the configured LLM instance."""
        return self.llm
    
    def set_temperature(self, temperature: float):
        """Update the temperature setting."""
        self.temperature = temperature
        self.llm = self._initialize_llm()
    
    def set_model(self, model_name: str):
        """Update the model name."""
        self.model_name = model_name
        self.llm = self._initialize_llm()


class JobExtractionChain:
    """Chain for extracting structured information from job postings."""
    
    def __init__(self, llm: ChatGroq):
        """
        Initialize job extraction chain.
        
        Args:
            llm: Configured ChatGroq LLM instance
        """
        self.llm = llm
        self.chain = self._create_chain()
    
    def _create_chain(self):
        """Create the job extraction chain with prompt template."""
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are an expert job posting analyzer. Extract key information from job postings and return it in a structured JSON format.

Your task is to analyze the job posting and extract:
1. Job title
2. Company name (if mentioned)
3. Key responsibilities (top 5)
4. Required skills and technologies
5. Required experience level
6. Job type (Full-time, Part-time, Contract, etc.)
7. Key requirements or qualifications

Return the information in valid JSON format with these exact keys:
- job_title
- company
- responsibilities (array)
- skills (array)
- experience_level
- job_type
- requirements (array)

If information is not available, use "Not specified" for strings or empty array [] for lists."""),
            ("human", "Job Posting Content:\n\n{job_content}")
        ])
        
        return prompt | self.llm | JsonOutputParser()
    
    def extract(self, job_content: str) -> Dict:
        """
        Extract structured information from job posting.
        
        Args:
            job_content: Raw job posting text
            
        Returns:
            Dictionary with extracted job information
        """
        try:
            result = self.chain.invoke({"job_content": job_content})
            return result
        except Exception as e:
            print(f"Error extracting job info: {e}")
            # Return default structure
            return {
                "job_title": "Not specified",
                "company": "Not specified",
                "responsibilities": [],
                "skills": [],
                "experience_level": "Not specified",
                "job_type": "Not specified",
                "requirements": []
            }


class RequirementsAnalyzerChain:
    """Chain for analyzing job requirements and matching with portfolio."""
    
    def __init__(self, llm: ChatGroq):
        """
        Initialize requirements analyzer chain.
        
        Args:
            llm: Configured ChatGroq LLM instance
        """
        self.llm = llm
        self.chain = self._create_chain()
    
    def _create_chain(self):
        """Create the requirements analysis chain."""
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are an expert at analyzing job requirements and identifying key skills and qualifications.

Analyze the job posting and provide:
1. List of critical technical skills required
2. List of soft skills or attributes needed
3. Key experience areas that would be valuable
4. Nice-to-have skills that would strengthen the application

Return your analysis in JSON format with these keys:
- critical_skills (array)
- soft_skills (array)
- experience_areas (array)
- nice_to_have (array)"""),
            ("human", "Job Information:\n{job_info}\n\nProvide detailed analysis of requirements.")
        ])
        
        return prompt | self.llm | JsonOutputParser()
    
    def analyze(self, job_info: str) -> Dict:
        """
        Analyze job requirements.
        
        Args:
            job_info: Job posting information
            
        Returns:
            Dictionary with analyzed requirements
        """
        try:
            result = self.chain.invoke({"job_info": job_info})
            return result
        except Exception as e:
            print(f"Error analyzing requirements: {e}")
            return {
                "critical_skills": [],
                "soft_skills": [],
                "experience_areas": [],
                "nice_to_have": []
            }


class LLMManager:
    """Manager class to coordinate all LLM operations."""
    
    def __init__(
        self,
        model_name: str = "llama-3.3-70b-versatile",
        temperature: float = 0.7
    ):
        """
        Initialize LLM Manager.
        
        Args:
            model_name: Name of the Groq model
            temperature: Generation temperature
        """
        self.config = GroqLLMConfig(model_name=model_name, temperature=temperature)
        self.llm = self.config.get_llm()
        self.job_extractor = JobExtractionChain(self.llm)
        self.requirements_analyzer = RequirementsAnalyzerChain(self.llm)
    
    def extract_job_information(self, job_content: str) -> Dict:
        """
        Extract structured information from job posting.
        
        Args:
            job_content: Raw job posting text
            
        Returns:
            Extracted job information
        """
        return self.job_extractor.extract(job_content)
    
    def analyze_requirements(self, job_info: str) -> Dict:
        """
        Analyze job requirements for matching.
        
        Args:
            job_info: Job information (can be raw text or JSON string)
            
        Returns:
            Analyzed requirements
        """
        return self.requirements_analyzer.analyze(job_info)
    
    def process_job_posting(self, job_content: str) -> Dict:
        """
        Process a job posting end-to-end: extract info and analyze requirements.
        
        Args:
            job_content: Raw job posting text
            
        Returns:
            Dictionary with extracted info and analysis
        """
        # Extract job information
        job_info = self.extract_job_information(job_content)
        
        # Analyze requirements
        job_info_str = json.dumps(job_info, indent=2)
        requirements_analysis = self.analyze_requirements(job_info_str)
        
        return {
            "job_info": job_info,
            "requirements_analysis": requirements_analysis
        }


# Example usage
if __name__ == "__main__":
    # Initialize LLM Manager
    manager = LLMManager()
    
    # Sample job posting
    sample_job = """
    Senior Full Stack Developer
    
    We are seeking an experienced Full Stack Developer to join our dynamic team.
    
    Responsibilities:
    - Build scalable web applications using React and Node.js
    - Design and implement RESTful APIs
    - Work with cloud infrastructure on AWS
    - Collaborate with cross-functional teams
    - Mentor junior developers
    
    Requirements:
    - 5+ years of experience in full-stack development
    - Strong proficiency in React, Node.js, and JavaScript
    - Experience with AWS services (EC2, S3, Lambda)
    - Knowledge of SQL and NoSQL databases
    - Experience with Git and CI/CD pipelines
    - Excellent communication skills
    
    Nice to have:
    - Experience with TypeScript
    - Knowledge of Docker and Kubernetes
    - Background in Agile methodologies
    """
    
    print("Processing job posting...")
    print("="*60)
    
    # Process the job posting
    result = manager.process_job_posting(sample_job)
    
    print("\n📋 Extracted Job Information:")
    print(json.dumps(result["job_info"], indent=2))
    
    print("\n🔍 Requirements Analysis:")
    print(json.dumps(result["requirements_analysis"], indent=2))
