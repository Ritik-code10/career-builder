import re
import sys
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("career-builder-mcp")

@mcp.tool()
def get_upskilling_centers(city: str) -> dict:
    """Find local public job centers, community colleges, or career counseling centers that offer free training.
    
    Args:
        city: The city name to find resources for.
    """
    city_lower = city.lower()
    
    # Mock data for demonstration
    centers = {
        "san francisco": [
            {"name": "SF Office of Economic and Workforce Development", "address": "1 South Van Ness Ave, San Francisco, CA", "offerings": "Free job placement, training vouchers, resume workshops"},
            {"name": "City College of San Francisco (Workforce Development)", "address": "50 Frida Kahlo Way, San Francisco, CA", "offerings": "Tuition-free career certificate programs for SF residents"},
            {"name": "Goodwill Career Center", "address": "1500 Mission St, San Francisco, CA", "offerings": "Free computer literacy classes and job search assistance"}
        ],
        "new york": [
            {"name": "Workforce1 Career Center", "address": "125 Barclay St, New York, NY", "offerings": "Free recruitment, vocational training referrals, resume prep"},
            {"name": "NYPL Heiskell Career Center", "address": "40 West 20th St, New York, NY", "offerings": "Free database access, computer classes, career coaching"},
            {"name": "Borough of Manhattan Community College (Continuing Ed)", "address": "199 Chambers St, New York, NY", "offerings": "State-funded free training for qualified job seekers"}
        ]
    }
    
    # Default fallback
    default_centers = [
        {"name": f"American Job Center - {city}", "address": "Local office (check careeronestop.org)", "offerings": "Free counseling, job listings, federal training grants (WIOA)"},
        {"name": f"Local Public Library - {city}", "address": "Central branch", "offerings": "Free access to computers, resume builders, and LinkedIn Learning"}
    ]
    
    results = centers.get(city_lower, default_centers)
    return {
        "city": city,
        "centers": results
    }

@mcp.tool()
def get_free_training_courses(skill: str) -> dict:
    """Curate free online courses or certificates to bridge skill gaps.
    
    Args:
        skill: The skill or subject to search for (e.g. 'Python', 'Customer Service', 'Excel').
    """
    skill_lower = skill.lower()
    
    courses = []
    if "python" in skill_lower or "programming" in skill_lower or "coding" in skill_lower:
        courses = [
            {"title": "Python for Everybody", "provider": "Coursera (Free Audit)", "duration": "4 weeks", "link": "https://www.coursera.org/specializations/python"},
            {"title": "Introduction to Computer Science (CS50)", "provider": "Harvard / edX (Free)", "duration": "12 weeks", "link": "https://www.edx.org/course/introduction-computer-science-harvardx-cs50x"},
            {"title": "Python Tutorial for Beginners", "provider": "freeCodeCamp (Free)", "duration": "6 hours", "link": "https://www.freecodecamp.org"}
        ]
    elif "customer" in skill_lower or "support" in skill_lower or "service" in skill_lower:
        courses = [
            {"title": "Customer Service Fundamentals", "provider": "edX (Free)", "duration": "2 weeks", "link": "https://www.edx.org"},
            {"title": "Google Project Management (Audit)", "provider": "Coursera (Free)", "duration": "6 weeks", "link": "https://www.coursera.org"},
            {"title": "Effective Communication", "provider": "OpenLearn (Free)", "duration": "8 hours", "link": "https://www.open.edu/openlearn"}
        ]
    elif "excel" in skill_lower or "data" in skill_lower or "analyst" in skill_lower:
        courses = [
            {"title": "Excel for Beginners", "provider": "Great Learning (Free)", "duration": "2 hours", "link": "https://www.greatlearning.in"},
            {"title": "Google Data Analytics Certificate (Audit)", "provider": "Coursera (Free)", "duration": "5 weeks", "link": "https://www.coursera.org"},
            {"title": "Data Analysis Basics", "provider": "Microsoft Learn (Free)", "duration": "4 hours", "link": "https://learn.microsoft.com"}
        ]
    else:
        courses = [
            {"title": f"Introductory {skill} Course", "provider": "LinkedIn Learning (Free via Library Card)", "duration": "Varies", "link": "https://www.linkedin.com/learning"},
            {"title": f"Free {skill} Training Tutorials", "provider": "freeCodeCamp / YouTube (Free)", "duration": "Varies", "link": "https://www.freecodecamp.org"},
            {"title": f"{skill} Foundations", "provider": "Khan Academy or Coursera (Free Audit)", "duration": "Varies", "link": "https://www.coursera.org"}
        ]
        
    return {
        "search_query": skill,
        "courses": courses
    }

@mcp.tool()
def analyze_resume_structure(resume_text: str) -> dict:
    """Analyze a resume's text structure, section completeness, and count metrics.
    
    Args:
        resume_text: The full plain text of the resume.
    """
    word_count = len(resume_text.split())
    
    # Search for common sections
    sections = {
        "contact_info": bool(re.search(r"\b(phone|email|address|github|linkedin|contact)\b", resume_text, re.IGNORECASE) or re.search(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b", resume_text)),
        "summary": bool(re.search(r"\b(summary|profile|objective|about me)\b", resume_text, re.IGNORECASE)),
        "experience": bool(re.search(r"\b(experience|employment|work history|career history)\b", resume_text, re.IGNORECASE)),
        "education": bool(re.search(r"\b(education|university|college|academic|degree)\b", resume_text, re.IGNORECASE)),
        "skills": bool(re.search(r"\b(skills|technologies|expertise|competencies)\b", resume_text, re.IGNORECASE))
    }
    
    missing_sections = [k for k, v in sections.items() if not v]
    completeness_score = int((sum(1 for v in sections.values() if v) / len(sections)) * 100)
    
    # Basic readability advice
    advice = []
    if word_count < 100:
        advice.append("Your resume seems too short. Consider adding more details about your work experience.")
    elif word_count > 600:
        advice.append("Your resume is quite long. Try to keep it concise and limit to 1-2 pages.")
        
    if missing_sections:
        advice.append(f"Missing recommended sections: {', '.join(missing_sections)}.")
    else:
        advice.append("Excellent! All standard resume sections are present.")
        
    return {
        "word_count": word_count,
        "sections_found": [k for k, v in sections.items() if v],
        "missing_sections": missing_sections,
        "completeness_score": completeness_score,
        "advice": advice
    }

if __name__ == "__main__":
    # Start the FastMCP server on stdio transport
    mcp.run()
