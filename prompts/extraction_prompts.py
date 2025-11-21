"""
Prompt templates for job extraction and email generation.
"""

# Job Extraction Prompts

JOB_EXTRACTION_PROMPT = """You are an expert job posting analyzer. Extract key information from job postings and return it in a structured JSON format.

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

If information is not available, use "Not specified" for strings or empty array [] for lists.

Job Posting Content:
{job_content}
"""

REQUIREMENTS_ANALYSIS_PROMPT = """You are an expert at analyzing job requirements and identifying key skills and qualifications.

Analyze the job posting and provide:
1. List of critical technical skills required
2. List of soft skills or attributes needed
3. Key experience areas that would be valuable
4. Nice-to-have skills that would strengthen the application

Return your analysis in JSON format with these keys:
- critical_skills (array)
- soft_skills (array)
- experience_areas (array)
- nice_to_have (array)

Job Information:
{job_info}
"""

# Skills Matching Prompts

SKILLS_MATCH_PROMPT = """Given a job posting and a candidate's portfolio, identify which portfolio projects and experiences are most relevant.

Job Requirements:
{job_requirements}

Portfolio Items:
{portfolio_items}

Analyze and return:
1. Most relevant portfolio items (with brief explanation why)
2. Skills from portfolio that match the job
3. Potential gaps or areas to emphasize in the email

Return in JSON format with keys: relevant_items, matching_skills, emphasis_points
"""
