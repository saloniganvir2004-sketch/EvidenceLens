# EvidenceLens – Chrome Fact Checker Extension

## Overview

EvidenceLens is a Chrome extension that extracts factual claims from webpages and verifies them using a Python Flask backend. The extension analyzes webpage content, sends claims to the backend, and returns a fact-checking verdict based on indexed reference data.

This project demonstrates browser extension development, backend API integration, information retrieval, and basic fact-checking techniques.

---

## Features

- Chrome Extension (Manifest V3)
- Automatic claim extraction from webpages
- Flask REST API backend
- Local fact-checking using indexed reference data
- Simple verdict generation
- Clean popup interface
- Modular project structure

---

## Tech Stack

### Frontend
- JavaScript
- HTML
- Chrome Extension API (Manifest V3)

### Backend
- Python
- Flask

### Fact Checking
- Whoosh Search Index
- CSV Reference Dataset

---

## Project Structure

```
EvidenceLens/
│
├── extension/
│   ├── manifest.json
│   ├── background.js
│   ├── content-script.js
│   ├── popup.html
│   └── popup.js
│
├── indexer/
│   ├── api.py
│   ├── build_index.py
│   ├── query_claim.py
│   ├── reference_data/
│   └── index_store/
│
├── tests/
│   └── test_api.py
├── requirements.txt
├── README.md
└── .gitignore
```

---

## Installation

Clone the repository

```bash
git clone https://github.com/saloniganvir2004-sketch/EvidenceLens.git
```

Move into the project

```bash
cd EvidenceLens
```

Create a virtual environment

```bash
python3 -m venv .venv
```

Activate it

macOS/Linux

```bash
source .venv/bin/activate
```

Install dependencies

```bash
pip install -r requirements.txt
```

---

## Running the Backend

```bash
python indexer/api.py
```

The backend starts on

```
http://127.0.0.1:5001
```

---

## Running Tests

Run the backend API tests with:

```bash
python -m pytest -q
```

The current test suite covers health checks, empty claim validation, successful claim evaluation, and backend error handling.

---

## Loading the Chrome Extension

1. Open Chrome
2. Go to `chrome://extensions`
3. Enable **Developer Mode**
4. Click **Load unpacked**
5. Select the `extension` folder

---

## How It Works

1. User opens a webpage.
2. The content script extracts candidate factual claims.
3. Claims are sent to the Flask backend.
4. The backend searches the indexed reference dataset.
5. A verdict is returned.
6. The popup displays the result.

---

## Current Limitations

- Uses a local reference dataset.
- Does not yet integrate live fact-checking APIs.
- Limited dataset coverage.
- English language support only.

---

## Future Improvements

- Google Fact Check Tools API
- Live news verification
- Semantic similarity using sentence transformers
- LLM-assisted reasoning
- Confidence scoring
- Multi-language support

---

## Author

**Saloni Ganvir**

M.Sc. Artificial Intelligence & Data Analytics

Amity University, Noida

---

## License

This project is intended for educational and research purposes.