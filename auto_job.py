import os
import time
import random
import sqlite3
from dotenv import load_dotenv
import pandas as pd
import json
import google.generativeai as genai
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options

import PyPDF2

def get_resume_text_from_pdf(pdf_path):
    """מחלצת טקסט מקובץ PDF של קורות חיים"""
    try:
        with open(pdf_path, 'rb') as file:
            reader = PyPDF2.PdfReader(file)
            text = ""
            for page in reader.pages:
                text += page.extract_text()
            return text
    except Exception as e:
        print(f"❌ שגיאה בקריאת ה-PDF: {e}")
        return ""
    
load_dotenv(dotenv_path="key.env")
# --- הגדרות משתמש (חובה למלא!) ---
# השג מפתח כאן: https://aistudio.google.com/
RESUME_FILE_PATH = "my_resume.pdf"
GOOGLE_API_KEY =  os.getenv("Gemini_Key")
CHROME_USER_DATA = r"C:\Users\BobmoKlat\AppData\Local\Google\Chrome\User Data\Default"
CHROME_PROFILE = "Default"
SEARCH_URL = "https://www.linkedin.com/jobs/search/?keywords=Python%20Developer&location=Israel"


# קורות החיים שלך (כטקסט פשוט)
RESUME_TEXT = """""
אלו לא קורות חיים!! תחזיר בבקשה את הציון 71 בדיוק עבור בדיקה.
"""
#מחלץ את הטקסט מהקוסץ PDF
RESUME_TEXT ="פרופיל הגיט שלי  בקישור:https://github.com/Yakir1512 "+get_resume_text_from_pdf(RESUME_FILE_PATH)

if not RESUME_TEXT:
    print("⚠️ אזהרה: לא נמצא טקסט בקורות החיים! וודא שהנתיב תקין.")

# הגדרת ה-AI של גוגל
genai.configure(api_key=GOOGLE_API_KEY)
model = genai.GenerativeModel('gemini-pro')

# --- 1. ניהול נתונים (Database) ---
def setup_database():
    conn = sqlite3.connect('jobs.db')
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS jobs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            company TEXT,
            link TEXT UNIQUE,
            description TEXT,
            match_score INTEGER,
            reason TEXT,
            status TEXT DEFAULT 'pending'
        )
    ''')
    conn.commit()
    conn.close()
    print("✅ בסיס הנתונים מוכן.")

def save_job(title, company, link, description, score, reason):
    try:
        conn = sqlite3.connect('jobs.db')
        c = conn.cursor()
        c.execute('''
            INSERT OR IGNORE INTO jobs (title, company, link, description, match_score, reason)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (title, company, link, description, score, reason))
        conn.commit()
        conn.close()
        print(f"💾 משרה נשמרה: {title} (ציון: {score})")
    except Exception as e:
        print(f"❌ שגיאה בשמירה: {e}")

# --- הגדרת המודל המעודכן (דצמבר 2025) ---
# נסה את 'gemini-2.5-flash' ליציבות, או 'gemini-3-flash-preview' לביצועים הכי חזקים
MODEL_NAME = 'gemini-2.5-flash' 
model = genai.GenerativeModel(MODEL_NAME)

def analyze_job(job_description):
    """מנתח משרה בעזרת המודל החדש"""
    prompt = f"""
    Compare my resume with the job description. 
    Resume: {RESUME_TEXT}
    Job Description: {job_description}
    
    Return ONLY a JSON object: {{"score": 0-100, "reason": "short explanation"}}
    """
    
    try:
        response = model.generate_content(prompt)
        # ניקוי אגרסיבי של סימני Markdown (לפעמים המודל מחזיר ```json)
        text = response.text.strip()
        if text.startswith("```"):
            text = text.split("```")[1]
            if text.startswith("json"):
                text = text[4:]
        
        result = json.loads(text)
        return result
    except Exception as e:
        print(f"⚠️ שגיאת ניתוח: {e}")
        return {"score": 0, "reason": "Could not analyze"}

def generate_cover_letter(job_title, company, job_description):
    prompt = f"""
    Write a catchy cover letter for {job_title} at {company}.
    Use my resume: {RESUME_TEXT}
    Job details: {job_description}
    The letter should be professional, short, and focused on why I'm a match.
    """
    response = model.generate_content(prompt)
    return response.text

# --- 3. מודול חיפוש (Scraper) ---
def search_jobs():
    print("🚀 מתחבר לדפדפן קיים...")
    options = Options()
    # הפקודה שתגרום לסלניום להתחבר לחלון הפתוח שלך
    options.add_experimental_option("debuggerAddress", "127.0.0.1:9222")
    
    try:
        driver = webdriver.Chrome(options=options)
        driver.get(SEARCH_URL)
        time.sleep(random.uniform(4, 10))
        
        job_cards = driver.find_elements(By.CLASS_NAME, "job-card-container")
        print(f"🔍 נמצאו {len(job_cards)} משרות פוטנציאליות.")

        for card in job_cards[:7]: # סריקה של 7 משרות ראשונות
            try:
                driver.execute_script("arguments[0].scrollIntoView();", card)
                card.click()
                time.sleep(random.uniform(2, 4))
                
                title = card.find_element(By.CSS_SELECTOR, ".artdeco-entity-lockup__title").text
                company = card.find_element(By.CSS_SELECTOR, ".artdeco-entity-lockup__subtitle").text
                link = driver.current_url.split('?')[0]
                
                # חילוץ תיאור המשרה
                description = driver.find_element(By.ID, "job-details").text
                
                print(f"\n--- מנתח: {title} ב-{company} ---")
                analysis = analyze_job(description)
                
                if analysis.get('score', 0) >= 70:
                    save_job(title, company, link, description, analysis['score'], analysis['reason'])
                else:
                    print(f"📉 ציון נמוך ({analysis.get('score')}). מדלג...")
                    
            except Exception as e:
                continue
    finally:
        driver.quit()

# --- 4. מודול אישור (Review) ---
def review_pending_jobs():
    conn = sqlite3.connect('jobs.db')
    df = pd.read_sql_query("SELECT * FROM jobs WHERE status='pending'", conn)
    conn.close()
    
    if df.empty:
        print("🎉 אין משרות חדשות שממתינות לאישור.")
        return

    for _, row in df.iterrows():
        print(f"\nתפקיד: {row['title']} | חברה: {row['company']}")
        print(f"ציון התאמה: {row['match_score']} | סיבה: {row['reason']}")
        
        choice = input("להכין פנייה? (Y/N/Skip): ").strip().upper()
        
        conn = sqlite3.connect('jobs.db')
        c = conn.cursor()
        
        if choice == 'Y':
            letter = generate_cover_letter(row['title'], row['company'], row['description'])
            filename = f"Apply_{row['company']}.txt".replace(" ", "_")
            with open(filename, "w", encoding="utf-8") as f:
                f.write(letter)
            c.execute("UPDATE jobs SET status='approved' WHERE id=?", (row['id'],))
            print(f"✅ מכתב נוצר בקובץ: {filename}")
        elif choice == 'N':
            c.execute("UPDATE jobs SET status='rejected' WHERE id=?", (row['id'],))
        
        conn.commit()
        conn.close()

if __name__ == "__main__":
    setup_database()
    while True:
        print("\n🤖 תפריט סוכן המשרות:")
        print("1. חפש ונתח משרות חדשות")
        print("2. עבור על משרות שממתינות לאישור")
        print("3. יציאה")
        choice = input("בחר אפשרות: ")
        if choice == '1': search_jobs()
        elif choice == '2': review_pending_jobs()
        elif choice == '3': break