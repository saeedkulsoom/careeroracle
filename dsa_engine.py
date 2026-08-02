"""
dsa_engine.py  —  Career Oracle: the pure Data Structures & Algorithms core.

STEP 1 of the build. This file has ZERO web dependencies. It contains 100% of
the DSA content and can be run and tested on its own in a Python shell:

    from dsa_engine import CareerOracle, create_user
    uid = create_user("Test", 20, "t@t.com", "Intermediate", "pass123")
    o = CareerOracle(uid)
    print(o.get_current_question())

Data structures used (and where):
  - TREE     -> CAREER_TREE : category -> list of careers (Section 7/8 mapping)
  - HASH MAP -> users_data.json persistent store + self.scores live tally
  - HEAP     -> get_results() ranks categories with a max-heap (heapq)
"""

import json
import os
import heapq
import secrets
import hashlib
from datetime import datetime

# ---------------------------------------------------------------------------
# Persistent storage location (the "HashMap on disk")
# ---------------------------------------------------------------------------
_DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "users_data.json")


# ===========================================================================
# 1. CAREER_TREE  — the TREE structure (category -> list of careers)
#    Root: "careers"
#      +-- category node (e.g. "tech")
#            +-- career leaf { id, en, ur, education, skills }
# ===========================================================================
CAREER_TREE = {
    "tech": [
        {
            "id": "software_engineer",
            "en": "Software Engineer",
            "ur": "سافٹ ویئر انجینئر",
            "education": {
                "en": "BS Computer Science / Software Engineering",
                "ur": "بی ایس کمپیوٹر سائنس / سافٹ ویئر انجینئرنگ",
            },
            "skills": {
                "en": ["Problem solving", "Programming", "Logical thinking"],
                "ur": ["مسئلہ حل کرنا", "پروگرامنگ", "منطقی سوچ"],
            },
        },
        {
            "id": "data_scientist",
            "en": "Data Scientist",
            "ur": "ڈیٹا سائنسدان",
            "education": {
                "en": "BS Data Science / Statistics",
                "ur": "بی ایس ڈیٹا سائنس / شماریات",
            },
            "skills": {
                "en": ["Statistics", "Pattern finding", "Curiosity"],
                "ur": ["شماریات", "پیٹرن تلاش کرنا", "تجسس"],
            },
        },
    ],
    "science": [
        {
            "id": "doctor",
            "en": "Doctor",
            "ur": "ڈاکٹر",
            "education": {
                "en": "MBBS + specialisation",
                "ur": "ایم بی بی ایس + تخصص",
            },
            "skills": {
                "en": ["Care for people", "Attention to detail", "Resilience"],
                "ur": ["لوگوں کی دیکھ بھال", "باریک بینی", "استقامت"],
            },
        },
        {
            "id": "research_scientist",
            "en": "Research Scientist",
            "ur": "تحقیقی سائنسدان",
            "education": {
                "en": "BS then MS/PhD in a science field",
                "ur": "بی ایس پھر ایم ایس/پی ایچ ڈی سائنس میں",
            },
            "skills": {
                "en": ["Experimentation", "Patience", "Deep focus"],
                "ur": ["تجربات", "صبر", "گہری توجہ"],
            },
        },
    ],
    "business": [
        {
            "id": "entrepreneur",
            "en": "Entrepreneur",
            "ur": "کاروباری",
            "education": {
                "en": "BBA / self-taught + real ventures",
                "ur": "بی بی اے / خود سیکھنا + حقیقی کاروبار",
            },
            "skills": {
                "en": ["Risk taking", "Leadership", "Seeing opportunity"],
                "ur": ["خطرہ مول لینا", "قیادت", "مواقع دیکھنا"],
            },
        },
        {
            "id": "chartered_accountant",
            "en": "Chartered Accountant",
            "ur": "چارٹرڈ اکاؤنٹنٹ",
            "education": {
                "en": "CA / ACCA",
                "ur": "سی اے / اے سی سی اے",
            },
            "skills": {
                "en": ["Numbers", "Discipline", "Precision"],
                "ur": ["اعداد", "نظم و ضبط", "درستگی"],
            },
        },
    ],
    "creative": [
        {
            "id": "designer",
            "en": "Graphic / UX Designer",
            "ur": "گرافک / یو ایکس ڈیزائنر",
            "education": {
                "en": "BFA Design / self-taught portfolio",
                "ur": "بی ایف اے ڈیزائن / خود ساختہ پورٹ فولیو",
            },
            "skills": {
                "en": ["Visual sense", "Empathy", "Creativity"],
                "ur": ["بصری حس", "ہمدردی", "تخلیقی صلاحیت"],
            },
        },
        {
            "id": "architect",
            "en": "Architect",
            "ur": "معمار",
            "education": {
                "en": "B.Arch (5 years)",
                "ur": "بی آرک (5 سال)",
            },
            "skills": {
                "en": ["Spatial thinking", "Design", "Planning"],
                "ur": ["مقامی سوچ", "ڈیزائن", "منصوبہ بندی"],
            },
        },
    ],
    "social": [
        {
            "id": "teacher",
            "en": "Teacher / Educator",
            "ur": "استاد / معلم",
            "education": {
                "en": "Bachelor's + B.Ed",
                "ur": "بیچلرز + بی ایڈ",
            },
            "skills": {
                "en": ["Communication", "Patience", "Empathy"],
                "ur": ["ابلاغ", "صبر", "ہمدردی"],
            },
        },
        {
            "id": "psychologist",
            "en": "Psychologist",
            "ur": "ماہرِ نفسیات",
            "education": {
                "en": "BS Psychology + MS/clinical training",
                "ur": "بی ایس نفسیات + ایم ایس/کلینیکل تربیت",
            },
            "skills": {
                "en": ["Listening", "Insight", "Compassion"],
                "ur": ["سننا", "بصیرت", "شفقت"],
            },
        },
    ],
}

# The five category labels, kept bilingual for the dashboard/preview UI.
CATEGORY_LABELS = {
    "tech": {"en": "Technology", "ur": "ٹیکنالوجی"},
    "science": {"en": "Science & Medicine", "ur": "سائنس و طب"},
    "business": {"en": "Business", "ur": "کاروبار"},
    "creative": {"en": "Creative & Design", "ur": "تخلیق و ڈیزائن"},
    "social": {"en": "People & Society", "ur": "لوگ و معاشرہ"},
}


# ===========================================================================
# 2. QUESTIONS  — the question bank, organised by level (1, 2, 3)
#    Every question: two option cards. Each option carries a `weights` map
#    { category: points } that feeds the live scoring HashMap.
#    Questions are simple and everyday — no jargon — in English + Urdu.
# ===========================================================================
QUESTIONS = {
    # ---- Level 1: Beginner — broad natural interests -----------------------
    1: [
        {
            "id": "L1Q1",
            "en": "When you have free time, what pulls you in more?",
            "ur": "جب آپ کے پاس فارغ وقت ہو تو آپ کی توجہ کس طرف زیادہ جاتی ہے؟",
            "options": [
                {"en": "Figuring out how something works", "ur": "یہ سمجھنا کہ کوئی چیز کیسے کام کرتی ہے",
                 "icon": "gear", "weights": {"tech": 2, "science": 1}},
                {"en": "Making or imagining something new", "ur": "کوئی نئی چیز بنانا یا سوچنا",
                 "icon": "spark", "weights": {"creative": 2, "business": 1}},
            ],
        },
        {
            "id": "L1Q2",
            "en": "Which kind of problem feels the most fun to solve?",
            "ur": "کس قسم کا مسئلہ حل کرنا آپ کو سب سے دلچسپ لگتا ہے؟",
            "options": [
                {"en": "A tricky puzzle with a clear right answer", "ur": "ایک پیچیدہ پہیلی جس کا واضح درست جواب ہو",
                 "icon": "puzzle", "weights": {"tech": 2, "science": 1}},
                {"en": "A situation where a person needs help", "ur": "ایسی صورتحال جہاں کسی شخص کو مدد درکار ہو",
                 "icon": "heart", "weights": {"social": 2, "science": 1}},
            ],
        },
        {
            "id": "L1Q3",
            "en": "What kind of task makes time disappear for you?",
            "ur": "کس قسم کا کام کرتے ہوئے آپ کو وقت کا احساس نہیں رہتا؟",
            "options": [
                {"en": "Building, drawing, or designing", "ur": "کچھ بنانا، خاکہ کھینچنا یا ڈیزائن کرنا",
                 "icon": "pen", "weights": {"creative": 2}},
                {"en": "Organising, planning, or leading", "ur": "ترتیب دینا، منصوبہ بنانا یا قیادت کرنا",
                 "icon": "flag", "weights": {"business": 2}},
            ],
        },
        {
            "id": "L1Q4",
            "en": "At school, which subject felt most natural?",
            "ur": "اسکول میں کون سا مضمون آپ کو سب سے آسان لگتا تھا؟",
            "options": [
                {"en": "Maths and science", "ur": "ریاضی اور سائنس",
                 "icon": "atom", "weights": {"science": 2, "tech": 1}},
                {"en": "Languages, arts, or social studies", "ur": "زبانیں، فنون یا مطالعہ پاکستان/معاشرت",
                 "icon": "book", "weights": {"social": 2, "creative": 1}},
            ],
        },
        {
            "id": "L1Q5",
            "en": "How do you prefer to work?",
            "ur": "آپ کام کرنا کیسے پسند کرتے ہیں؟",
            "options": [
                {"en": "Quietly and deeply on my own", "ur": "خاموشی سے اور تنہا گہرائی میں",
                 "icon": "moon", "weights": {"tech": 1, "science": 2}},
                {"en": "With people, talking and sharing", "ur": "لوگوں کے ساتھ، بات چیت اور اشتراک میں",
                 "icon": "people", "weights": {"social": 1, "business": 2}},
            ],
        },
    ],
    # ---- Level 2: Medium — sharper, separates the leading categories -------
    2: [
        {
            "id": "L2Q1",
            "en": "You get a whole free day for a project. You would rather:",
            "ur": "آپ کو ایک پورا فارغ دن کسی پروجیکٹ کے لیے ملے۔ آپ کیا کریں گے؟",
            "options": [
                {"en": "Write code or run an experiment", "ur": "کوڈ لکھنا یا کوئی تجربہ کرنا",
                 "icon": "code", "weights": {"tech": 3, "science": 1}},
                {"en": "Design a poster or plan an event", "ur": "پوسٹر ڈیزائن کرنا یا کوئی تقریب منصوبہ بنانا",
                 "icon": "layout", "weights": {"creative": 3, "business": 1}},
            ],
        },
        {
            "id": "L2Q2",
            "en": "Which compliment would mean the most to you?",
            "ur": "کون سی تعریف آپ کے لیے سب سے قیمتی ہوگی؟",
            "options": [
                {"en": "\"You explained that so clearly.\"", "ur": "\"آپ نے یہ بہت واضح طور پر سمجھایا۔\"",
                 "icon": "chat", "weights": {"social": 3, "creative": 1}},
                {"en": "\"You solved what no one else could.\"", "ur": "\"آپ نے وہ حل کیا جو کوئی اور نہ کر سکا۔\"",
                 "icon": "trophy", "weights": {"tech": 2, "science": 2}},
            ],
        },
        {
            "id": "L2Q3",
            "en": "Money aside, a good day at work feels like:",
            "ur": "پیسے کو ایک طرف رکھیں، کام کا اچھا دن آپ کے لیے کیسا ہوتا ہے؟",
            "options": [
                {"en": "I improved someone's life today", "ur": "آج میں نے کسی کی زندگی بہتر بنائی",
                 "icon": "heart", "weights": {"social": 2, "science": 2}},
                {"en": "I built or grew something real", "ur": "میں نے کوئی حقیقی چیز بنائی یا بڑھائی",
                 "icon": "chart", "weights": {"business": 2, "tech": 1, "creative": 1}},
            ],
        },
        {
            "id": "L2Q4",
            "en": "When learning something new, you like it to be:",
            "ur": "کچھ نیا سیکھتے وقت آپ کو کیسا پسند ہے؟",
            "options": [
                {"en": "Hands-on and visual", "ur": "عملی اور بصری",
                 "icon": "hand", "weights": {"creative": 2, "tech": 1}},
                {"en": "Structured with clear rules", "ur": "منظم اور واضح اصولوں کے ساتھ",
                 "icon": "list", "weights": {"business": 2, "science": 1}},
            ],
        },
        {
            "id": "L2Q5",
            "en": "A friend is stuck on a problem. You naturally:",
            "ur": "ایک دوست کسی مسئلے میں پھنسا ہے۔ آپ فطری طور پر:",
            "options": [
                {"en": "Sit and listen until they feel better", "ur": "بیٹھ کر سنتے ہیں یہاں تک کہ وہ بہتر محسوس کریں",
                 "icon": "ear", "weights": {"social": 3}},
                {"en": "Map out steps to fix it", "ur": "اسے حل کرنے کے مراحل ترتیب دیتے ہیں",
                 "icon": "steps", "weights": {"tech": 2, "business": 1}},
            ],
        },
    ],
    # ---- Level 3: Advanced — specific, scenario-based ----------------------
    3: [
        {
            "id": "L3Q1",
            "en": "Your team is behind on a big deadline. The role you take:",
            "ur": "آپ کی ٹیم ایک بڑی ڈیڈ لائن میں پیچھے ہے۔ آپ کون سا کردار لیتے ہیں؟",
            "options": [
                {"en": "Dig into the hardest technical part myself", "ur": "سب سے مشکل تکنیکی حصہ خود سنبھالتا ہوں",
                 "icon": "wrench", "weights": {"tech": 3, "science": 1}},
                {"en": "Rally everyone and divide the work", "ur": "سب کو متحرک کر کے کام تقسیم کرتا ہوں",
                 "icon": "flag", "weights": {"business": 3, "social": 1}},
            ],
        },
        {
            "id": "L3Q2",
            "en": "You can master ONE of these deeply. You pick:",
            "ur": "آپ ان میں سے صرف ایک میں مہارت حاصل کر سکتے ہیں۔ آپ کیا چنیں گے؟",
            "options": [
                {"en": "How the human body and disease work", "ur": "انسانی جسم اور بیماری کیسے کام کرتے ہیں",
                 "icon": "atom", "weights": {"science": 3}},
                {"en": "How to tell a story that moves people", "ur": "ایسی کہانی کہنا جو لوگوں کو متاثر کرے",
                 "icon": "pen", "weights": {"creative": 3, "social": 1}},
            ],
        },
        {
            "id": "L3Q3",
            "en": "Ten years from now, you would be proudest of:",
            "ur": "دس سال بعد آپ کو کس بات پر سب سے زیادہ فخر ہوگا؟",
            "options": [
                {"en": "A product or system thousands rely on", "ur": "ایک پروڈکٹ یا نظام جس پر ہزاروں لوگ انحصار کریں",
                 "icon": "code", "weights": {"tech": 3, "business": 1}},
                {"en": "People I taught, healed, or guided", "ur": "وہ لوگ جنہیں میں نے پڑھایا، شفا دی یا رہنمائی کی",
                 "icon": "people", "weights": {"social": 2, "science": 2}},
            ],
        },
        {
            "id": "L3Q4",
            "en": "Given a blank canvas and a budget, you would:",
            "ur": "ایک خالی کینوس اور بجٹ دیا جائے تو آپ:",
            "options": [
                {"en": "Design a space or a beautiful thing", "ur": "کوئی جگہ یا خوبصورت چیز ڈیزائن کریں",
                 "icon": "layout", "weights": {"creative": 3}},
                {"en": "Start a venture and grow it", "ur": "کوئی کاروبار شروع کر کے بڑھائیں",
                 "icon": "chart", "weights": {"business": 3}},
            ],
        },
        {
            "id": "L3Q5",
            "en": "The kind of recognition you would value most:",
            "ur": "کس قسم کی پہچان آپ کے لیے سب سے قیمتی ہوگی؟",
            "options": [
                {"en": "Respected as an expert who knows the deep truth", "ur": "ایک ماہر کے طور پر جو گہری حقیقت جانتا ہو",
                 "icon": "atom", "weights": {"science": 2, "tech": 2}},
                {"en": "Loved as someone who truly helped others", "ur": "ایسے شخص کے طور پر جس نے واقعی دوسروں کی مدد کی",
                 "icon": "heart", "weights": {"social": 3}},
            ],
        },
    ],
}

MAX_LEVEL = 3
QUESTIONS_PER_LEVEL = 5


# ===========================================================================
# 3. HASH MAP storage functions  (persistent, backed by users_data.json)
#    The JSON file is literally a hash map: { user_id : user_record }.
# ===========================================================================
def _load_all():
    """Read the whole user HashMap from disk (returns {} if missing/empty)."""
    if not os.path.exists(_DATA_FILE):
        return {}
    try:
        with open(_DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, ValueError):
        return {}


def _save_all(data):
    """Write the whole user HashMap back to disk."""
    with open(_DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def _generate_id():
    """Short, unique, upper-case alphanumeric ID, e.g. 'B828F941'."""
    users = _load_all()
    while True:
        uid = secrets.token_hex(4).upper()  # 8 hex chars
        if uid not in users:                # guarantee uniqueness in the map
            return uid


def _hash_password(pw):
    """
    Never store a raw password. We keep a SHA-256 hash (with a fixed salt
    prefix). On login we hash the attempt and compare hashes, so the plain
    password never touches disk.
    """
    return hashlib.sha256(("career-oracle::" + str(pw)).encode("utf-8")).hexdigest()


def _public_user(user):
    """Return a copy of a user record with the password hash stripped out."""
    if user is None:
        return None
    safe = dict(user)
    safe.pop("password", None)
    return safe


def create_user(name, age, email, education, password):
    """
    Insert a new user into the HashMap and return the generated key (ID).
    The password is hashed before storage (never kept in plain text).
    """
    users = _load_all()
    uid = _generate_id()
    users[uid] = {
        "id": uid,
        "name": name,
        "age": age,
        "email": email,
        "education": education,
        "password": _hash_password(password),  # SHA-256 hash, not the raw text
        "results": None,          # latest finished result set
        "results_history": [],    # every past attempt (for the dashboard)
        "level_reached": 0,
        "created_at": datetime.now().isoformat(timespec="seconds"),
    }
    _save_all(users)
    return uid


def get_user(uid):
    """O(1) HashMap lookup by key. Returns the raw record dict or None."""
    return _load_all().get(uid)


def login_user(uid, password):
    """
    Verify an ID + password pair (the returning-user login).
    Returns { ok, reason?, user? } where user has the password hash removed.
    """
    user = _load_all().get(uid)
    if user is None:
        return {"ok": False, "reason": "id_not_found"}
    if user.get("password") != _hash_password(password):
        return {"ok": False, "reason": "wrong_password"}
    return {"ok": True, "user": _public_user(user)}


def change_password(uid, current, new):
    """Update a user's password after confirming the current one."""
    users = _load_all()
    if uid not in users:
        return False, "id_not_found"
    if users[uid].get("password") != _hash_password(current):
        return False, "wrong_current"
    if not new or len(str(new)) < 4:
        return False, "weak_password"
    users[uid]["password"] = _hash_password(new)
    _save_all(users)
    return True, "ok"


def delete_user(uid, password):
    """Permanently remove a user from the HashMap after confirming password."""
    users = _load_all()
    if uid not in users:
        return False, "id_not_found"
    if users[uid].get("password") != _hash_password(password):
        return False, "wrong_password"
    users.pop(uid)
    _save_all(users)
    SESSIONS.pop(uid, None)  # drop any live session too
    return True, "ok"


def save_results_for_user(uid, results, level_reached):
    """
    Store the latest results AND append a timestamped entry to the user's
    history, so the dashboard can show past attempts / performance over time.
    """
    users = _load_all()
    if uid not in users:
        return False
    users[uid]["results"] = results
    users[uid]["level_reached"] = level_reached
    users[uid].setdefault("results_history", []).append({
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "level_reached": level_reached,
        "top_match": results[0] if results else None,
        "results": results,
    })
    _save_all(users)
    return True


def set_custom_id(current_id, new_id):
    """
    Re-key a user in the HashMap (Settings -> Change ID).
    Returns (ok, message_key). Validates that new_id is unique and current exists.
    """
    users = _load_all()
    if current_id not in users:
        return False, "id_not_found"
    new_id = new_id.strip().upper()
    if not new_id:
        return False, "id_empty"
    if new_id in users and new_id != current_id:
        return False, "id_taken"
    record = users.pop(current_id)
    record["id"] = new_id
    users[new_id] = record
    _save_all(users)
    # keep any in-memory live session pointing at the right key
    if current_id in SESSIONS:
        SESSIONS[new_id] = SESSIONS.pop(current_id)
        SESSIONS[new_id].uid = new_id
    return True, "ok"


# ===========================================================================
# 4. CareerOracle  — live scoring HashMap (self.scores), traversal logic,
#    and the HEAP-based get_results() method.
# ===========================================================================
class CareerOracle:
    """
    One live assessment session for a single user.

    self.scores  -> HASH MAP  { category : running_points }
    self.level   -> current level being traversed (1..3)
    self.index   -> position within the current level's question list
    get_results()-> uses a max-HEAP to rank categories, then walks CAREER_TREE
    """

    def __init__(self, uid):
        self.uid = uid
        # live scoring HashMap: every category starts at zero
        self.scores = {category: 0 for category in CAREER_TREE.keys()}
        self.level = 1
        self.index = 0
        self.answers = []  # log of every (question_id, option_index) chosen

    # ---- traversal -------------------------------------------------------
    def get_current_question(self):
        """Return the current question payload, or None if the level is done."""
        if self.index >= QUESTIONS_PER_LEVEL:
            return None
        q = QUESTIONS[self.level][self.index]
        return {
            "level": self.level,
            "number": self.index + 1,
            "total": QUESTIONS_PER_LEVEL,
            "id": q["id"],
            "en": q["en"],
            "ur": q["ur"],
            "options": [
                {"en": o["en"], "ur": o["ur"], "icon": o["icon"]}
                for o in q["options"]
            ],
        }

    def answer(self, option_index):
        """
        Apply an answer: add that option's weights into the scoring HashMap,
        then advance the pointer. Returns True if more questions remain in the
        current level, False if the level is now complete.
        """
        q = QUESTIONS[self.level][self.index]
        option = q["options"][option_index]
        for category, points in option["weights"].items():
            self.scores[category] += points          # HashMap update
        self.answers.append((q["id"], option_index))
        self.index += 1
        return self.index < QUESTIONS_PER_LEVEL

    def level_complete(self):
        return self.index >= QUESTIONS_PER_LEVEL

    def advance_level(self):
        """Move on to the next level (called when the user is NOT satisfied)."""
        if self.level < MAX_LEVEL:
            self.level += 1
            self.index = 0
            return True
        return False

    def is_final(self):
        """True once level 3 is finished — no more asking after this."""
        return self.level >= MAX_LEVEL and self.level_complete()

    # ---- HEAP-based ranking ---------------------------------------------
    def get_results(self, top_n=3):
        """
        Rank categories using a max-heap and map the winners to careers.

        heapq is a MIN-heap, so we push (-score) to pop the highest scores
        first. We then read the leading career out of each top category via
        the CAREER_TREE, and compute a friendly match percentage.
        """
        max_category = max(self.scores.values()) or 1  # avoid /0

        heap = []
        for category, score in self.scores.items():
            heapq.heappush(heap, (-score, category))   # push negated score

        results = []
        used_careers = set()
        while heap and len(results) < top_n:
            neg_score, category = heapq.heappop(heap)  # pop current best
            score = -neg_score
            # friendly match %: leader lands near 100, weaker categories lower.
            match = round(60 + 40 * (score / max_category)) if max_category else 60
            match = max(40, min(99, match))

            for career in CAREER_TREE[category]:
                if career["id"] in used_careers:
                    continue
                used_careers.add(career["id"])
                results.append({
                    "career_id": career["id"],
                    "en": career["en"],
                    "ur": career["ur"],
                    "category": category,
                    "category_label": CATEGORY_LABELS[category],
                    "education": career["education"],
                    "skills": career["skills"],
                    "match": match,
                })
                break  # one leading career per category

        return results


# ===========================================================================
# 5. Thin session helpers used by the Flask layer (keeps app.py logic-free).
#    SESSIONS is an in-memory HashMap { user_id : CareerOracle } holding each
#    user's live assessment between HTTP requests.
# ===========================================================================
SESSIONS = {}


def start_assessment(uid):
    """Create a fresh live session for the user and return the first question."""
    if get_user(uid) is None:
        return {"error": "user_not_found"}
    oracle = CareerOracle(uid)
    SESSIONS[uid] = oracle
    return {"type": "question", "question": oracle.get_current_question()}


def submit_answer(uid, option_index):
    """
    Record an answer. While questions remain in the level, return the next one.
    When a level finishes, return a preview of the top-3 careers so the UI can
    ask 'Are you satisfied with this direction?'.
    """
    oracle = SESSIONS.get(uid)
    if oracle is None:
        return {"error": "no_active_session"}
    has_more = oracle.answer(int(option_index))
    if has_more:
        return {"type": "question", "question": oracle.get_current_question()}
    return {
        "type": "level_complete",
        "level": oracle.level,
        "is_final": oracle.is_final(),
        "preview": oracle.get_results(),
    }


def confirm_direction(uid, satisfied):
    """
    Handle the satisfaction gate after a level.
      - satisfied (or level 3 finished) -> save results, return the dashboard.
      - not satisfied                    -> advance a level, return next question.
    """
    oracle = SESSIONS.get(uid)
    if oracle is None:
        return {"error": "no_active_session"}

    if satisfied or oracle.is_final():
        results = oracle.get_results()
        save_results_for_user(uid, results, oracle.level)
        return {"type": "dashboard", "results": results, "level_reached": oracle.level}

    oracle.advance_level()
    return {"type": "question", "question": oracle.get_current_question()}


def get_dashboard(uid):
    """Fetch a user's profile, latest results, and full history for the dashboard."""
    user = get_user(uid)
    if user is None:
        return {"error": "user_not_found"}
    return {
        "type": "dashboard",
        "profile": _public_user(user),
        "results": user.get("results"),
        "history": user.get("results_history", []),
        "level_reached": user.get("level_reached", 0),
        "has_results": user.get("results") is not None,
    }
