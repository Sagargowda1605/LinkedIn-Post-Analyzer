# LinkedIn Post Performance & ICP Analyzer

## Project Overview

This project analyzes LinkedIn post performance and audience engagement to identify high-performing content and rank audience relevance against a target Ideal Customer Profile (ICP).

The workflow involves scraping post data, engineering features (e.g., sentiment, hashtags), predicting post performance, and analyzing the post's audience. The final outputs are provided in structured CSV files and an interactive dashboard.

---

## Key Features

* **Post Performance Prediction:** Extracts features from raw post data (text, hashtags, likes, etc.) to predict and rank the best-performing posts.
* **Audience-ICP Analysis:** Analyzes the audience data (roles, seniority, company) to score and rank their relevance to a predefined ICP.
* **Interactive Dashboard:** A simple dashboard (using Streamlit/Dash) to visualize the performance rankings and audience analysis.
* **Data Engineering:** Includes scripts for cleaning raw scraped data (`.json`) and processing it into structured `.csv` files for analysis.

---

## File Structure

Here is a brief overview of the key files and directories:

.

├── Data/

│   ├── output/

│   │   └── post_performance_ranking.csv  # Final ranked list of posts

│   ├── Processed/

│   │   ├── audience_icp.csv            # Processed and ranked audience data

│   │   └── post_data.csv               # Cleaned post data

│   └── raw/

│       └── *.json                      # Raw scraped data

├── src/

│   ├── scraper.py               # Main script for scraping data

│   ├── Feature_engineer.py      # Script for extracting features from raw data

│   ├── Post_performance.py      # Script for analyzing/predicting post performance

│   ├── Dashboard.py             # Main script to run the interactive dashboard

├── .env                       # Environment variables (API keys, etc.)

├── .gitignore                 # Files to be ignored by Git

└── requirements.txt           # All Python dependencies


---

## Installation & Setup

1.  **Clone the repository:**
    ```bash
    git clone <your-repository-url>
    cd <your-repository-name>
    ```

2.  **Create a virtual environment (Recommended):**
    ```bash
    python -m venv env
    source env/bin/activate  # On Windows, use `env\Scripts\activate`
    ```

3.  **Install the required dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Set up environment variables:**
    * Create a `.env` file in the root directory.
    * Add any necessary variables (e.g., API keys, database URLs) that your scripts use.

---

## How to Run

1.  **To run the full data pipeline (if applicable):**
    * *You can add instructions here if you have a main script, e.g.:*
    ```bash
    python src/Feature_engineer.py
    python src/Post_performance.py
    ```

2.  **To view the final results:**
    * Launch the interactive dashboard:
    ```bash
    streamlit run src/Dashboard.py
    ```
    * *Note: Replace `streamlit run` with the correct command if you used Dash or another tool.*


## Known Issues & Limitations

* **Scraper Fragility:** The web scraper (in `src/scraper.py`) relies on specific HTML class names from LinkedIn. LinkedIn frequently changes these class names to prevent scraping.
* **Data Gaps:** As a result, some data points (like company names from comments) may occasionally fail to be extracted. If the script fails, it is almost certainly because a class name has changed.
* **Maintenance:** A real-world, production version of this tool would require a maintenance plan to regularly update the HTML selectors to match LinkedIn's changes.

