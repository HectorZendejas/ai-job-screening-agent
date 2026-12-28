# Candidate profile — Hector Zendejas Rebouças

(Source of truth for the AI. Everything written in applications must be supported by this file. Edit it whenever your resume changes.)

## Contact
- Email: hectorzr10@gmail.com | Phone: +55 85 99957-0916
- GitHub: https://github.com/HectorZendejas | YouTube: https://youtube.com/@hectorzere
- Based in Fortaleza, Ceará, Brazil (remote).

## Objective
Full-time / effective position in Technology focused on Software Development or Artificial Intelligence.

## Background
- U.S. citizen by birth (born in San Francisco, California) and Brazilian national. Authorized to work in the U.S. with no visa sponsorship needed. Lived 10 years in Mexico; lives in Brazil since 2018.
- Available to start immediately. Open to full-time employment or contractor agreements.
- Languages: Portuguese (fluent), Spanish (fluent), English (fluent). Spelling Bee winner 2015 (Instituto América, Veracruz, Mexico).

## Education
- B.Sc. Computer Science (completed) — Universidade de Fortaleza (UNIFOR), started 2023. Capstone (TCC) on ML airline ticket price prediction. Recent graduate — not currently enrolled in any degree program (not eligible for internships that require current enrollment).

## Experience
**Deepful AI — Customer Success & Artificial Intelligence Intern (Jan 2026 – present)**
- AI-powered corporate training platform for the pharmaceutical industry, serving clients such as Nestlé, J&J, Pfizer, Merck, Aché, Eurofarma, Hypera, EMS, Glenmark, Merz and Wörwag.
- Built 65+ AI simulation scenarios (role-plays with physicians and retail pharmacy staff) in Portuguese, English and Spanish, including personas, objections, evaluation criteria and performance metrics.
- Worked with clients and teams outside Brazil (Hungary, Kazakhstan, Peru) and delivered Spanish-language demos.
- Developed the block-based prompt structure (profile, behavior, interaction rules, objections, closing) now used in most scenarios on the platform.
- Functional testing in staging and production and transcript audits, identifying hallucinations, AI comprehension failures and report inconsistencies.
- Analyzed reports and dashboards, wrote client access and dashboard guides, configured user teams.
- Collaborates with Product and Engineering teams relaying feedback, bugs and improvement suggestions; supports pilot projects and kick-off meetings.

**MEX Soluções Digitais — Co-founder (technology and development)**
- Multidisciplinary studio combining marketing and technology for businesses of different sizes and industries; leads technology and development.
- Built corporate websites for businesses in Ceará, Brazil, from content gathering to launch, focusing on UX, SEO, responsiveness and performance.
- Created MEX's own website in three languages (PT, EN, ES), including visual identity, page structure, animations and copy.
- Works with the digital marketing side (social media, paid ads on Instagram and Google, Google Business Profile, design), connecting websites, campaigns and data.

## Projects
### LLM / Agentic systems
- **AI Short-Form Video Factory for the band Infinita Madrugada** — Python pipeline that turns the band's YouTube videos (live shows, music videos) into captioned vertical short videos for YouTube Shorts, TikTok and Instagram Reels. Processes only new videos; picks highlights combining Gemini video analysis, audio energy and YouTube's retention heatmap; reframes to 9:16 with automatic face-following framing; renders animated lyric captions aligned to the official lyrics; writes titles, descriptions and hashtags in the band's voice; HTML gallery to approve videos before posting. Fault-tolerant with retries and model fallback. Tech: Python, Gemini API, OpenCV, NumPy, FFmpeg, yt-dlp.
- **AI Job Search & Screening Agent (2026, in daily use for my own job search)** — Python pipeline that collects job postings from 6 sources (~6,000 processed), pre-filters ~95% with rules, scores fit/eligibility with an LLM and writes tailored cover letters. (On the resume it is described as search & screening; do not emphasize automatic submission in applications.)
  - Collects postings from ~35 company job boards (Greenhouse and Lever APIs), remote job sites, Brazilian developer-community job repositories on GitHub, and LinkedIn job-alert emails read via IMAP; a keyword/location pre-filter narrows thousands of postings before any LLM call.
  - Data: postings stored in SQLite with a status state machine (new → filtered → scored → sent / manual / error). Knowledge source is a single structured candidate profile plus YAML standard answers; since it is small, no chunking or vector search — the full profile goes into the system prompt with prompt caching, so every call is grounded in the complete source.
  - LLM steps (Gemini, with Claude as configurable alternative): scores each posting 0–100 with eligibility and reasoning, writes a tailored cover letter in the posting's language, and answers custom application-form questions; outputs constrained to Pydantic schemas (structured output); automatic fallback across models on rate limits/outages.
  - Actions: sends applications via Gmail (SMTP), fills and submits application forms with a headless browser (Playwright), including custom dropdowns, and reads email verification codes from Gmail to complete submissions.
  - Groundedness & evaluation: prompts forbid facts outside the profile; when there is no factual basis the model returns an empty answer and the job goes to a manual queue instead of guessing. Ran in dry-run mode first, reviewing scores, letters and full-page screenshots of filled forms before enabling real submissions (this caught integration bugs such as dropdowns not being saved). Daily email reports for ongoing auditing. Runs daily via Windows Task Scheduler.

### AI / Machine Learning
- Supervised regression & classification from scratch (simple/Tikhonov-regularized linear regression; Gaussian classifiers incl. Naive Bayes) on EMG signals for facial recognition; Monte Carlo statistical validation.
- Neural networks from scratch: Perceptron, ADALINE, MLP, RBF; analysis of under/overfitting, learning curves, confusion matrices.
- House Price Prediction: Ridge regression, 8 engineered features, imputation, standardization, log target. RMSLE 0.112 (5-fold CV), R² ≈ 0.934.
- Capstone: comparison of three ML algorithms for domestic airline ticket price prediction in India (accuracy, generalization, computational efficiency).
- Metaheuristics: Hill Climbing, Local/Global Random Search with hyperparameter selection; Simulated Annealing for 8-Queens.
- Pill detection in blister packs with YOLOv8n fine-tuning (pill/no_pill), data augmentation, mAP@0.5, mAP@0.5:0.95, precision/recall.

### Application development
- Capstone Project 2 — Snap Frame: web platform connecting creative professionals (mainly photographers, also designers, illustrators, 3D, motion, branding and UI designers) with local clients through location-based search. Built with a teammate, validated with 13 users, presented to a thesis committee (Nov 2026). Tech: Node.js, Express, SQLite, JavaScript, Multer, Sharp.
- Java MVC book registration app.
- Kotlin accessibility app for cultural venues (people with disabilities).
- Full-stack calorie tracker with external API integration and state management.
- Portfolio website for a music producer.

### Systems & simulations
- Serial vs parallel sorting algorithms performance analysis in Java (CSV metrics, JFreeChart).
- Smart parking simulator (ESP32, Wokwi, Node-RED).
- Logic circuit in Logisim (RAM + write counter).
- Hospital management database (SQL modeling).
- 2D/3D games in Godot (GDScript).
- Tautology tester in JavaScript (Tableaux method).
- Gauss / Gauss–Jordan in C++.
- P2P network search simulator: six search algorithms, CLI wizard, Flask web UI with graph visualization.
- SQL query processor (Tkinter): syntax validation, relational algebra conversion, operator graph, optimization heuristics, execution plan.
- Microservices with Docker Compose (Python front-end, Java services), Locust load testing.

### University outreach projects (UNIFOR)
- SOS Unifor (2026): emergency notification system between students and the campus paramedic team (building, severity, description in a few taps; sound alert for paramedics). Authentication, role-based access control (student, paramedic, admin), LGPD-compliant data protection, safeguards against false alarms; 26 automated tests and simulations with students. UN SDGs 3 and 9. Tech: Python, Django, Django REST Framework, SQLite, token authentication.
- Educational YouTube video comparing Random Forest, XGBoost and KNN (2026). UN SDGs 4 and 9.

## Technical skills
Python, Java, JavaScript, C++, Kotlin, GDScript; HTML, CSS, React, Node.js, Express, Django, Django REST Framework, Flask; OpenCV, FFmpeg; MySQL, MongoDB, SQL, SQLite; Docker / Docker Compose; Node-RED, ESP32; machine learning (regression, classification, neural networks), YOLOv8; LLM APIs (Gemini, Claude), structured outputs (Pydantic), prompt caching, agentic workflows, browser automation (Playwright), IMAP/SMTP automation; RStudio, Excel; prompt engineering / LLM evaluation.

## Certifications
AWS Cloud Practitioner Essentials (2025); AWS Foundations: Cloud Essentials (2025); MIT Professional Education — Intro to Generative AI, Internet of Things, Digital Transformation; Google — AI & Productivity; Microsoft & Founderz — Responsible Prompting (2025); Santander Open Academy — Python, ChatGPT Fundamentals, Cursor with Python; Udemy — Algorithms & Programming Logic.

Additional training: Storytelling for Digital Marketing — University of Chicago; E-commerce and Business Management — IE University.

## Other
Social media manager for the band Infinita Madrugada (content, audiovisual, engagement metrics); roadie, technical producer and photographer for music events.

## Seniority (important for scoring)
About 1 year of professional experience (internship) plus extensive academic projects. Best fit: internship, trainee, junior, entry-level, new grad.
