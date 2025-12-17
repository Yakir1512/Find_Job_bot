🚀 AI Job Hunter Agent
An automated LinkedIn job search & analysis tool powered by Google Gemini AI.

This project is a smart Python-based agent designed to automate the tedious process of searching for jobs on LinkedIn. It scrapes job listings, analyzes them against your resume using the Gemini 1.5 Flash model, and prepares tailored application materials.

✨ Features
Smart Scraping: Automatically browses LinkedIn jobs based on your keywords.

AI Analysis: Uses LLM (Google Gemini) to compare job descriptions with your resume and provide a Match Score (0-100%).

Decision Support: Saves potential matches to a local SQLite database for your review.

Personalized Cover Letters: Generates high-quality, tailored cover letters for approved jobs at the click of a button.

Human-like Behavior: Includes random delays and uses an existing Chrome profile to minimize the risk of being flagged as a bot.

🛠️ Tech Stack
Language: Python 3.x

Automation: Selenium WebDriver

AI Brain: Google Generative AI (Gemini 1.5 Flash)

Database: SQLite3

Data Handling: Pandas

📋 Prerequisites
Python: Installed on your machine.

Google AI API Key: Get it for free at Google AI Studio.

Chrome Browser: The script uses your local Chrome profile to stay logged into LinkedIn.

🚀 Getting Started
1. Clone the repository
Bash

git clone https://github.com/YOUR_USERNAME/AI-Job-Hunter.git
cd AI-Job-Hunter
2. Install dependencies
Bash

pip install selenium google-generativeai pandas
3. Configuration
Open job_agent.py and update the following variables:

GOOGLE_API_KEY: Your Gemini API key.

CHROME_USER_DATA: Path to your Chrome User Data folder.

RESUME_TEXT: Paste your full resume text here.

SEARCH_URL: Your specific LinkedIn search URL (with filters).

4. Running the Agent
Note: Close all Chrome windows before running to allow Selenium to access your profile.

Bash

python job_agent.py
⚙️ How it Works
Scrape: The agent navigates to LinkedIn and scrolls through the latest job postings.

Analyze: Each job description is sent to Gemini AI along with your resume.

Store: Jobs with a match score > 70 are saved in jobs.db.

Review: You run the "Review" mode, see why the AI liked the job, and approve/reject.

Prepare: For approved jobs, a unique .txt cover letter is created.

⚠️ Disclaimer
This tool is for educational purposes only. Automated scraping of LinkedIn may violate their Terms of Service. Use responsibly and at your own risk
