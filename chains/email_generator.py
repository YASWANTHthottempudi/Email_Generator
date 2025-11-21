"""
Email Generator - Core logic for generating personalized cold emails.
"""

from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from typing import Dict, List, Optional
import json


class EmailGenerator:
    """Generates personalized cold emails based on job info and portfolio matches."""
    
    def __init__(self, llm: ChatGroq):
        """
        Initialize email generator.
        
        Args:
            llm: Configured ChatGroq LLM instance
        """
        self.llm = llm
        self.parser = StrOutputParser()
    
    def generate_cold_email(
        self,
        job_info: Dict,
        portfolio_matches: List[Dict],
        candidate_name: str = "Your Name",
        tone: str = "professional",
        length: str = "medium"
    ) -> str:
        """
        Generate a personalized cold email.
        
        Args:
            job_info: Extracted job information
            portfolio_matches: Relevant portfolio items from vector search
            candidate_name: Name of the candidate
            tone: Email tone (professional, friendly, enthusiastic, confident)
            length: Email length (short, medium, long)
            
        Returns:
            Generated email text
        """
        # Format portfolio matches for the prompt
        portfolio_text = self._format_portfolio_matches(portfolio_matches)
        
        # Create prompt template
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are an expert at writing professional, personalized cold emails for job applications and outreach.

Write a compelling cold email that:
1. Has a strong, personalized opening that shows research
2. Highlights 2-3 most relevant experiences that match the job
3. Includes specific achievements and metrics
4. Shows enthusiasm and cultural fit
5. Ends with a clear call-to-action
6. Is concise and scannable
7. Is professional but warm and genuine

Do not include placeholder text like [Your Name] or [Your Email]. Write a complete, ready-to-send email body."""),
            ("human", """Write a cold email based on:

Job Title: {job_title}
Company: {company}
Key Requirements: {requirements}
Key Skills Needed: {skills}

My Relevant Experience:
{portfolio_text}

Candidate Name: {candidate_name}
Tone: {tone} (professional/friendly/enthusiastic/confident)
Length: {length} (short: 150-200 words, medium: 200-300 words, long: 300-400 words)

Write the email body now (no subject line, just the email body):""")
        ])
        
        # Create chain
        chain = prompt | self.llm | self.parser
        
        # Generate email
        email = chain.invoke({
            "job_title": job_info.get("job_title", "the position"),
            "company": job_info.get("company", "your company"),
            "requirements": ", ".join(job_info.get("requirements", [])[:5]) or "the role requirements",
            "skills": ", ".join(job_info.get("skills", [])[:8]) or "the technical skills",
            "portfolio_text": portfolio_text,
            "candidate_name": candidate_name,
            "tone": tone,
            "length": length
        })
        
        return email.strip()
    
    def generate_subject_lines(
        self,
        job_info: Dict,
        email_content: str,
        num_options: int = 5
    ) -> List[str]:
        """
        Generate subject line options for the email.
        
        Args:
            job_info: Job information
            email_content: Generated email content
            num_options: Number of subject lines to generate
            
        Returns:
            List of subject line options
        """
        prompt = ChatPromptTemplate.from_messages([
            ("system", "You are an expert at writing compelling email subject lines that get opened."),
            ("human", """Generate {num_options} attention-grabbing subject lines for this cold email:

Job Title: {job_title}
Company: {company}

Email Content Preview:
{email_preview}

Guidelines:
- Keep under 60 characters
- Be specific and relevant
- Create curiosity or show value
- Avoid spam trigger words
- Personalize when possible

Return only the subject lines, numbered 1-{num_options}, one per line.""")
        ])
        
        chain = prompt | self.llm | self.parser
        
        result = chain.invoke({
            "num_options": num_options,
            "job_title": job_info.get("job_title", "the position"),
            "company": job_info.get("company", "the company"),
            "email_preview": email_content[:300]
        })
        
        # Parse the subject lines
        lines = [line.strip() for line in result.strip().split('\n') if line.strip()]
        subject_lines = []
        
        for line in lines:
            # Remove numbering if present (1. or 1) or - )
            clean_line = line
            for prefix in ['1.', '2.', '3.', '4.', '5.', '1)', '2)', '3)', '4)', '5)', '- ']:
                if clean_line.startswith(prefix):
                    clean_line = clean_line[len(prefix):].strip()
                    break
            if clean_line:
                subject_lines.append(clean_line)
        
        return subject_lines[:num_options]
    
    def improve_email(
        self,
        original_email: str,
        focus: str = "clarity"
    ) -> str:
        """
        Improve an existing email based on focus area.
        
        Args:
            original_email: Original email text
            focus: Area to improve (clarity, impact, personalization, brevity, enthusiasm, professionalism)
            
        Returns:
            Improved email text
        """
        focus_descriptions = {
            "clarity": "Make the message clearer and more direct",
            "impact": "Strengthen the value proposition and achievements",
            "personalization": "Add more personal touches and specific details",
            "brevity": "Make it more concise without losing key information",
            "enthusiasm": "Increase energy and passion while staying professional",
            "professionalism": "Enhance formal tone and business language"
        }
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", "You are an expert email editor who improves professional emails."),
            ("human", """Review and improve this email with focus on: {focus_description}

Original Email:
{original_email}

Provide the improved version (just the email, no explanation):""")
        ])
        
        chain = prompt | self.llm | self.parser
        
        improved = chain.invoke({
            "original_email": original_email,
            "focus_description": focus_descriptions.get(focus, focus)
        })
        
        return improved.strip()
    
    def adjust_tone(
        self,
        email: str,
        new_tone: str
    ) -> str:
        """
        Adjust the tone of an email.
        
        Args:
            email: Original email
            new_tone: New tone (professional, casual, enthusiastic, confident, humble)
            
        Returns:
            Email with adjusted tone
        """
        tone_descriptions = {
            "professional": "Formal and business-like",
            "casual": "Relaxed and conversational",
            "friendly": "Warm and approachable",
            "enthusiastic": "Energetic and passionate",
            "confident": "Self-assured and direct",
            "humble": "Modest and respectful"
        }
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", "You are an expert at adapting email tone while maintaining the core message."),
            ("human", """Rewrite this email in a {tone_description} tone:

Original Email:
{email}

Rewritten email:""")
        ])
        
        chain = prompt | self.llm | self.parser
        
        adjusted = chain.invoke({
            "email": email,
            "tone_description": tone_descriptions.get(new_tone, new_tone)
        })
        
        return adjusted.strip()
    
    def _format_portfolio_matches(self, portfolio_matches: List[Dict]) -> str:
        """Format portfolio matches for inclusion in prompts."""
        if not portfolio_matches:
            return "No specific portfolio items provided."
        
        formatted = []
        for i, item in enumerate(portfolio_matches[:3], 1):  # Use top 3 matches
            metadata = item.get('metadata', {})
            content = item.get('content', '')
            relevance = item.get('relevance_score', 0)
            
            formatted.append(f"{i}. {metadata.get('title', 'Project')} (Relevance: {relevance:.2f})")
            formatted.append(f"   {content[:200]}...")
            formatted.append("")
        
        return "\n".join(formatted)


class EmailTemplateGenerator:
    """Generates different types of email templates."""
    
    def __init__(self, llm: ChatGroq):
        """Initialize template generator."""
        self.llm = llm
        self.parser = StrOutputParser()
    
    def generate_follow_up(
        self,
        original_context: str,
        days_since: int = 7,
        new_information: Optional[str] = None
    ) -> str:
        """
        Generate a follow-up email.
        
        Args:
            original_context: Context of original email/conversation
            days_since: Days since last contact
            new_information: Any new information to add
            
        Returns:
            Follow-up email text
        """
        prompt = ChatPromptTemplate.from_messages([
            ("system", "You are an expert at writing professional follow-up emails."),
            ("human", """Write a polite follow-up email based on:

Original Context:
{context}

Days Since Last Contact: {days}

{new_info_section}

Guidelines:
- Reference the previous conversation
- Be respectful of their time
- Keep it brief (100-150 words)
- Include a soft call-to-action

Write the follow-up email:""")
        ])
        
        new_info_section = ""
        if new_information:
            new_info_section = f"New Information to Share:\n{new_information}"
        
        chain = prompt | self.llm | self.parser
        
        email = chain.invoke({
            "context": original_context,
            "days": days_since,
            "new_info_section": new_info_section
        })
        
        return email.strip()
    
    def generate_networking_email(
        self,
        target_name: str,
        target_role: str,
        common_ground: str,
        purpose: str = "informational interview"
    ) -> str:
        """
        Generate a networking email.
        
        Args:
            target_name: Name of the person
            target_role: Their role/company
            common_ground: What you have in common
            purpose: Purpose of reaching out
            
        Returns:
            Networking email text
        """
        prompt = ChatPromptTemplate.from_messages([
            ("system", "You are an expert at writing networking emails that build genuine connections."),
            ("human", """Write a networking email to:

Target: {target_name}
Their Role: {target_role}
Common Ground: {common_ground}
Purpose: {purpose}

Guidelines:
- Personalize based on common ground
- Be respectful of their time
- Make a specific, reasonable ask
- Show genuine interest
- Keep it brief (150-200 words)

Write the networking email:""")
        ])
        
        chain = prompt | self.llm | self.parser
        
        email = chain.invoke({
            "target_name": target_name,
            "target_role": target_role,
            "common_ground": common_ground,
            "purpose": purpose
        })
        
        return email.strip()


# Example usage
if __name__ == "__main__":
    from utils.llm_config import LLMManager
    
    # Initialize
    llm_manager = LLMManager()
    email_gen = EmailGenerator(llm_manager.llm)
    
    # Sample job info
    sample_job_info = {
        "job_title": "Senior Full Stack Developer",
        "company": "TechCorp",
        "responsibilities": [
            "Build scalable web applications",
            "Design RESTful APIs",
            "Work with AWS infrastructure"
        ],
        "skills": ["React", "Node.js", "AWS", "MongoDB", "Docker"],
        "requirements": [
            "5+ years full-stack experience",
            "Strong JavaScript knowledge",
            "Cloud deployment experience"
        ]
    }
    
    # Sample portfolio matches
    sample_portfolio = [
        {
            "content": "Developed full-stack e-commerce platform using React, Node.js, and MongoDB. Achieved 99.9% uptime handling 10K+ daily transactions.",
            "metadata": {"title": "E-commerce Platform"},
            "relevance_score": 0.85
        },
        {
            "content": "Built microservices architecture with Docker and Kubernetes. Deployed on AWS with CI/CD pipelines.",
            "metadata": {"title": "Microservices Migration"},
            "relevance_score": 0.78
        }
    ]
    
    print("Generating cold email...")
    print("="*60)
    
    # Generate email
    email = email_gen.generate_cold_email(
        job_info=sample_job_info,
        portfolio_matches=sample_portfolio,
        candidate_name="Alex Johnson",
        tone="professional",
        length="medium"
    )
    
    print(email)
    print("\n" + "="*60)
    
    # Generate subject lines
    print("\nGenerating subject lines...")
    subjects = email_gen.generate_subject_lines(sample_job_info, email, num_options=3)
    
    print("\nSubject Line Options:")
    for i, subject in enumerate(subjects, 1):
        print(f"{i}. {subject}")
