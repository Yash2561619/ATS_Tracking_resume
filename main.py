import streamlit as st
import google.generativeai as genai
import os
import PyPDF2 as pdf
from dotenv import load_dotenv
from google.api_core import exceptions  # Added for error handling

load_dotenv()

genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))


# Use 'gemini-1.5-flash' for faster, more stable free-tier performance
def get_gemini_repsonse(input_text):
    model = genai.GenerativeModel('gemini-2.5-flash')
    try:
        response = model.generate_content(input_text)
        return response.text
    except exceptions.ResourceExhausted:
        return "Error: API Quota exceeded. Please wait a minute and try again."
    except Exception as e:
        return f"An error occurred: {e}"


def input_pdf_text(uploaded_file):
    reader = pdf.PdfReader(uploaded_file)
    text = ""
    for page in reader.pages:
        text += str(page.extract_text())
    return text


# Streamlit UI
st.title("Smart ATS")
st.text("Improve Your Resume ATS")
jd = st.text_area("Paste the Job Description")
uploaded_file = st.file_uploader("Upload Your Resume", type="pdf")

submit = st.button("Submit")

if submit:
    if uploaded_file is not None and jd:
        with st.spinner('Analyzing Resume...'):
            resume_text = input_pdf_text(uploaded_file)

            # CRITICAL: Format the prompt with actual data
            formatted_prompt = f"""
            Act as an experienced ATS. Evaluate the resume against the JD.
            Resume: {resume_text}
            JD: {jd}

            Return ONLY a JSON string:
            {{"JD Match": "%", "MissingKeywords": [], "Profile Summary": ""}}
            """

            response = get_gemini_repsonse(formatted_prompt)
            st.subheader("Analysis Results")
            st.code(response, language='json')
    else:
        st.error("Please upload a resume and paste a job description.")