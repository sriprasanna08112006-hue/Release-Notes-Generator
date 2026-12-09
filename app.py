
import os
import json
from pathlib import Path

import pandas as pd
import streamlit as st
from groq import Groq
from dotenv import load_dotenv

# --------------------------------------------------
# 1. APPLICATION CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="AI Release Notes Generator",
    page_icon="📝",
    layout="wide"
)

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "data" / "commits.csv"
PROMPT_DIR = BASE_DIR / "prompts"

REQUIRED_COLUMNS = [
    "commit_hash",
    "author",
    "date",
    "message",
    "files_changed",
    "release_tag"
]

DEFAULT_MODEL = "openai/gpt-oss-120b"


# --------------------------------------------------
# 2. API KEY CONFIGURATION
# --------------------------------------------------

def get_api_key():
    """Read the Groq key without displaying it."""

    key = os.getenv("GROQ_API_KEY")

    if not key:
        try:
            key = st.secrets.get("GROQ_API_KEY")
        except Exception:
            key = None

    return key


def get_model():
    """Read the configured model or use the default."""

    model = os.getenv("GROQ_MODEL")

    if not model:
        try:
            model = st.secrets.get("GROQ_MODEL")
        except Exception:
            model = None

    return model or DEFAULT_MODEL


# --------------------------------------------------
# 3. LOAD PROMPT FILES
# --------------------------------------------------

def load_prompt(filename, fallback):
    path = PROMPT_DIR / filename

    if path.exists():
        return path.read_text(encoding="utf-8")

    return fallback


CLASSIFICATION_PROMPT = load_prompt(
    "classification.txt",
    "Classify commits as Feature, Bug Fix, Improvement, "
    "Performance, Documentation, Testing, or Other. "
    "Do not invent information."
)

USER_NOTES_PROMPT = load_prompt(
    "user_notes.txt",
    "Write clear, professional, user-friendly release notes."
)

TECHNICAL_PROMPT = load_prompt(
    "technical_changelog.txt",
    "Write a detailed technical changelog with commit hashes "
    "and developer names. Do not invent information."
)


# --------------------------------------------------
# 4. LOAD AND VALIDATE DATASET
# --------------------------------------------------

def load_dataset(uploaded_file=None):

    if uploaded_file is not None:
        df = pd.read_csv(uploaded_file)
    else:
        if not DATA_FILE.exists():
            raise FileNotFoundError(
                "data/commits.csv was not found."
            )

        df = pd.read_csv(DATA_FILE)

    missing = [
        column for column in REQUIRED_COLUMNS
        if column not in df.columns
    ]

    if missing:
        raise ValueError(
            "Missing required columns: " + ", ".join(missing)
        )

    df = df[REQUIRED_COLUMNS].copy()

    for column in REQUIRED_COLUMNS:
        df[column] = df[column].fillna("").astype(str).str.strip()

    df["files_changed"] = pd.to_numeric(
        df["files_changed"], errors="coerce"
    ).fillna(0).astype(int)

    df = df[df["commit_hash"] != ""]
    df = df[df["message"] != ""]

    return df


# --------------------------------------------------
# 5. GROQ AI FUNCTION
# --------------------------------------------------

def ask_groq(client, system_prompt, user_prompt, max_tokens=3000):

    response = client.chat.completions.create(
        model=get_model(),
        messages=[
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": user_prompt
            }
        ],
        temperature=0.2,
        max_tokens=max_tokens
    )

    return response.choices[0].message.content.strip()


# --------------------------------------------------
# 6. CLASSIFY COMMITS USING AI
# --------------------------------------------------

def classify_commits(client, commits):

    records = commits[
        ["commit_hash", "author", "message"]
    ].to_dict(orient="records")

    user_prompt = f"""
Classify every commit in the supplied data.

Return ONLY valid JSON in this format:

{{
  "classifications": [
    {{
      "commit_hash": "example123",
      "category": "Feature"
    }}
  ]
}}

Allowed categories:
Feature, Bug Fix, Improvement, Performance,
Documentation, Testing, Other.

Include every supplied commit exactly once.
Do not invent commit hashes or omit records.

Commit data:
{json.dumps(records, ensure_ascii=False)}
"""

    result = ask_groq(
        client,
        CLASSIFICATION_PROMPT,
        user_prompt,
        max_tokens=4000
    )

    # Extract JSON if the model adds code fences.
    start = result.find("{")
    end = result.rfind("}")

    if start == -1 or end == -1:
        raise ValueError("AI did not return valid JSON.")

    parsed = json.loads(result[start:end + 1])

    categories = parsed.get("classifications", [])

    category_df = pd.DataFrame(categories)

    if not {"commit_hash", "category"}.issubset(category_df.columns):
        raise ValueError("AI returned an unexpected classification format.")

    category_df["commit_hash"] = (
        category_df["commit_hash"].astype(str)
    )

    # Preserve all original commits, even if AI omits one.
    result_df = commits.merge(
        category_df[["commit_hash", "category"]].drop_duplicates(
            subset=["commit_hash"]
        ),
        on="commit_hash",
        how="left"
    )

    result_df["category"] = (
        result_df["category"].fillna("Other")
    )

    return result_df


# --------------------------------------------------
# 7. GENERATE USER RELEASE NOTES
# --------------------------------------------------

def generate_user_notes(client, commits, release):

    data = commits.to_dict(orient="records")

    prompt = f"""
Release version: {release}

Generate user-friendly release notes based only
on the following classified commit records.

Commit data:
{json.dumps(data, ensure_ascii=False)}

Organize the output with:
- Release title
- Overview
- New Features
- Bug Fixes
- Improvements
- Other relevant changes

Only include sections supported by the data.
Do not invent features or fixes.
"""

    return ask_groq(
        client,
        USER_NOTES_PROMPT,
        prompt,
        max_tokens=2500
    )


# --------------------------------------------------
# 8. GENERATE TECHNICAL CHANGELOG
# --------------------------------------------------

def generate_technical_notes(client, commits, release):

    data = commits.to_dict(orient="records")

    prompt = f"""
Release version: {release}

Generate a technical changelog using the
following commit records.

Commit data:
{json.dumps(data, ensure_ascii=False)}

Include:
- Release version
- Technical summary
- Changes grouped by category
- Relevant commit hashes
- Developer names
- Files changed where useful

Do not invent technical details.
"""

    return ask_groq(
        client,
        TECHNICAL_PROMPT,
        prompt,
        max_tokens=3000
    )


# --------------------------------------------------
# 9. STREAMLIT DASHBOARD
# --------------------------------------------------

st.title("📝 AI Release Notes Generator")

st.markdown(
    "Generate professional software release notes "
    "and technical changelogs from Git commit records."
)

st.divider()

# Sidebar
st.sidebar.header("⚙️ Project Settings")

st.sidebar.write("Dataset: Git Commit Records")

uploaded_file = st.sidebar.file_uploader(
    "Upload a CSV dataset (optional)",
    type=["csv"]
)

# Load data
try:
    df = load_dataset(uploaded_file)

except Exception as error:
    st.error(f"Dataset error: {error}")
    st.stop()

# Dataset information
st.subheader("📊 Dataset Overview")

col1, col2, col3 = st.columns(3)

col1.metric("Total Commits", len(df))

col2.metric(
    "Developers",
    df["author"].nunique()
)

col3.metric(
    "Release Versions",
    df["release_tag"].nunique()
)

# Select release
releases = sorted(df["release_tag"].unique().tolist())

selected_release = st.selectbox(
    "Select Release Version",
    releases
)

release_df = df[
    df["release_tag"] == selected_release
].copy()

st.subheader("📁 Commit Records")

st.dataframe(
    release_df,
    use_container_width=True,
    hide_index=True
)

st.caption(
    f"Showing {len(release_df)} commits for {selected_release}"
)

# API status
api_key = get_api_key()

if api_key:
    st.sidebar.success("Groq API key connected")
else:
    st.sidebar.error("Groq API key not found")

# Generate button
st.divider()

st.subheader("🤖 Generate AI Release Notes")

if st.button(
    "✨ Generate Release Notes",
    type="primary",
    use_container_width=True
):

    if not api_key:
        st.error(
            "GROQ_API_KEY is missing. "
            "Configure it in your environment or Streamlit Secrets."
        )

    elif release_df.empty:
        st.warning("No commits available for this release.")

    else:
        try:
            client = Groq(api_key=api_key)

            with st.spinner("AI is classifying commits..."):
                classified_df = classify_commits(
                    client,
                    release_df
                )

            with st.spinner("Generating user-friendly release notes..."):
                user_notes = generate_user_notes(
                    client,
                    classified_df,
                    selected_release
                )

            with st.spinner("Generating technical changelog..."):
                technical_notes = generate_technical_notes(
                    client,
                    classified_df,
                    selected_release
                )

            st.session_state["classified_df"] = classified_df
            st.session_state["user_notes"] = user_notes
            st.session_state["technical_notes"] = technical_notes
            st.session_state["generated_release"] = selected_release

            st.success("Release notes generated successfully!")

        except Exception as error:
            st.error(f"Generation failed: {error}")
            st.info(
                "Check your Groq API key, model name, "
                "internet connection and API access."
            )


# --------------------------------------------------
# 10. DISPLAY RESULTS
# --------------------------------------------------

if "user_notes" in st.session_state:

    if st.session_state["generated_release"] == selected_release:

        st.divider()
        st.header("📄 Generated Results")

        tab1, tab2, tab3 = st.tabs([
            "User Release Notes",
            "Technical Changelog",
            "AI Classification"
        ])

        with tab1:
            st.markdown(st.session_state["user_notes"])

            st.download_button(
                "⬇️ Download User Release Notes",
                data=st.session_state["user_notes"],
                file_name=f"{selected_release}_release_notes.md",
                mime="text/markdown"
            )

        with tab2:
            st.markdown(st.session_state["technical_notes"])

            st.download_button(
                "⬇️ Download Technical Changelog",
                data=st.session_state["technical_notes"],
                file_name=f"{selected_release}_changelog.md",
                mime="text/markdown"
            )

        with tab3:
            classified_df = st.session_state["classified_df"]

            st.dataframe(
                classified_df,
                use_container_width=True,
                hide_index=True
            )

            st.download_button(
                "⬇️ Download Classified Commits",
                data=classified_df.to_csv(index=False),
                file_name=f"{selected_release}_classified_commits.csv",
                mime="text/csv"
            )

            st.subheader("Commit Categories")

            category_counts = (
                classified_df["category"]
                .value_counts()
                .reset_index()
            )

            category_counts.columns = ["Category", "Count"]

            st.bar_chart(
                category_counts.set_index("Category")
            )

st.divider()

st.caption(
    "AI-43 Project | AI-Powered Release Notes Generator"
)
