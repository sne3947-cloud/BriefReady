import re


# =====================================================
# BRIEFREADY ROUND 3 — INTELLIGENT ANALYSIS ENGINE
# =====================================================

def matches(text, pattern):
    return bool(re.search(pattern, text, re.IGNORECASE))


# =====================================================
# 1. FEATURE DETECTION
# =====================================================

FEATURE_RULES = {
    "Authentication": (
        r"\b(?:login|log in|sign up|signup|"
        r"registration|user accounts?)\b"
    ),

    "Online payments": (
        r"\b(?:online payments?|payment gateway|"
        r"pay online|payment processing)\b"
    ),

    "Shopping cart": (
        r"\b(?:shopping cart|add to cart|"
        r"add.{0,40}to (?:the )?cart|checkout)\b"
    ),

    "Order tracking": (
        r"\b(?:order tracking|track.{0,30}orders?|"
        r"delivery tracking|order status)\b"
    ),

    "Contact form": (
        r"\b(?:contact|enquiry|inquiry)\s+form\b"
    ),

    "Booking system": (
        r"\b(?:booking system|online booking|"
        r"book.{0,30}appointments?|"
        r"schedule.{0,30}appointments?)\b"
    ),

    "Admin dashboard": (
        r"\b(?:admin panel|admin dashboard|"
        r"administration panel)\b"
    ),

    "Search functionality": (
        r"\b(?:search bar|search functionality|"
        r"search feature|search products?)\b"
    ),

    "Notifications": (
        r"\b(?:notifications?|push notifications?|"
        r"email alerts?|sms alerts?)\b"
    ),

    "Reports": (
        r"\b(?:reports?|analytics dashboard|"
        r"report generation)\b"
    ),

    "File upload": (
        r"\b(?:file uploads?|upload files?|"
        r"upload documents?|document uploads?)\b"
    ),

    "Offline access": (
        r"\b(?:offline access|offline mode|"
        r"work offline|works offline|"
        r"without internet)\b"
    ),

    "Product catalogue": (
        r"\b(?:product catalogue|product catalog|"
        r"browse products?|browse clothes|"
        r"product listings?)\b"
    ),

    "Restaurant browsing": (
        r"\b(?:browse restaurants?|"
        r"restaurant listings?)\b"
    ),

    "Responsive layout": (
        r"\b(?:responsive|mobile friendly|"
        r"mobile-friendly|work on mobile|"
        r"works on mobile)\b"
    )
}


# =====================================================
# 2. SENTENCE AND CONTEXT ANALYSIS
# =====================================================

def split_clauses(text):

    return [
        part.strip()
        for part in re.split(
            r"(?<=[.!?;])\s+|\n+|"
            r"\bbut\b|\bhowever\b",
            text,
            flags=re.IGNORECASE
        )
        if part.strip()
    ]


def is_negative_context(clause, pattern):

    negative_patterns = [
        rf"\b(?:no|without)\s+(?:any\s+)?(?:{pattern})",

        rf"\b(?:do not|does not|don't|doesn't|"
        rf"must not|should not|cannot|can't|"
        rf"not)\b.{{0,45}}(?:{pattern})",

        rf"(?:{pattern}).{{0,20}}"
        rf"\b(?:not required|not needed|"
        rf"not allowed|disabled)\b"
    ]

    return any(
        matches(clause, item)
        for item in negative_patterns
    )


def is_uncertain_context(clause):

    return matches(
        clause,
        r"\b(?:maybe|might|possibly|"
        r"not sure|optional|if possible|"
        r"considering|could include)\b"
    )


def detect_features(text):

    requested = []
    excluded = []
    uncertain = []

    clauses = split_clauses(text)

    for feature, pattern in FEATURE_RULES.items():

        for clause in clauses:

            if not matches(clause, pattern):
                continue

            if is_negative_context(clause, pattern):

                if feature not in excluded:
                    excluded.append(feature)

            elif is_uncertain_context(clause):

                if feature not in uncertain:
                    uncertain.append(feature)

            else:

                if feature not in requested:
                    requested.append(feature)

    return {
        "requested": requested,
        "excluded": excluded,
        "uncertain": uncertain
    }


# =====================================================
# 3. CONTRADICTION DETECTION
# =====================================================

def detect_contradictions(text, features):

    contradictions = []

    for feature in features["requested"]:

        if feature in features["excluded"]:

            contradictions.append({
                "area": feature,
                "description": (
                    f"{feature} appears to be both "
                    "requested and excluded."
                ),
                "question": (
                    f"Should {feature.lower()} "
                    "be included or excluded?"
                )
            })

    offline_only = matches(
        text,
        r"\b(?:completely offline|fully offline|"
        r"offline only|never use internet|"
        r"must work without internet)\b"
    )

    if (
        offline_only
        and "Online payments" in features["requested"]
    ):

        contradictions.append({
            "area": "Offline access and payments",

            "description": (
                "The request specifies offline operation "
                "alongside online payments. These may "
                "require different connectivity conditions."
            ),

            "question": (
                "Should internet access be permitted "
                "when processing online payments?"
            )
        })

    return contradictions


# =====================================================
# 4. QUESTION CLASSIFICATION
# =====================================================

def classify_question(question):

    question = question.lower()

    rules = [
        (
            "timeline",
            r"deadline|completion date|launch date|"
            r"delivery date|launch target|delivery target"
        ),

        (
            "budget",
            r"budget|price range|maximum available amount"
        ),

        (
            "audience",
            r"target audience|main customers|"
            r"main users|customer groups"
        ),

        (
            "platform",
            r"which platform|operating system|"
            r"android or ios"
        ),

        (
            "design",
            r"visual style|colours|colors|"
            r"typography|design preferences"
        ),

        (
            "security",
            r"security requirements|data protection"
        ),

        (
            "performance",
            r"loading speed|response time|performance"
        )
    ]

    for category, pattern in rules:

        if matches(question, pattern):
            return category

    return None


def remove_duplicate_questions(questions):

    unique = []
    seen_text = set()
    seen_categories = set()

    for question in questions:

        question = question.strip()

        if not question:
            continue

        normalized = re.sub(
            r"[^\w\s]",
            "",
            question.lower()
        )

        normalized = " ".join(normalized.split())

        category = classify_question(question)

        if normalized in seen_text:
            continue

        if category and category in seen_categories:
            continue

        seen_text.add(normalized)

        if category:
            seen_categories.add(category)

        unique.append(question)

    return unique


# =====================================================
# 5. PROJECT PLATFORM DETECTION
# =====================================================

def detect_platform(text):

    platforms = []

    if matches(text, r"\bandroid\b"):
        platforms.append("Android")

    if matches(text, r"\bios\b|\biphone\b|\bipad\b"):
        platforms.append("iOS")

    if matches(
        text,
        r"\bwebsite\b|\bweb application\b|"
        r"\bweb app\b|\bonline store\b"
    ):
        platforms.append("Web")

    if matches(
        text,
        r"\bdesktop application\b|"
        r"\bdesktop app\b|\bwindows application\b"
    ):
        platforms.append("Desktop")

    return platforms


# =====================================================
# 6. REQUIREMENT READINESS
# =====================================================

def build_readiness(questions, answers=None):

    answers = answers or {}

    total = len(questions)
    resolved = 0
    decisions = []

    for question in questions:

        question_id = question["id"]

        answer_data = answers.get(question_id, {})

        if not isinstance(answer_data, dict):
            answer_data = {}

        answer = str(
            answer_data.get("answer", "")
        ).strip()

        confirmed = (
            answer_data.get("confirmed") is True
        )

        is_resolved = bool(answer and confirmed)

        if is_resolved:
            resolved += 1

        decisions.append({
            "id": question_id,
            "area": question["area"],
            "question": question["question"],
            "answer": answer,
            "resolved": is_resolved
        })

    pending = total - resolved

    score = (
        round((resolved / total) * 100)
        if total
        else 100
    )

    if pending == 0:

        status = "All tracked decisions resolved"

    elif score >= 75:

        status = "Almost ready"

    elif score >= 40:

        status = "Further clarification required"

    else:

        status = "Requirements incomplete"

    return {
        "score": score,
        "total": total,
        "resolved": resolved,
        "pending": pending,
        "status": status,
        "decisions": decisions
    }


# =====================================================
# 7. STRUCTURED CLARIFICATION QUESTIONS
# =====================================================

def build_clarifications(missing, questions):

    structured = []

    questions = remove_duplicate_questions(questions)

    for index, question in enumerate(questions, start=1):

        area = "Additional clarification"

        for item in missing:

            if item["question"] == question:

                area = item["area"]
                break

        structured.append({
            "id": f"question_{index}",
            "area": area,
            "question": question,
            "answer": "",
            "confirmed": False
        })

    return structured


# =====================================================
# 8. ROUND 3 ANALYSIS ENHANCEMENT
# =====================================================

def enhance_analysis(data):

    original = data["original"]

    features = detect_features(original)

    contradictions = detect_contradictions(
        original,
        features
    )

    platforms = detect_platform(original)

    missing = list(data.get("missing", []))

    questions = list(data.get("questions", []))

    # Remove unnecessary additional-feature questions.

    removed_questions = {
        item["question"]
        for item in missing
        if item["area"] == "Additional app features"
    }

    missing = [
        item for item in missing
        if item["area"] != "Additional app features"
    ]

    questions = [
        question for question in questions
        if question not in removed_questions
    ]

    # Ask about platform when an app is requested
    # without specifying its platform.

    if (
        matches(original, r"\bapp\b|\bapplication\b")
        and not platforms
    ):

        question = (
            "Which platform should the application "
            "support: Android, iOS, web or desktop?"
        )

        missing.append({
            "area": "Project platform",
            "question": question
        })

        questions.append(question)

    # Clarify uncertain features.

    for feature in features["uncertain"]:

        question = (
            f"Should {feature.lower()} be included "
            "in the final project scope?"
        )

        missing.append({
            "area": feature,
            "question": question
        })

        questions.append(question)

    # Add contradiction resolution questions.

    for conflict in contradictions:

        missing.append({
            "area": conflict["area"],
            "question": conflict["question"]
        })

        questions.append(conflict["question"])

    questions = remove_duplicate_questions(questions)

    clarifications = build_clarifications(
        missing,
        questions
    )

    readiness = build_readiness(clarifications)

    data.update({
        "missing": missing,
        "questions": questions,
        "features": features,
        "platforms": platforms,
        "contradictions": contradictions,
        "clarifications": clarifications,
        "readiness": readiness,
        "analysis_version": "3.0"
    })

    return data
