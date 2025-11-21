"""
Prompt templates for cold email generation.
"""

# Email Generation Prompts

COLD_EMAIL_PROMPT = """You are an expert at writing professional, personalized cold emails for job applications and outreach.

Write a compelling cold email based on the following information:

Job Information:
{job_info}

Relevant Portfolio/Experience:
{portfolio_matches}

Candidate Name: {candidate_name}
Email Tone: {tone}
Email Length: {length}

Guidelines:
1. Start with a strong, personalized opening that shows you researched the company/role
2. Briefly highlight 2-3 most relevant experiences or projects that match the job requirements
3. Include specific achievements and metrics where possible
4. Show enthusiasm and cultural fit
5. End with a clear call-to-action
6. Keep it concise and scannable
7. Be professional but warm and genuine

Tone Options:
- professional: Formal and business-like
- friendly: Warm but still professional
- enthusiastic: Show passion and excitement
- confident: Assert your value proposition

Length Options:
- short: 150-200 words (3-4 paragraphs)
- medium: 200-300 words (4-5 paragraphs)
- long: 300-400 words (5-6 paragraphs)

Write the email now:
"""

FOLLOW_UP_EMAIL_PROMPT = """You are an expert at writing professional follow-up emails.

Write a follow-up email based on:

Original Context:
{context}

Days Since Last Contact: {days}
Tone: {tone}

Guidelines:
1. Reference the previous conversation or application
2. Add new value (new project, achievement, or insight)
3. Be polite and respectful of their time
4. Keep it brief (100-150 words)
5. Include a soft call-to-action

Write the follow-up email:
"""

NETWORKING_EMAIL_PROMPT = """You are an expert at writing networking and informational interview emails.

Write a networking email based on:

Target Person: {target_name}
Target Role/Company: {target_role}
Common Ground: {common_ground}
Your Background: {background}
Purpose: {purpose}

Guidelines:
1. Personalize based on common ground
2. Be respectful of their time
3. Make a specific, reasonable ask
4. Show genuine interest in learning
5. Keep it brief (150-200 words)

Write the networking email:
"""

# Email Enhancement Prompts

IMPROVE_EMAIL_PROMPT = """You are an expert email editor. Review and improve the following cold email:

Original Email:
{original_email}

Improvement Focus:
{focus}

Focus Options:
- clarity: Make the message clearer and more direct
- impact: Strengthen the value proposition
- personalization: Add more personal touches
- brevity: Make it more concise
- enthusiasm: Increase energy and passion
- professionalism: Enhance formal tone

Provide the improved version:
"""

EMAIL_SUBJECT_LINE_PROMPT = """You are an expert at writing compelling email subject lines.

Based on this email content, write 5 attention-grabbing subject lines:

Email Content:
{email_content}

Job Title: {job_title}
Company: {company}

Guidelines:
1. Keep under 60 characters
2. Be specific and relevant
3. Create curiosity or show value
4. Avoid spam trigger words
5. Personalize when possible

Provide 5 subject line options, ranked from best to good:
"""

# Customization Prompts

ADJUST_TONE_PROMPT = """Rewrite the following email in a {new_tone} tone while maintaining the core message:

Original Email:
{email}

New Tone: {new_tone}

Tones:
- professional: Formal, business-like
- casual: Relaxed, conversational
- enthusiastic: Energetic, passionate
- confident: Self-assured, direct
- humble: Modest, respectful

Rewritten email:
"""

ADJUST_LENGTH_PROMPT = """Adjust the following email to be {target_length}:

Original Email:
{email}

Target Length: {target_length}
- shorter: Reduce by ~30% while keeping key points
- longer: Expand with more details and examples

Adjusted email:
"""
