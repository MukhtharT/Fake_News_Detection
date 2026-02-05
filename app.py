# fake_news_detector.py
import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime
import hashlib
import re
import json
import matplotlib.pyplot as plt

# ─── Page Config ─────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Fake News Detector",
    page_icon="🕵️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─── Custom CSS ──────────────────────────────────────────────────────────────
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        text-align: center;
        padding: 1.2rem;
        background: linear-gradient(90deg, #ff6b6b, #4ecdc4);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: bold;
    }
    .sub-header {
        font-size: 1.6rem;
        color: #374151;
        border-left: 5px solid #3b82f6;
        padding-left: 1rem;
        margin: 1.8rem 0 1.2rem 0;
    }
    .result-box {
        padding: 1.6rem;
        border-radius: 12px;
        margin: 1.2rem 0;
        box-shadow: 0 4px 12px rgba(0,0,0,0.08);
    }
    .fake-news     { background: linear-gradient(135deg, #ffe5e5, #ffcccc); border-left: 6px solid #ef4444; }
    .real-news     { background: linear-gradient(135deg, #e5ffe5, #ccffcc); border-left: 6px solid #10b981; }
    .suspicious    { background: linear-gradient(135deg, #fff3cd, #ffeaa7); border-left: 6px solid #f59e0b; }
    .metric-box {
        background: white;
        padding: 1.2rem;
        border-radius: 10px;
        box-shadow: 0 2px 6px rgba(0,0,0,0.06);
        text-align: center;
        margin: 0.6rem;
    }
    .report-card {
        background: #f8fafc;
        padding: 1.1rem;
        border-radius: 10px;
        margin: 0.7rem 0;
        border-left: 4px solid #3b82f6;
    }
</style>
""", unsafe_allow_html=True)

# ─── Mock Firebase ───────────────────────────────────────────────────────────
class FirebaseManager:
    def __init__(self):
        self.data = {
            'reports': [],
            'stats': {
                'total_checks': 0,
                'fake_detected': 0,
                'real_detected': 0,
                'suspicious_detected': 0,
                'user_reports': 0
            }
        }

    def add_report(self, title, content, prediction, confidence, features):
        rid = hashlib.md5(f"{title}{datetime.now()}".encode()).hexdigest()[:10]
        report = {
            'id': rid,
            'title': title,
            'content': content[:480] + '…' if len(content) > 480 else content,
            'prediction': prediction,
            'confidence': confidence,
            'features': features,
            'timestamp': datetime.now().isoformat(),
        }
        self.data['reports'].append(report)
        self.data['stats']['total_checks'] += 1

        if prediction == 'FAKE':
            self.data['stats']['fake_detected'] += 1
        elif prediction == 'REAL':
            self.data['stats']['real_detected'] += 1
        elif prediction == 'SUSPICIOUS':
            self.data['stats']['suspicious_detected'] += 1

        return rid

    def add_user_feedback(self, report_id, feedback_type):
        self.data['stats']['user_reports'] += 1
        # In real app → save feedback linked to report_id

    def get_stats(self):
        return self.data['stats']

    def get_recent_reports(self, limit=12):
        sorted_reports = sorted(
            self.data['reports'],
            key=lambda x: x.get('timestamp', '2000-01-01T00:00:00Z'),
            reverse=True
        )
        return sorted_reports[:limit]


firebase = FirebaseManager()

# ─── Detector Logic ──────────────────────────────────────────────────────────
class FakeNewsDetector:
    def extract_features(self, text: str) -> dict:
        if not text:
            return {}
        text = text.lower()
        f = {}

        f['char_count']    = len(text)
        f['word_count']    = len(text.split())

        clickbait_patterns = [
            r'breaking.*exclusive', r'you won\'?t believe', r'shocking.*revealed',
            r'they don\'?t want you to know', r'doctors hate', r'click.*here',
            r'limited time', r'secret.*government', r'hidden truth', r'must (see|watch)',
            r'viral.*video', r'miracle.*cure'
        ]
        f['suspicious_patterns'] = sum(bool(re.search(p, text)) for p in clickbait_patterns)

        emotional = [
            'amazing', 'horrible', 'terrible', 'unbelievable', 'shocking',
            'outrageous', 'fantastic', 'miracle', 'deadly', 'urgent', 'alert'
        ]
        f['emotional_words'] = sum(w in text for w in emotional)

        f['exclamation_count'] = text.count('!')
        f['all_caps_count']    = sum(1 for w in text.split() if w.isupper() and len(w) > 3)

        credible = ['reuters', 'bbc', 'ap ', 'npr', 'wall street journal', 'new york times']
        f['credible_mention'] = any(s in text for s in credible)

        return f

    def predict(self, title: str, content: str):
        text = f"{title} {content}"
        feats = self.extract_features(text)

        score = 0
        if feats.get('suspicious_patterns', 0) > 2: score += 30
        if feats.get('emotional_words', 0)     > 4: score += 20
        if feats.get('exclamation_count', 0)   > 4: score += 15
        if feats.get('all_caps_count', 0)      > 2: score += 12

        if feats.get('credible_mention', False): score -= 30
        if feats.get('word_count', 0) > 220:     score -= 18

        score = max(0, min(100, score))

        if score > 68:
            return "FAKE", score, feats
        if score > 42:
            return "SUSPICIOUS", score, feats
        return "REAL", 100 - score, feats


detector = FakeNewsDetector()

# ─── Sample Articles ─────────────────────────────────────────────────────────
SAMPLES = {
    1: {
        "title": "BREAKING: Miracle Cure Discovered – Big Pharma Panicking!",
        "content": "A revolutionary natural cure heals everything in days! Doctors hate this trick. Click now before it's banned!"
    },
    2: {
        "title": "New mRNA Cancer Therapy Shows Strong Early Results",
        "content": "According to Reuters and Nature Medicine, a phase II trial of a novel mRNA-based therapy demonstrated promising tumor reduction in 62% of participants..."
    },
    3: {
        "title": "GOVERNMENT CONFIRMS ALIENS – SHOCKING AREA 51 FOOTAGE!!!",
        "content": "Leaked documents PROVE aliens are real! You won't believe what they found!!! Watch before they delete this video!!!"
    }
}

def load_sample(num: int):
    if num in SAMPLES:
        return SAMPLES[num]["title"], SAMPLES[num]["content"]
    return "", ""

# ─── Main Application ────────────────────────────────────────────────────────
def main():
    # Session state
    if "title" not in st.session_state:
        st.session_state.title = ""
    if "content" not in st.session_state:
        st.session_state.content = ""

    # ── Sidebar ──────────────────────────────────────────────────────────────
    with st.sidebar:
        st.title("🛠️ Controls")
        st.info("Mock database – no real Firebase connection", icon="ℹ️")

        st.markdown("### Quick Statistics")
        stats = firebase.get_stats()
        c1, c2 = st.columns(2)
        c1.metric("Total", stats["total_checks"])
        c2.metric("Fake", stats["fake_detected"])
        c1.metric("Real", stats["real_detected"])
        c2.metric("Feedback", stats["user_reports"])

        st.markdown("---")
        st.caption("Common fake-news signals:\n• Clickbait phrases\n• Emotional overload\n• Excessive !!!!!\n• SHOUTING IN CAPS\n• No credible sources")

    # ── Header ───────────────────────────────────────────────────────────────
    st.markdown('<h1 class="main-header">🕵️ Fake News Detector</h1>', unsafe_allow_html=True)
    st.markdown("<p style='text-align:center; color:#6b7280; font-size:1.15rem;'>Rule-based misinformation scanner • Educational demo</p>", unsafe_allow_html=True)

    tab_detect, tab_dash, tab_hist, tab_about = st.tabs(["🔍  Detect", "📊  Dashboard", "📜  History", "ℹ️  About"])

    # ── Tab 1: Detect ────────────────────────────────────────────────────────
    with tab_detect:
        st.markdown('<div class="sub-header">Check an Article</div>', unsafe_allow_html=True)

        col1, col2 = st.columns([5, 2])

        with col1:
            st.session_state.title = st.text_input(
                "Headline *",
                value=st.session_state.title,
                placeholder="Paste or type the news title…",
                key="title_input"
            )

            st.session_state.content = st.text_area(
                "Article text *",
                value=st.session_state.content,
                height=240,
                placeholder="Paste the full article body here… longer text = better accuracy",
                key="content_input"
            )

        with col2:
            st.markdown("**Try samples**")
            if st.button("Sample 1 – Clickbait", key="sample1"):
                st.session_state.title, st.session_state.content = load_sample(1)
            if st.button("Sample 2 – Legitimate", key="sample2"):
                st.session_state.title, st.session_state.content = load_sample(2)
            if st.button("Sample 3 – Conspiracy", key="sample3"):
                st.session_state.title, st.session_state.content = load_sample(3)
            st.markdown("---")
            if st.button("Clear form", key="clear"):   # ← remove type= or use type="secondary"
                st.session_state.title = ""
                st.session_state.content = ""

        if st.button("Analyze →", type="primary", use_container_width=True, key="analyze"):
            if not st.session_state.title.strip() or not st.session_state.content.strip():
                st.error("Both title and content are required.")
            else:
                with st.spinner("Analyzing article…"):
                    label, score, features = detector.predict(st.session_state.title, st.session_state.content)

                    cls_map = {
                        "FAKE":       ("fake-news",  "🚨 FAKE NEWS",           "#dc2626"),
                        "SUSPICIOUS": ("suspicious", "⚠️  SUSPICIOUS",         "#d97706"),
                        "REAL":       ("real-news",  "✅ LIKELY CREDIBLE",      "#059669"),
                    }
                    css_class, title_text, color = cls_map[label]

                    st.markdown(f"""
                    <div class="result-box {css_class}">
                        <h2 style="color:{color}; margin:0 0 0.4rem 0;">{title_text}</h2>
                        <div style="font-size:1.4rem; font-weight:600;">
                            Confidence: {score:.1f}%
                        </div>
                    </div>
                    """, unsafe_allow_html=True)

                    st.markdown("**Top signals**")
                    cols = st.columns(3)
                    items = [
                        ("Suspicious phrases", features.get("suspicious_patterns", 0), "🚩"),
                        ("Emotional words",    features.get("emotional_words", 0),    "😲"),
                        ("Exclamation marks",  features.get("exclamation_count", 0),  "❗"),
                        ("ALL CAPS words",     features.get("all_caps_count", 0),     "🔠"),
                        ("Credible sources",   "Yes" if features.get("credible_mention") else "No", "📰"),
                        ("Word count",         features.get("word_count", 0),         "📝"),
                    ]

                    for i, (label, val, emoji) in enumerate(items):
                        with cols[i % 3]:
                            st.metric(f"{emoji} {label}", val)

                    rid = firebase.add_report(
                        st.session_state.title,
                        st.session_state.content,
                        label,
                        score,
                        features
                    )

                    st.success(f"Report saved → ID: **{rid}**")

                    st.markdown("**Was this helpful?**")
                    fb1, fb2, fb3 = st.columns([1,1,1])
                    if fb1.button("👍 Correct", key=f"fb_good_{rid}"):
                        firebase.add_user_feedback(rid, "correct")
                        st.success("Thanks for the feedback!")
                    if fb2.button("👎 Wrong", key=f"fb_bad_{rid}"):
                        firebase.add_user_feedback(rid, "wrong")
                        st.info("Noted – thank you.")
                    if fb3.button("Report abuse", key=f"fb_report_{rid}"):
                        firebase.add_user_feedback(rid, "abuse")
                        st.warning("Report submitted.")

    # ── Tab 2: Dashboard ─────────────────────────────────────────────────────
    with tab_dash:
        st.markdown('<div class="sub-header">Overview</div>', unsafe_allow_html=True)
        stats = firebase.get_stats()

        cols = st.columns(4)
        cols[0].metric("Analyses", stats["total_checks"])
        cols[1].metric("Fake",     stats["fake_detected"])
        cols[2].metric("Real",     stats["real_detected"])
        cols[3].metric("Suspicious", stats.get("suspicious_detected", 0))

        if stats["total_checks"] > 0:
            fig, ax = plt.subplots(figsize=(6.2, 5))
            labels = ["Fake", "Real", "Suspicious"]
            values = [
                stats["fake_detected"],
                stats["real_detected"],
                stats.get("suspicious_detected", 0)
            ]
            colors = ["#ef4444", "#10b981", "#f59e0b"]

            if sum(values) == 0:
                values = [1, 1, 1]  # prevent empty pie crash

            ax.pie(values, labels=labels, autopct="%1.1f%%",
                   colors=colors, shadow=True, startangle=40,
                   textprops={"fontsize": 11})
            ax.set_title("Classification Breakdown")
            st.pyplot(fig)

    # ── Tab 3: History ───────────────────────────────────────────────────────
    with tab_hist:
        st.markdown('<div class="sub-header">Recent Checks</div>', unsafe_allow_html=True)
        reports = firebase.get_recent_reports(20)

        if not reports:
            st.info("No articles analyzed yet.")
        else:
            for rep in reports:
                color = {"FAKE": "#ef4444", "REAL": "#10b981", "SUSPICIOUS": "#f59e0b"}.get(
                    rep["prediction"], "#6b7280"
                )
                st.markdown(f"""
                <div class="report-card">
                    <strong>{rep['title'][:75]}{'…' if len(rep['title']) > 75 else ''}</strong><br>
                    <span style="color:{color}; font-weight:bold;">{rep['prediction']} – {rep['confidence']:.0f}%</span>
                    <br><small>{rep['timestamp'][:19]}</small>
                </div>
                """, unsafe_allow_html=True)

    # ── Tab 4: About ─────────────────────────────────────────────────────────
    with tab_about:
        st.markdown("""
        ## About this tool

        Educational **rule-based** fake-news indicator (2025 version).

        **Signals considered**
        - Clickbait & sensational phrases
        - Emotional / outrage vocabulary
        - Excessive punctuation & capitalization
        - Lack of credible source references
        - Article length

        **Limitations**
        - Not a trained ML model
        - Can produce false positives/negatives
        - Should be used together with fact-checking websites

        Built with Streamlit • Mock storage • For demonstration & learning purposes only.
        """)

    st.markdown("---")
    st.caption("Fake News Detector • Mock version • Educational use only • 2025")


if __name__ == "__main__":
    main()