"""Everything that shows up on the site lives here. Edit this file, not the templates."""

SITE_URL = "https://dhruvii.dev"
NAME = "Dhruv Sharma"
HANDLE = "Dhruvii"
# Other names people might search for. Used in structured data, not stuffed into the page.
ALIASES = ["Dhruvii", "Dhruvii Dev", "dhruvii.dev", "Dhruv Sharma Dhruvii"]
TITLE = "Dhruv Sharma (Dhruvii) | Python & Data Science"
DESCRIPTION = (
    "Dhruv Sharma (Dhruvii): Computer Science graduate in data science, "
    "using Python, analytics and AI tools in hospital operations. "
    "Projects, live demo and CV."
)
JOB_TITLE = "Executive Assistant to the CEO"
# Bump this when the content changes; it goes into the sitemap.
LAST_UPDATED = "2026-12-16"

EMAIL_USER = "dhruvii130723"
EMAIL_HOST = "gmail.com"

LINKS = {
    "github": "https://github.com/dhruvsharma-0713",
    "linkedin": "https://www.linkedin.com/in/dhruviii/",
    "credly": "https://www.credly.com/users/dhruvii/badges/credly",
}

HERO = {
    "kicker": "Executive Assistant to the CEO · Data science graduate",
    "headline_start": "Python and data science, applied to",
    # The first entry is what shows without JavaScript; the rest rotate in.
    "rotate": ["hospital operations.", "planning.", "dashboards.", "workflow design."],
    "blurb": (
        "I work in the CEO's office of a multispecialty hospital in western Uttar "
        "Pradesh that hasn't opened yet. I graduated in Computer Science with a "
        "Data Science specialisation, and I use Python, Excel, dashboards and AI "
        "tools in the day-to-day work."
    ),
}

# The little Python session in the hero card. Plain strings, shown as typed.
CONSOLE = [
    (">>> ", 'me = Person("Dhruv Sharma", alias="Dhruvii")'),
    (">>> ", "me.role"),
    ("", "'Executive Assistant to the CEO'"),
    (">>> ", "me.toolkit"),
    ("", "['Python', 'pandas', 'scikit-learn', 'Excel', 'AI tools']"),
    (">>> ", "me.learning"),
    ("", "'healthcare operations, on the job'"),
]

MARQUEE = [
    "Python", "pandas", "NumPy", "scikit-learn", "Jupyter", "Matplotlib",
    "Seaborn", "Excel", "Dashboards", "Whisper", "Groq API", "BM25",
    "Starlette", "Git", "SOPs", "Workflow design",
]

NOW = {
    "role": "Executive Assistant to the CEO",
    "since": "Since October 2026",
    "org": "A multispecialty hospital in western Uttar Pradesh, pre-launch",
    "intro": (
        "The hospital is still being set up, so most of the work is planning. "
        "I came in with no healthcare background, and I'm learning the industry "
        "while doing the work."
    ),
    # (icon name from templates/icons.html, title, line)
    "areas": [
        ("chart", "Planning & budgets", "Financial planning and budgeting support for the first phase"),
        ("dash", "Dashboards", "Dashboards for leadership reporting"),
        ("doc", "SOPs", "Standard operating procedures, written against hospital accreditation standards (NABH)"),
        ("flow", "Patient flow", "Outpatient (OPD) patient-flow and workflow design"),
        ("org", "Org & staffing", "Organisation structure and staffing plans"),
        ("map", "Market research", "Market research and catchment-area study"),
        ("deck", "Decks", "Presentations and decks for the CEO"),
        ("bolt", "Automation", "Using Python, Excel and AI tools to cut repetitive work"),
    ],
    "note": "The details of this work are internal, so I don't share specifics here.",
}

ABOUT = [
    "I work mostly in Python: pandas and scikit-learn for analysis and models, "
    "and small scripts and services around them.",
    "Outside work I build small things in Python: a search tool for a video "
    "course, a Redis-like key-value store, data pipelines, and models from job "
    "simulations. Most of them run live on this site, and each write-up says "
    "where it falls short.",
    "Most of my repositories are learning work. I'd rather say that up front "
    "than dress it up.",
]

EDUCATION = {
    "degree": "B.Sc. (Hons.) Computer Science, Data Science specialisation",
    "school": "Galgotias University",
    "years": "2022 – 2026",
}

TIMELINE = [
    ("Oct 2026 – now", "Executive Assistant to the CEO",
     "Multispecialty hospital, western Uttar Pradesh (pre-launch)"),
    ("2022 – 2026", "B.Sc. (Hons.) Computer Science, graduated",
     "Galgotias University · Data Science specialisation"),
]

KNOWS_ABOUT = [
    "Python", "Data science", "Machine learning", "pandas", "scikit-learn",
    "Data analysis", "Dashboards", "Retrieval-augmented generation",
    "Hospital operations",
]

SKILLS = {
    "Languages": ["Python", "HTML/CSS"],
    "Data & ML": ["pandas", "NumPy", "scikit-learn", "Matplotlib", "Seaborn", "Jupyter"],
    "LLM tooling": ["Whisper", "Ollama", "Groq API", "BM25 / embeddings retrieval"],
    "Tools": ["Excel", "Dashboards", "Git & GitHub", "Vercel"],
}

# Each project gets a page at /projects/<slug>.
#   demo_kind: which live demo the page shows (templates/demos/<kind>.html), or None
#   featured:  shown in the big grid on the home page; the rest go under "More projects"
#   repo:      None when the code isn't ready to link publicly
PROJECTS = [
    {
        "slug": "course-qa",
        "title": "Course Q&A: find the moment in a video",
        "tagline": "Ask a question, get the video number and timestamp where it's taught.",
        "stack": ["Python", "Whisper large-v2", "bge-m3 via Ollama", "Llama 3", "pandas"],
        "repo": "https://github.com/dhruvsharma-0713/RAG-Teaching-Assistant",
        "demo_kind": "qa",
        "featured": True,
        "flow": ["Lecture video", "Whisper", "Chunks", "Retrieval", "LLM", "Video + timestamp"],
        "summary": [
            "Converts lecture videos to audio, transcribes them with Whisper "
            "large-v2 (Hindi speech translated to English), and stores the "
            "timestamped chunks as JSON.",
            "Each chunk is embedded with bge-m3 (run locally through Ollama) and "
            "kept in a pandas dataframe. A question is embedded the same way, the "
            "30 closest chunks are found by cosine similarity, and a local Llama 3 "
            "model writes an answer that points to the video number and time range.",
        ],
        "limits": [
            "It runs locally; the pipeline is not deployed as a service.",
            "I haven't measured answer quality against a labelled set of questions.",
            "The live demo on this site is a lighter version of the idea: keyword "
            "(BM25) search plus Llama 3.3 70B on Groq, over the transcript of 18 "
            "videos. It does not use the embeddings.",
        ],
    },
    {
        "slug": "ba-booking",
        "title": "British Airways booking prediction",
        "tagline": "Forage job simulation: a booking model you can tune live, and a lounge lookup.",
        "stack": ["Python", "pandas", "scikit-learn", "Random Forest"],
        "repo": "https://github.com/dhruvsharma-0713/BA-Data-Science-Simulation",
        "demo_kind": "ba",
        "featured": True,
        "flow": ["50k bookings", "One-hot encoding", "Random Forest", "Precision / recall"],
        "summary": [
            "Task 1: grouped 10,000 flights by haul, arrival region and time of day "
            "to build a lookup of which lounge (Concorde Room, First, Club) a "
            "passenger is eligible for.",
            "Task 2: a Random Forest on the 50,000-row customer booking dataset to "
            "predict whether a booking completes, with one-hot encoded features and "
            "a one-slide summary for a non-technical reader.",
        ],
        "limits": [
            "Only 15.0% of bookings in the data are completed, so a model that "
            "always says 'no' is already about 85% accurate. The headline accuracy "
            "of roughly 85% says very little on its own.",
            "On the held-out set the notebook's own report shows precision 0.52 and "
            "recall 0.14 for completed bookings: the model finds few of them.",
            "Next steps would be class weighting or threshold tuning, and judging "
            "by precision/recall or AUC instead of accuracy. The lab below does the "
            "threshold part: it re-runs the notebook exactly (same split and seed) "
            "and lets you move the cut-off.",
        ],
    },
    {
        "slug": "kv-engine",
        "title": "KV-Engine: a Redis-like key-value store",
        "tagline": "An in-memory key-value server in Python, with expiry and batch commands.",
        "stack": ["Python", "gevent", "Flask", "pytest"],
        "repo": "https://github.com/dhruvsharma-0713/kv-engine",
        "demo_kind": "kv",
        "featured": True,
        "flow": ["Client", "TCP socket", "Command parser", "Handler", "RESP reply"],
        "summary": [
            "A networked server built on gevent that speaks a small part of the "
            "Redis protocol: SET (with EX expiry), GET, DELETE, MSET, MGET, INCR, "
            "KEYS, DBSIZE and FLUSH. Each client connection is a lightweight "
            "greenlet, so many clients can talk to it at once.",
            "Write commands are appended to a log file (AOF) so the data could be "
            "replayed after a restart. A small Flask dashboard polls the server and "
            "shows every key, and a pytest suite covers each command.",
        ],
        "limits": [
            "KEYS and DBSIZE still count keys whose expiry has passed; a key is "
            "only removed when someone GETs it. DELETE leaves the expiry entry behind.",
            "The AOF is written but never replayed on start-up, so persistence is half done.",
            "The demo on this page runs the same command handlers, but without the "
            "socket and the log file: your store lives in your browser tab and is "
            "sent along with each command.",
        ],
    },
    {
        "slug": "tata-credit-risk",
        "title": "Tata iQ: credit delinquency risk",
        "tagline": "Forage job simulation: EDA, three models, and why I recommended rules before a model.",
        "stack": ["Python", "pandas", "scikit-learn", "Logistic Regression", "Random Forest"],
        "repo": "https://github.com/dhruvsharma-0713/Micro_Internship_at_TATA-IQ",
        "demo_kind": "tata",
        "featured": True,
        "flow": ["500 customers", "EDA", "3 models", "AUC near 0.5", "Rules first"],
        "summary": [
            "A four-task simulation for a collections team: explore a 500-customer "
            "credit dataset, train models to flag likely delinquent accounts, write "
            "a business summary, and design an AI-assisted collections process.",
            "The EDA cleaned inconsistent labels (EMP vs Employed), filled missing "
            "income, credit score and loan balance values, and compared delinquency "
            "across customer groups.",
            "Logistic regression, a decision tree and a tuned random forest all "
            "scored close to chance on the test set. So the recommendation was a "
            "simple rules-based system first, logging every outcome, and a model "
            "later once there is enough labelled data.",
        ],
        "limits": [
            "The dataset is small (500 rows, 80 delinquent), and the test set has "
            "only 16 delinquent accounts, so every score here is noisy.",
            "The data is synthetic, made for the simulation. The patterns, or the "
            "lack of them, say nothing about real borrowers.",
        ],
    },
    {
        "slug": "cities-pipeline",
        "title": "Wikipedia cities pipeline",
        "tagline": "Scrape, clean and chart the world's largest cities.",
        "stack": ["Python", "pandas", "requests", "Matplotlib", "schedule"],
        "repo": "https://github.com/dhruvsharma-0713/Automated-Data-Pipeline-Python",
        "demo_kind": "cities",
        "featured": False,
        "flow": ["Wikipedia", "Scrape table", "Clean", "Top 10", "Chart"],
        "summary": [
            "A small automated pipeline: pull the largest-cities table from "
            "Wikipedia with requests and pandas.read_html, save it as CSV, clean "
            "the population column, and draw the ten biggest cities with Matplotlib.",
            "A controller script uses the schedule library to run the whole thing "
            "every day at a set time.",
        ],
        "limits": [
            "The original picks 'the second table on the page', which breaks if "
            "Wikipedia adds a table above it. The live version finds the table by "
            "its headers instead.",
            "The live run here is a standard-library port of the same steps; pandas "
            "and Matplotlib are too heavy for this site's server function. It gives "
            "the same top 10 as the original, which I checked when building it.",
        ],
    },
    {
        "slug": "vidstack",
        "title": "VidStack: automated vertical video studio",
        "tagline": "Turns written notes into narrated 9:16 videos and schedules them to Shorts and Reels.",
        "stack": ["Python", "FastAPI", "FFmpeg", "Edge-TTS", "Groq", "SQLite"],
        "repo": "https://github.com/dhruvsharma-0713/VidStack",
        "demo_kind": None,
        "featured": False,
        "flow": ["Notes", "Script engine", "Text to speech", "FFmpeg render", "Scheduler", "Upload"],
        "summary": [
            "A Python pipeline that writes a short script from an idea, narrates "
            "it with text-to-speech, renders a vertical video with captions in one "
            "FFmpeg pass, and queues it for upload.",
            "Each channel (a Bhagavad Gita wisdom channel and a gaming stories "
            "channel) has its own login and video queue. A background scheduler in "
            "FastAPI picks up videos when they're due and publishes them through "
            "the YouTube Data API and the Instagram Graph API.",
        ],
        "limits": [
            "It needs a set of paid and OAuth-protected keys (LLM, voice, YouTube, "
            "Instagram), so there's no public demo of it here.",
            "It runs on my machine; it isn't hosted as a service.",
        ],
    },
    {
        "slug": "gym-portal",
        "title": "Gym membership portal (concept)",
        "tagline": "A practice React app: plans, sign-up, member portal, admin dashboard and QR check-in.",
        "stack": ["React", "Vite", "Tailwind CSS", "html5-qrcode"],
        "repo": None,
        "demo_kind": None,
        "featured": False,
        "flow": ["Plans", "Sign-up", "Member portal", "QR check-in", "Admin dashboard"],
        "summary": [
            "A single-page React app for a made-up gym: membership plans and "
            "checkout, a member portal with renewals and receipts, a class "
            "timetable, a BMI calculator, and an admin dashboard for managing members.",
            "Members check in by scanning a QR code with the phone camera (html5-qrcode).",
        ],
        "limits": [
            "It's a front-end practice project; there's no real backend or payments.",
            "The code isn't linked yet while I tidy up the repository.",
        ],
    },
    {
        "slug": "house-price",
        "title": "House price prediction",
        "tagline": "An end-to-end scikit-learn pipeline, built while learning.",
        "stack": ["Python", "pandas", "scikit-learn", "joblib"],
        "repo": "https://github.com/dhruvsharma-0713/Data_Science",
        "demo_kind": None,
        "featured": False,
        "flow": ["Housing data", "Stratified split", "Pipeline", "Random Forest", "joblib"],
        "summary": [
            "Stratified train/test split on income category, a preprocessing "
            "pipeline (median imputation, scaling, one-hot encoding), a Random "
            "Forest regressor, and joblib to save and reload the trained model.",
            "It sits in a repository of notebooks I wrote while working through "
            "the Code With Harry data science course: NumPy, pandas, Matplotlib, "
            "Seaborn, sklearn and a first look at neural networks.",
        ],
        "limits": [
            "This is a guided learning project, not original research.",
        ],
    },
]

# (issuer, title, kind, file)
CREDENTIALS = [
    ("IBM", "Python for Data Science", "Course", "ibm-python-ds.pdf"),
    ("IBM", "Data Analysis", "Course", "ibm-data-analysis.pdf"),
    ("IBM", "Data Visualization", "Course", "ibm-data-visualization.pdf"),
    ("IBM", "AI Fundamentals", "Course", "ibm-ai-fundamentals.pdf"),
    ("Forage", "British Airways: Data Science", "Job simulation", "british-airways-forage.pdf"),
    ("Forage", "Tata Group", "Job simulation", "tata-forage.pdf"),
    ("Forage", "Siemens", "Job simulation", "siemens-forage.pdf"),
    ("Code With Harry", "Data Science", "Course", "cwh-data-science.pdf"),
]

DEMO = {
    "samples": [
        "Which video explains the CSS box model?",
        "How do I make a table in HTML?",
        "What are semantic tags?",
        "Where are CSS selectors taught?",
        "What is the difference between inline and block elements?",
    ],
    "note": (
        "Transcript of the first 18 videos (HTML and CSS) of Code With Harry's "
        "Sigma Web Development course, used here as a demo dataset. All credit for "
        "the course content goes to Code With Harry."
    ),
}
