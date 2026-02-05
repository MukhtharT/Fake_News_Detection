# 🕵️ Fake News Detector

A simple, interactive **Streamlit-based web app** that analyzes news articles and headlines for signs of potential misinformation using rule-based pattern detection.

**Important note**: This is an **educational / demonstration tool** — not a production-grade fact-checker. It uses heuristic signals only (no trained ML model in the current version).

![Fake News Detector Screenshot](https://via.placeholder.com/1200x600.png?text=Fake+News+Detector+Screenshot)  
*(Replace with actual screenshot later)*

## ✨ Features

- Paste title + article content → get instant fake/suspicious/real classification
- Confidence score + highlighted suspicious indicators
- Sample fake, real, and suspicious articles included
- Analysis history (mock storage — saved in JSON file)
- Basic dashboard with stats & pie chart visualization
- Clean, modern UI with responsive design
- Easy to extend → ready for future ML model integration

## 🚩 Currently Detected Signals

- Clickbait phrases ("you won't believe", "shocking revealed", "miracle cure", etc.)
- Excessive emotional / sensational language
- Too many exclamation marks !!!
- Words in ALL CAPS (shouting style)
- Lack of credible source mentions (Reuters, BBC, AP, NYT, etc.)
- Very short or suspiciously formatted articles

## 📸 Screenshots

(Add 3–4 screenshots here later)

1. Main analysis page  
2. Result with fake news warning  
3. Dashboard with stats & chart  
4. History tab

## 🛠️ Tech Stack

- **Frontend / App**: [Streamlit](https://streamlit.io/)
- **Data handling**: pandas, numpy
- **Visualization**: matplotlib
- **Storage**: Local JSON file (mock Firebase replacement)
- **Python**: 3.9+

"# Fake_News_Detection" 
