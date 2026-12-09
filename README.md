# Release-Notes-Generator
# 📝 AI-Powered Release Notes Generator

## 📌 Project Overview

The **AI-Powered Release Notes Generator** is a Python-based application that automatically generates professional software release notes and technical changelogs from Git commit records.

The application uses Artificial Intelligence (Groq API) to classify commits, summarize software changes, and organize release information into clear and understandable sections.

It provides a simple and interactive dashboard built using Streamlit.

## 🎯 Objectives

- Automate the process of generating software release notes.
- Classify Git commits into meaningful categories.
- Generate user-friendly release notes.
- Create detailed technical changelogs.
- Improve the readability of software development updates.
- Save time when preparing software release documentation.

## ✨ Features

1. **CSV Dataset Upload** – Upload Git commit records using a CSV file.
2. **Dataset Validation** – Check required columns and clean invalid records.
3. **Dataset Overview** – Display total commits, developers, and release versions.
4. **Release Selection** – Select a particular release version.
5. **AI Commit Classification** – Categorize commits into:
   - Feature
   - Bug Fix
   - Improvement
   - Performance
   - Documentation
   - Testing
   - Other
6. **User-Friendly Release Notes** – Generate clear release summaries.
7. **Technical Changelog** – Include technical summaries, commit hashes, developer names, and files changed where useful.
8. **AI Classification Results** – View categorized commit records.
9. **Download Reports** – Download generated release notes and changelogs in Markdown format and classified commits in CSV format.
10. **Category Visualization** – Display commit category counts using a bar chart.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Streamlit | Interactive web application |
| Pandas | CSV processing and data handling |
| Groq API | AI-powered commit classification and text generation |
| python-dotenv | Environment variable management |
| JSON | Structured AI classification responses |
| GitHub | Source code hosting and version control |

## 📂 Project Structure

```text
Release-Notes-Generator/
│
├── app.py
│
├── requirements.txt
│
├── README.md
│
├── .env.example
│
├── .gitignore
│
├── test-log.md
│
├── data/
│   └── commits.csv
│
└── prompts/
    ├── classification.txt
    ├── user_notes.txt
    └── technical_changelog.txt
```

## 📊 Dataset Requirements

The application accepts Git commit records in CSV format.

The CSV file must contain the following columns:

| Column | Description |
|---|---|
| commit_hash | Unique commit identifier |
| author | Developer name |
| date | Commit date and time |
| message | Commit message |
| files_changed | Number of files changed |
| release_tag | Release version |

Example:

```csv
commit_hash,author,date,message,files_changed,release_tag
abc123,developer1,2026-08-21,feat: add login,3,v1.0.0
def456,developer2,2026-08-22,fix: resolve login bug,2,v1.0.0
ghi789,developer3,2026-08-23,perf: optimize database,4,v1.0.0
```

## ⚙️ Installation and Setup

### Step 1: Clone the repository

```bash
git clone https://github.com/sriprasanna08112006-hue/Release-Notes-Generator.git
```

### Step 2: Open the project folder

```bash
cd Release-Notes-Generator
```

### Step 3: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure the Groq API key

Create a `.env` file in the project root directory.

Add:

```env
GROQ_API_KEY=your_groq_api_key_here
```

Optionally, configure a different supported Groq model:

```env
GROQ_MODEL=openai/gpt-oss-120b
```

Get your API key from:

https://console.groq.com/keys

**Important:** Never upload your actual `.env` file or API key to GitHub.

### Step 5: Run the application

```bash
streamlit run app.py
```

The application will open in your browser.

## 🚀 How to Use the Application

1. Open the AI Release Notes Generator.
2. Upload your Git commit CSV dataset or use the default dataset.
3. View the dataset overview.
4. Select the required release version.
5. Review the commit records.
6. Click **Generate Release Notes**.
7. Wait for AI to classify the commits and generate the documentation.
8. View the User Release Notes.
9. View the Technical Changelog.
10. Review the AI Classification results and category chart.
11. Download the generated reports.

## 📄 Generated Outputs

The application generates three types of outputs:

**1. User Release Notes**
- Release title
- Overview
- New features
- Bug fixes
- Improvements
- Other relevant changes

**2. Technical Changelog**
- Release version
- Technical summary
- Changes grouped by category
- Relevant commit hashes
- Developer names
- Files changed where useful

**3. AI Classification**
- Original commit information
- Assigned commit categories
- Category count visualization

## 🔐 Security

- API keys are read from environment variables or Streamlit Secrets.
- Sensitive credentials should not be committed to GitHub.
- The `.env` file should be excluded using `.gitignore`.

## 🧪 Testing

The application includes dataset validation and error handling for missing CSV files, missing required columns, missing API keys, and AI generation failures.

See `test-log.md` for the project's test log.

## 🔮 Future Enhancements

- Direct integration with GitHub repositories.
- Automated extraction of Git commit history.
- Support for multiple repository branches.
- Export release notes as PDF and HTML.
- Advanced release analytics and visualizations.

## 👨‍💻 Project Information

**Project Name:** AI-Powered Release Notes Generator

**Project ID:** AI-43

**Framework:** Streamlit

**Language:** Python

**AI Provider:** Groq API

**Repository:** https://github.com/sriprasanna08112006-hue/Release-Notes-Generator

---

## Conclusion

The AI-Powered Release Notes Generator simplifies software release documentation by converting Git commit records into structured, professional release notes and technical changelogs.

It demonstrates the practical use of Python, Streamlit, data processing, and Generative AI in software development workflows.
