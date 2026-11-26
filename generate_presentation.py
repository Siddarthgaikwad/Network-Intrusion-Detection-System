import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE

def create_deck():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    blank_layout = prs.slide_layouts[6]

    # Color Palette: Modern Cybersecurity Navy / Slate / Cyan
    BG_DARK = RGBColor(11, 25, 44)       # Deep Midnight Navy
    CARD_DARK = RGBColor(19, 41, 69)     # Surface Slate
    ACCENT_CYAN = RGBColor(0, 210, 255)  # Cyan
    ACCENT_ORANGE = RGBColor(255, 122, 0) # Lure Accent
    TEXT_LIGHT = RGBColor(240, 244, 248) # Off White
    TEXT_MUTED = RGBColor(156, 175, 196) # Muted Text
    TEXT_GREEN = RGBColor(46, 213, 115)  # Success Green

    def add_bg(slide):
        bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
        bg.fill.solid()
        bg.fill.fore_color.rgb = BG_DARK
        bg.line.fill.background()
        return bg

    def add_header(slide, title_text, category="NETWORK SECURITY & CRYPTOGRAPHY"):
        cat_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.5), Inches(11.7), Inches(0.4))
        tf_cat = cat_box.text_frame
        tf_cat.word_wrap = True
        p_cat = tf_cat.paragraphs[0]
        p_cat.text = category.upper()
        p_cat.font.size = Pt(11)
        p_cat.font.bold = True
        p_cat.font.color.rgb = ACCENT_CYAN

        t_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.8), Inches(11.7), Inches(0.8))
        tf = t_box.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = title_text
        p.font.size = Pt(26)
        p.font.bold = True
        p.font.color.rgb = TEXT_LIGHT

    def create_card(slide, left, top, width, height, title, items, badge=""):
        card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
        card.fill.solid()
        card.fill.fore_color.rgb = CARD_DARK
        card.line.color.rgb = RGBColor(35, 65, 102)
        card.line.width = Pt(1)

        pad = Inches(0.3)
        tb = slide.shapes.add_textbox(left + pad, top + pad, width - (pad * 2), height - (pad * 2))
        tf = tb.text_frame
        tf.word_wrap = True

        p0 = tf.paragraphs[0]
        p0.text = title
        p0.font.size = Pt(18)
        p0.font.bold = True
        p0.font.color.rgb = ACCENT_CYAN
        p0.space_after = Pt(14)

        if badge:
            p_badge = tf.add_paragraph()
            p_badge.text = f"[{badge}]"
            p_badge.font.size = Pt(11)
            p_badge.font.bold = True
            p_badge.font.color.rgb = ACCENT_ORANGE
            p_badge.space_after = Pt(8)

        for item in items:
            p = tf.add_paragraph()
            p.text = f"• {item}"
            p.font.size = Pt(13)
            p.font.color.rgb = TEXT_LIGHT
            p.space_after = Pt(8)

    # ==========================================
    # SLIDE 1: TITLE SLIDE
    # ==========================================
    slide1 = prs.slides.add_slide(blank_layout)
    add_bg(slide1)

    tbox = slide1.shapes.add_textbox(Inches(1.0), Inches(1.8), Inches(11.3), Inches(3.8))
    tf1 = tbox.text_frame
    tf1.word_wrap = True

    p_badge = tf1.paragraphs[0]
    p_badge.text = "ACADEMIC CYBERSECURITY PROJECT"
    p_badge.font.size = Pt(13)
    p_badge.font.bold = True
    p_badge.font.color.rgb = ACCENT_CYAN
    p_badge.space_after = Pt(14)

    p_title = tf1.add_paragraph()
    p_title.text = "Network Intrusion Detection System"
    p_title.font.size = Pt(40)
    p_title.font.bold = True
    p_title.font.color.rgb = TEXT_LIGHT
    p_title.space_after = Pt(8)

    p_sub = tf1.add_paragraph()
    p_sub.text = "Honeypot-Based Deception with Automated IP Blocking"
    p_sub.font.size = Pt(22)
    p_sub.font.color.rgb = ACCENT_ORANGE
    p_sub.space_after = Pt(24)

    p_desc = tf1.add_paragraph()
    p_desc.text = "Signature-Independent Threat Detection & Real-Time SOC Telemetry"
    p_desc.font.size = Pt(15)
    p_desc.font.color.rgb = TEXT_MUTED

    # Bottom footer info
    fbox = slide1.shapes.add_textbox(Inches(1.0), Inches(5.8), Inches(11.3), Inches(0.8))
    tff = fbox.text_frame
    pf = tff.paragraphs[0]
    pf.text = "Built with Python FastAPI, Async SQLAlchemy, SQLite, React 18, and Vite"
    pf.font.size = Pt(12)
    pf.font.color.rgb = TEXT_MUTED

    # ==========================================
    # SLIDE 2: PROBLEM STATEMENT & MOTIVATION
    # ==========================================
    slide2 = prs.slides.add_slide(blank_layout)
    add_bg(slide2)
    add_header(slide2, "Problem Statement: Limits of Traditional IDS")

    create_card(
        slide2, Inches(0.8), Inches(1.8), Inches(5.6), Inches(4.8),
        "Limitations of Signature-Based IDS",
        [
            "Relies heavily on databases of known attack patterns (Snort, Suricata).",
            "Zero-Day Blindspot: Incapable of detecting novel, undocumented vulnerabilities.",
            "High False Positive Rate: Legitimate employee traffic often triggers false alarms.",
            "Polymorphic Evasion: Attackers easily mutate payloads to bypass signature hashing."
        ],
        badge="THE CHALLENGE"
    )

    create_card(
        slide2, Inches(6.9), Inches(1.8), Inches(5.6), Inches(4.8),
        "The Deception Philosophy",
        [
            "Core Axiom: 'If an internal decoy asset has zero legitimate business purpose, ANY interaction is malicious.'",
            "Signature-Independence: Detection is based on intent and interaction, not known signatures.",
            "Early Reconnaissance Trapping: Catches hackers while they map network directories, before actual compromise.",
            "Near-Zero False Positives: Regular users have no link or reason to touch port 8080."
        ],
        badge="THE PARADIGM SHIFT"
    )

    # ==========================================
    # SLIDE 3: SYSTEM ARCHITECTURE
    # ==========================================
    slide3 = prs.slides.add_slide(blank_layout)
    add_bg(slide3)
    add_header(slide3, "End-to-End System Architecture")

    col_w = Inches(3.6)
    create_card(
        slide3, Inches(0.8), Inches(1.8), col_w, Inches(4.8),
        "1. Decoy Trap Layer",
        [
            "Isolated FastAPI service on Port 8080.",
            "CorpNet Enterprise Portal with working credentials trap.",
            "13 high-value decoy endpoints (/.env, /api/keys, /admin, /backup).",
            "Lures attackers into spending time in safe sandbox."
        ],
        badge="PORT 8080"
    )

    create_card(
        slide3, Inches(4.85), Inches(1.8), col_w, Inches(4.8),
        "2. Analysis & Blocking",
        [
            "Detection Engine evaluates request history, count, and endpoint sensitivity.",
            "Severity Scoring: LOW, MEDIUM, HIGH, CRITICAL.",
            "Blocking Manager: Automated simulated firewall blocking.",
            "Immediate 403 Forbidden enforcement on threshold breach."
        ],
        badge="PORT 8000"
    )

    create_card(
        slide3, Inches(8.9), Inches(1.8), col_w, Inches(4.8),
        "3. SOC Dashboard",
        [
            "React 18 + Vite monitoring interface on Port 5173.",
            "Real-time Server-Sent Events (SSE) telemetry stream.",
            "Threat breakdown charts, timeline metrics, and IP investigations.",
            "One-click IP unblock and forensic event inspection."
        ],
        badge="PORT 5173"
    )

    # ==========================================
    # SLIDE 4: THE FAKE HONEYPOT WEBSITE
    # ==========================================
    slide4 = prs.slides.add_slide(blank_layout)
    add_bg(slide4)
    add_header(slide4, "Decoy Environment: CorpNet Enterprise Portal")

    create_card(
        slide4, Inches(0.8), Inches(1.8), Inches(5.6), Inches(4.8),
        "Realistic Visual Deception",
        [
            "Zero-Trust Enterprise UI designed after modern systems (Workday/Okta).",
            "Working Trap Login: 'admin' / 'admin123' authentically authenticates and redirects.",
            "Decoy Operations Dashboard with live fake feeds & resource meters.",
            "Searchable Employee Directory (152 fake profiles with clearance levels).",
            "Confidential Reports Vault with simulated SHA-256 hashes."
        ],
        badge="HIGH-INTERACTION FRONTEND"
    )

    create_card(
        slide4, Inches(6.9), Inches(1.8), Inches(5.6), Inches(4.8),
        "13 High-Value Decoy Endpoints",
        [
            "Credential Traps: /.env, /api/keys (Fake API tokens & DB credentials).",
            "Reconnaissance Traps: /robots.txt, /api/servers, /api/users.",
            "Privilege Traps: /admin (danger zone), /wp-admin (botnet lure).",
            "Data Exfiltration Traps: /backup, /documents/Q4-Finance.",
            "All data strictly synthetic — zero real host risk."
        ],
        badge="STRATEGIC LURES"
    )

    # ==========================================
    # SLIDE 5: DETECTION & AUTOMATED BLOCKING
    # ==========================================
    slide5 = prs.slides.add_slide(blank_layout)
    add_bg(slide5)
    add_header(slide5, "Detection Engine & Automated IP Blocking")

    create_card(
        slide5, Inches(0.8), Inches(1.8), Inches(5.6), Inches(4.8),
        "Multi-Factor Scoring Engine",
        [
            "Endpoint Weighting: High-value files (/.env, /api/keys) score higher severity immediately.",
            "Velocity & Frequency: Rapid repeated probing elevates severity from LOW to CRITICAL.",
            "Reconnaissance Breadth: Scanning across 3+ unique endpoints triggers scan flags.",
            "Audit Trail: Every interaction is persisted to SQLite with headers and source metadata."
        ],
        badge="DETECTION RULES"
    )

    create_card(
        slide5, Inches(6.9), Inches(1.8), Inches(5.6), Inches(4.8),
        "Automated Mitigation Engine",
        [
            "Autonomous Decision: Severity >= Threshold triggers automated blocking.",
            "Simulation Mode: Persisted to blocked_ips database table.",
            "Instant 403 Enforcement: Honeypot checks block table before rendering any asset.",
            "SOC Control: Security analysts can inspect reasons and unblock IPs with 1 click."
        ],
        badge="ACTIVE DEFENSE"
    )

    # ==========================================
    # SLIDE 6: LIVE DEMONSTRATION & ATTACK SCENARIOS
    # ==========================================
    slide6 = prs.slides.add_slide(blank_layout)
    add_bg(slide6)
    add_header(slide6, "Attack Simulation & Demo Scenarios")

    create_card(
        slide6, Inches(0.8), Inches(1.8), col_w, Inches(4.8),
        "Scenario 1: Credential Brute Force",
        [
            "Attacker targets /login with dictionary attacks.",
            "Simulator tests root, admin, testuser.",
            "Severity escalates with probe count.",
            "Dashboard alerts SOC with submitted username metadata."
        ],
        badge="AUTH_PROBE"
    )

    create_card(
        slide6, Inches(4.85), Inches(1.8), col_w, Inches(4.8),
        "Scenario 2: Reconnaissance Sweep",
        [
            "Attacker spider explores /robots.txt, /api/servers, and /api/users.",
            "Detection engine identifies breadth of scan.",
            "Categorized as RECON & EXFIL PROBE.",
            "Automated IP block triggered."
        ],
        badge="RECONNAISSANCE"
    )

    create_card(
        slide6, Inches(8.9), Inches(1.8), col_w, Inches(4.8),
        "Scenario 3: Secret Exfiltration",
        [
            "Attacker attempts to steal /.env and /api/keys.",
            "Flagged as CRITICAL severity immediately.",
            "Attacker receives decoy credentials.",
            "Host IP blocked with 403 Forbidden on next click."
        ],
        badge="CREDENTIAL_PROBE"
    )

    # ==========================================
    # SLIDE 7: RESULTS, TESTING & TECH STACK
    # ==========================================
    slide7 = prs.slides.add_slide(blank_layout)
    add_bg(slide7)
    add_header(slide7, "Implementation Details & Test Validation")

    create_card(
        slide7, Inches(0.8), Inches(1.8), Inches(5.6), Inches(4.8),
        "Full-Stack Technology Stack",
        [
            "Backend API: Python 3.12, FastAPI, Uvicorn.",
            "Database & ORM: Async SQLite + SQLAlchemy 2.0.",
            "Real-Time Stream: Server-Sent Events (SSE).",
            "Frontend: React 18, Vite, Lucide Icons, Recharts.",
            "Testing Framework: Pytest, Pytest-AsyncIO, HTTPX."
        ],
        badge="PRODUCTION ARCHITECTURE"
    )

    create_card(
        slide7, Inches(6.9), Inches(1.8), Inches(5.6), Inches(4.8),
        "Validation & Test Metrics",
        [
            "100% Automated Test Pass: 33 out of 33 unit and integration tests passing.",
            "Low Latency: Real-time SSE alert broadcast in < 50ms.",
            "Zero Host Risk: All simulated data cleanly containerized and isolated.",
            "Clean Production Build: Frontend bundles minified and verified with Vite."
        ],
        badge="33 / 33 TESTS PASSED"
    )

    # ==========================================
    # SLIDE 8: CONCLUSION & FUTURE SCOPE
    # ==========================================
    slide8 = prs.slides.add_slide(blank_layout)
    add_bg(slide8)
    add_header(slide8, "Conclusion & Future Enhancements")

    create_card(
        slide8, Inches(0.8), Inches(1.8), Inches(5.6), Inches(4.8),
        "Project Achievements",
        [
            "Successfully eliminated signature dependency through deception.",
            "Delivered end-to-end active defense pipeline (Detect -> Analyze -> Block -> Alert).",
            "Ultra-realistic honeypot website prevents attacker suspicion.",
            "Complete SOC dashboard enables visual forensic investigation."
        ],
        badge="SUMMARY"
    )

    create_card(
        slide8, Inches(6.9), Inches(1.8), Inches(5.6), Inches(4.8),
        "Future Roadmap",
        [
            "AI-Powered Adaptive Deception: LLM-generated fake responses based on attack style.",
            "Kernel-Level Firewall Sync: Automatic iptables / Windows Firewall rule generation.",
            "Distributed Honeytokens: Embedding fake database records inside real production DBs.",
            "SIEM Integration: Forwarding CEF/Syslog events to Splunk or Microsoft Sentinel."
        ],
        badge="NEXT STEPS"
    )

    output_path = os.path.abspath("NIDS_Project_Presentation.pptx")
    prs.save(output_path)
    print(f"Presentation saved successfully to: {output_path}")

if __name__ == "__main__":
    create_deck()
