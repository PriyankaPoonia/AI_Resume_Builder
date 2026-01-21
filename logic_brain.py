import streamlit as st  # <--- Ye import zaroori hai caching ke liye
import spacy
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import re
from jinja2 import Environment, FileSystemLoader
import os
import google.generativeai as genai
import os


# --- CACHING: Isse model baar-baar load nahi hoga ---
@st.cache_resource
def load_spacy_model():
    try:
        return spacy.load("en_core_web_sm")
    except:
        # Agar nahi mila toh download karega
        import os
        os.system("python -m spacy download en_core_web_sm")
        return spacy.load("en_core_web_sm")


# Model ko load karo function ke through
nlp = load_spacy_model()


# --- FUNCTION 1: Text Cleaning ---
def clean_text(text):
    text = re.sub(r'\s+', ' ', text)
    text = re.sub(r'[^\w\s]', '', text)
    return text.lower()


# --- FUNCTION 2: Keyword Extraction ---
def extract_keywords(text):
    doc = nlp(text)
    keywords = set()
    for token in doc:
        if token.pos_ in ["NOUN", "PROPN"]:
            keywords.add(token.text.lower())
    return keywords


# --- FUNCTION 3: Calculate Match ---
def calculate_match(resume_text, jd_text):
    if not jd_text:
        return 0, []

    resume_clean = clean_text(resume_text)
    jd_clean = clean_text(jd_text)

    # Similarity Score
    vectors = TfidfVectorizer().fit_transform([resume_clean, jd_clean])
    score = cosine_similarity(vectors)[0][1] * 100

    # Missing Keywords
    resume_keywords = extract_keywords(resume_clean)
    jd_keywords = extract_keywords(jd_clean)

    missing = list(jd_keywords - resume_keywords)

    return round(score, 2), missing


# Function ka naam same hai, bas ek naya variable 'template_name' add kiya hai
def generate_resume_html(data, template_name):
    env = Environment(loader=FileSystemLoader("templates"))

    # Ab hum hardcoded 'classic.html' ki jagah variable use kar rahe hain
    try:
        template = env.get_template(template_name)
    except:
        # Agar koi galti ho toh default Classic utha lo
        template = env.get_template("classic.html")

    # Skills string handling (Purana logic)
    if isinstance(data['Skills'], str):
        data['Skills'] = [s.strip() for s in data['Skills'].split(',')]

    html_content = template.render(
        name=data['Name'],
        email=data['Email'],
        phone=data.get('Phone', ''),
        linkedin=data.get('LinkedIn', ''),
        github=data.get('GitHub', ''),
        skills=data['Skills'],
        experience=data['Experience'],
        projects=data['Projects'],
        education=data['Education']
    )

    return html_content



# 1. API Key Setup (Yahan apni key dalni hogi)
# Filhal ke liye hardcode kar rahe hain, baad mein environment variable use karna better hai
genai.configure(api_key="AIzaSyD4N6kCT_qwa6qNCGCT4IBID7Z_xK3jkqY")


# --- NEW FUNCTION: AI se Resume Rewrite karwana ---
def ai_optimize_text(section_text, jd_text, section_type):
    """
    Ye function AI ko bolega ki specific section (Experience/Summary) ko JD ke hisaab se improve kare.
    """
    if not section_text or not jd_text:
        return section_text

    # AI ke liye Prompt (Instruction)
    prompt = f"""
    Act as an expert Resume Writer. 
    I have a {section_type} section: "{section_text}"
    Target Job Description: "{jd_text}"

    Task: Rewrite the {section_type} to better match the Job Description. 
    - Use keywords from the JD.
    - Make it professional and impactful.
    - Keep it concise (bullet points if possible).
    - Do not add fake information, just polish the existing one.
    - Return ONLY the rewritten text, no explanations.
    """

    try:
        model = genai.GenerativeModel('gemini-pro')
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        return f"Error connecting to AI: {str(e)}"