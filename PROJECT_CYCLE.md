# Stop Sales Automation - Project Cycles

This document explains the two different approaches used in this project to automate the processing of "Stop Sales" emails from hotels.

## Overview
There are two distinct implementations located in separate folders:
1. **`configWithGmail/`**: The **AI-Powered** approach using Google Gemini.
2. **`pdfToJson/`**: The **Rule-Based** approach using the `pdfplumber` library.

---

## 1. Cycle A: AI-Powered Automation (`configWithGmail`)
**Location:** `D:\Z-programs\Stop Sales Automation\configWithGmail`

This version relies on **Generative AI (Gemini)** to "read" the documents like a human would. It is flexible and requires less specific configuration per hotel layout.

### The Workflow cycle
1.  **Input**:
    -   Script `run_full_cycle.py` (or `orchestrator.py`) starts.
    -   Takes two PDF/Image files (Yesterday vs Today).
2.  **Extraction (`extractor.py`)**:
    -   Sends the file (image/pdf) to **Google Gemini API**.
    -   Uses a prompt: *"Extract room names, dates, and status from this stop sale document."*
    -   Gemini returns a clean **JSON** object.
    -   *Advantage*: Can handle any format (handwritten, screenshot, complex table) without code changes.
3.  **Mapping (`mapper.py`)**:
    -   Takes the *extracted room names* (e.g., "Dlx Rm").
    -   Matches them against the **Master Database** (`hotels_master.csv`) to find the official "Room Code" and "Contract Code".
    -   Uses fuzzy matching (Levenshtein distance) to handle spelling variations.
4.  **Delta Calculation (`delta_engine.py`)**:
    -   Compares the "Yesterday" mapped data vs "Today" mapped data.
    -   Identifies:
        -   **Newly Closed**: Rooms available yesterday but closed today.
        -   **Newly Opened**: Rooms closed yesterday but available today.
5.  **Reporting**:
    -   Generates CSV reports in `reports/`.
    -   (Optional) Sends emails via `mailer.py`.

### Key Files
-   `run_full_cycle.py`: Main entry point for manual runs.
-   `extractor.py`: The "Smart" part (AI communication).
-   `hotels_master.csv`: The source of truth for Hotel Codes.

---

## 2. Cycle B: Rule-Based Automation (`pdfToJson`)
**Location:** `D:\Z-programs\Stop Sales Automation\pdfToJson`

This version relies on **Python Libraries (`pdfplumber`)** to extract text based on strict coordinates, colors, and keywords. It acts like a "grid reader".

### The Workflow cycle
1.  **Input**:
    -   `main.py` initializes the `MasterOrchestrator`.
    -   Fetches emails from Gmail (`src/email_fetcher.py`) into `incoming/`.
2.  **Identification**:
    -   Identifies the hotel based on the filename or sender.
    -   Loads a specific **Config JSON** for that hotel from `configs/` (e.g., `configs/traders.json`).
3.  **Extraction (`src/extractor.py`)**:
    -   Uses `pdfplumber` to open the PDF.
    -   Applies the rules defined in the config:
        -   *"Look for dates at Y-coordinate 150"*
        -   *"Look for room names in the left column"*
        -   *"If cell color is Red, it means Closed"*
    -   Generates a raw snapshot JSON.
4.  **Comparison (`src/comparer.py`)**:
    -   Loads the **previous snapshot** from `snapshots/<hotel_id>/`.
    -   Compares specific dates and room codes.
5.  **Reporting**:
    -   Generates Excel/CSV reports in `reports/`.
    -   Sends emails via `src/mailer.py`.

### Key Files
-   `main.py`: Entry point.
-   `src/extractor.py`: The "Logic" part (Geometry/Color calculations).
-   `configs/*.json`: Critical files. If a hotel changes their PDF layout, you MUST update these configs.

---

## Summary Comparison

| Feature | Cycle A (`configWithGmail`) | Cycle B (`pdfToJson`) |
| :--- | :--- | :--- |
| **Core Tech** | Google Gemini (AI) | `pdfplumber` (Python Library) |
| **Speed** | Slower (API calls) | Very Fast (Local processing) |
| **Cost** | Costs Tokens/Money (API) | Free |
| **Maintenance** | **Low**. Can handle layout changes automatically. | **High**. Needs new config if Excel columns move. |
| **Accuracy** | Good, but AI can hallucinate rarely. | 100% Deterministic (if config is right). |
| **Best For** | Messy files, Images, Screenshots. | Standardized, digital-native PDFs. |
