
from flask import Flask, render_template, request, jsonify
import re
from analysis_engine import enhance_analysis
app = Flask(__name__)

# --------------------------------------------------
# 1. VAGUE TERMS
# --------------------------------------------------

VAGUE_PATTERNS = {
    "as soon as possible": [r"as soon as possible"],
    "soon": [r"(?<!as )soon"],
    "immediately": [r"immediately"],
    "user-friendly": [r"user[\s-]+friendly"],
    "high quality": [r"high[\s-]+quality"],
    "easy to use": [r"easy[\s-]+to[\s-]+use"],
    "modern": [r"modern"],
    "attractive": [r"attractive"],
    "beautiful": [r"beautiful"],
    "simple": [r"simple"],
    "fast": [r"fast"],
    "quick": [r"quick"],
    "affordable": [r"affordable"],
    "cheap": [r"cheap"],
    "professional": [r"professional"],
    "latest": [r"latest"],
    "best": [r"best"],
    "innovative": [r"innovative"],
    "responsive": [r"responsive"],
    "secure": [r"secure"],
    "powerful": [r"powerful"],
    "clean": [r"clean"],
}

DESIGN_VAGUE_TERMS = {
    "modern", "attractive", "beautiful",
    "professional", "clean"
}

USABILITY_VAGUE_TERMS = {
    "easy to use", "user-friendly", "simple"
}


# --------------------------------------------------
# 2. HELPER FUNCTIONS
# --------------------------------------------------

def has(text, pattern):
    return re.search(pattern, text, re.IGNORECASE) is not None


def add_unique(items, value):
    if value and value not in items:
        items.append(value)


def split_sentences(text):
    return [
        p.strip().strip('"“”')
        for p in re.split(r'(?<=[.!?])\s+', text.strip())
        if p.strip()
    ]


def normalise_for_matching(text):
    return re.sub(r"[-–—]", " ", text.lower())


def extract_confirmed(sentences):
    return list(dict.fromkeys(sentences))


def detect_vague_terms(text):
    found = set()

    for label, patterns in VAGUE_PATTERNS.items():
        for pattern in patterns:
            if has(text, rf"(?<!\w){pattern}(?!\w)"):
                found.add(label)
                break

    return found


# --------------------------------------------------
# 3. PROJECT-SPECIFIC DELIVERABLES
# --------------------------------------------------

def build_deliverables(
    project_label,
    text,
    is_website,
    is_mobile_app,
    is_clothing,
    is_food,
    is_repair
):
    is_android = bool(re.search(r"\bandroid\b", text, re.IGNORECASE))
    is_ios = bool(re.search(r"\bios\b|iphone|ipad", text, re.IGNORECASE))
    deliverables = []

    # Website deliverables
    if is_website:

        deliverables.extend([
            "Plan the website structure and page navigation",
            "Create the homepage and agreed website pages",
            "Develop a responsive layout for desktop and mobile",
        ])

        if is_repair:
            deliverables.extend([
                "Create a computer repair services section",
                "Add business contact details and service locations",
                "Build the service enquiry contact form",
            ])

        elif is_clothing:
            deliverables.extend([
                "Create a clothing product catalogue",
                "Create product detail pages with photographs and information",
                "Implement the shopping cart and checkout",
            ])

            if has(text, r"\b(?:online payments?|payment gateway|pay online)\b"):
                deliverables.append(
                    "Integrate online payment functionality"
                )

        elif is_food:
            deliverables.extend([
                "Create restaurant listing and detail sections",
                "Display food menus and item information",
                "Implement food cart and ordering functionality",
            ])

            if has(text, r"\b(?:online payments?|payment gateway|pay online)\b"):
                deliverables.append(
                    "Integrate online payment functionality"
                )

            if has(text, r"\b(?:track|tracking)\b.{0,40}\borders?\b"):
                deliverables.append(
                    "Implement order tracking functionality"
                )

        else:
            deliverables.append(
                "Implement the website features agreed with the client"
            )

        if has(text, r"\b(?:contact|enquiry|inquiry)\s+form\b"):
            deliverables.append(
                "Test the contact and enquiry form"
            )

        deliverables.extend([
            "Test website navigation and functionality",
            "Prepare the website for launch",
        ])

    # Mobile application deliverables
    elif is_mobile_app:

        deliverables.extend([
            f"Set up the {project_label} project structure",
            "Plan the app screens and navigation",
            "Create the app interface and user experience",
        ])

        if is_food:
            deliverables.extend([
                "Create restaurant browsing and detail screens",
                "Display food menus and item information",
                "Implement the food cart and ordering process",
            ])

            if has(text, r"\b(?:online payments?|payment gateway|pay online)\b"):
                deliverables.append(
                    "Integrate online payment functionality"
                )

            if has(text, r"\b(?:track|tracking)\b.{0,40}\borders?\b"):
                deliverables.append(
                    "Implement order tracking functionality"
                )

        elif is_clothing:
            deliverables.extend([
                "Create clothing catalogue and product screens",
                "Implement product selection and shopping cart",
                "Develop the checkout process",
            ])

            if has(text, r"\b(?:online payments?|payment gateway|pay online)\b"):
                deliverables.append(
                    "Integrate online payment functionality"
                )

        else:
            deliverables.append(
                "Implement the app features agreed with the client"
            )

        
        deliverables.extend([
            "Test app functionality and navigation",
        ])

        if is_android:
            deliverables.append("Test the app on supported Android devices")
        elif is_ios:
            deliverables.append("Test the app on supported iOS devices")
        else:
            deliverables.append("Test the app on supported mobile devices")

        deliverables.append("Prepare the application for release")


    # Other project types
    else:
        deliverables.extend([
            "Confirm the main project scope and requirements",
            "Plan the project structure and workflow",
            "Develop the agreed project features",
            "Test the completed project",
            "Prepare the project for delivery",
        ])

    return list(dict.fromkeys(deliverables))


# --------------------------------------------------
# 4. MAIN PROJECT ANALYSIS
# --------------------------------------------------

def analyse_request(original):

    text = normalise_for_matching(original)
    sentences = split_sentences(original)

    found_vague = detect_vague_terms(text)
    unclear = sorted(found_vague)

    confirmed = extract_confirmed(sentences)

    # --------------------------------------------------
    # 5. IDENTIFY PROJECT TYPE
    # --------------------------------------------------

    is_android = has(
        text, r"\bandroid\s+(?:app|application)\b"
    )

    is_ios = has(
        text, r"\bios\s+(?:app|application)\b"
    )

    is_mobile_app = has(
        text,
        r"\b(?:android|ios|iphone|mobile)\s+(?:app|application)\b"
    )

    is_website = has(
        text,
        r"\bwebsite\b|\bweb site\b|\bonline store\b|"
        r"\be-commerce\b|\becommerce\b"
    )

    if is_android:
        project_label = "Android application"
    elif is_ios:
        project_label = "iOS application"
    elif is_mobile_app:
        project_label = "Mobile application"
    elif is_website:
        project_label = "Website"
    else:
        project_label = "Project"

    # --------------------------------------------------
    # 6. IDENTIFY BUSINESS TYPE
    # --------------------------------------------------

    is_clothing = has(
        text,
        r"\b(?:clothing|clothes|fashion|apparel|garments|"
        r"boutique|fashion store)\b"
    )

    is_food = has(
        text,
        r"\b(?:food delivery|restaurant|restaurants|"
        r"food ordering|food business|cafe|cafeteria)\b"
    )

    is_repair = has(
        text,
        r"\b(?:computer repair|computer service|"
        r"laptop repair|desktop repair|technical support|"
        r"computer maintenance|it support)\b"
    )

    # --------------------------------------------------
    # 7. TARGET AUDIENCE
    # --------------------------------------------------

    specific_audience = has(
        text,
        r"\b(?:target audience|target customers?|"
        r"designed for|intended for|targeting)\b|"
        r"\bfor\s+(?:students?|children|teenagers?|adults?|"
        r"parents?|men|women|boys|girls|athletes?|runners?|"
        r"photographers?|designers?|artists?|teachers?|"
        r"professionals?|patients?|job seekers?|families|"
        r"businesses|companies|developers?)\b"
    )

    # --------------------------------------------------
    # 8. DETECT FEATURES
    # --------------------------------------------------

    action_patterns = [
        r"\b(?:browse|view|see|show|display|explore|check)\s+"
        r".{0,60}\b(?:products?|services?|restaurants?|"
        r"menus?|food|clothes|items?|images?|photos?|"
        r"pictures?|details?|categories|collections|projects?)\b",

        r"\b(?:add|put)\s+.{0,50}\bto\s+(?:the\s+)?cart\b",
        r"\bshopping cart\b",
        r"\b(?:online shopping|online purchasing|checkout)\b",

        r"\b(?:online payments?|payment gateway|"
        r"payment processing|make payments?|pay online)\b",

        r"\btrack\s+(?:their\s+|the\s+)?"
        r"(?:orders?|deliveries|shipments?)\b",
        r"\b(?:order tracking|delivery tracking|"
        r"track orders|order status)\b",

        r"\b(?:contact|enquiry|inquiry)\s+form\b",
        r"\b(?:send|submit|make)\s+.{0,50}"
        r"(?:enquir(?:y|ies)|inquir(?:y|ies)|"
        r"messages?|contact requests?)\b",
        r"\b(?:contact details|phone number|email address|"
        r"business address|location details)\b",

        r"\b(?:book|schedule|reschedule|cancel)\s+"
        r".{0,35}\b(?:appointments?|services?|tables?|slots?)\b",
        r"\b(?:booking system|appointment booking|online booking)\b",

        r"\b(?:login|log in|sign up|registration|"
        r"admin panel|dashboard|user accounts?|profile|"
        r"wishlist|search|filter)\b",

        r"\b(?:customers?|users?|visitors?|clients?)\s+can\b",

        r"\b(?:work|works|support|supports)\s+on\s+mobile\b|"
        r"\bmobile[\s-]+friendly\b"
    ]

    features_found = any(
        has(text, pattern) for pattern in action_patterns
    )

    # --------------------------------------------------
    # 9. DETECT PAGES
    # --------------------------------------------------

    page_names = (
        r"\b(?:home(?:page)?|about(?: us)?|gallery|"
        r"contact(?: us)?|products?|services?|portfolio|"
        r"blog|faq|pricing|cart|checkout|login|"
        r"registration|profile|dashboard|wishlist|"
        r"returns?|shipping|size guide|testimonials?|"
        r"team|location|booking|menu|categories)\b"
    )

    pages_found = has(text, page_names)

    # --------------------------------------------------
    # 10. DESIGN PREFERENCES
    # --------------------------------------------------

    reference_match = re.search(
        r"\b(?:similar to|inspired by|like)\s+([\w’'-]+)",
        original,
        re.I
    )

    design_found = (
        has(
            text,
            r"\b(?:design|style|layout|theme|colou?rs?|"
            r"branding|visual appearance|modern|attractive|"
            r"beautiful|minimalist|professional|dark|light|"
            r"black|gold|beige|white|clean)\b"
        )
        or bool(reference_match)
    )

    colours_found = has(
        text,
        r"\b(?:colou?rs?|black|white|gold|silver|"
        r"blue|red|green|yellow|beige|brown|pink|"
        r"purple|orange|grey|gray|navy)\b"
    )

    # --------------------------------------------------
    # 11. TIMELINE
    # --------------------------------------------------

    preferred_deadline = has(
        text,
        r"\b(?:preferably|ideally|if possible)\s+"
        r"(?:within\s+)?\d+\s+(?:days?|weeks?|months?)\b"
    )

    firm_timeline = has(
        text,
        r"\b(?:within|in)\s+\d+\s+(?:days?|weeks?|months?)\b|"
        r"\bby\s+\d{1,2}(?:st|nd|rd|th)?\b|"
        r"\b(?:today|tomorrow|firm deadline|"
        r"deadline is|delivery date is)\b"
    )

    timeline_found = preferred_deadline or firm_timeline

    # --------------------------------------------------
    # 12. BUDGET
    # --------------------------------------------------

    approximate_budget = has(
        text,
        r"\b(?:around|about|approximately|approx\.?|roughly)\b"
    )

    budget_found = has(
        text,
        r"(?:₹|rs\.?|inr)\s*\d[\d,]*(?:\.\d+)?|"
        r"\b\d[\d,]*(?:\.\d+)?\s*(?:rupees|inr|rs\.?)\b|"
        r"\$\s*\d[\d,]*(?:\.\d+)?"
    )

    # --------------------------------------------------
    # 13. CONTENT AND MATERIALS
    # --------------------------------------------------

    photo_terms = (
        r"(?:images?|photos?|photographs?|pictures?)"
    )

    has_photos = has(text, rf"\b{photo_terms}\b")

    photo_provider_known = has(
        text,
        rf"\b(?:i|we|client|team|company)\s+"
        rf"(?:will|can|shall)\s+provide\b"
        rf".{{0,120}}\b{photo_terms}\b|"
        rf"\b{photo_terms}\b.{{0,60}}\bprovided\b"
    )

    menu_info = has(
        text,
        r"\b(?:menu|menu items?|food items?|dish names?|"
        r"food prices?|item prices?|restaurant menus?)\b"
    )

    product_details = has(
        text,
        r"\b(?:product details|product information|"
        r"product names|sizes|size chart|"
        r"clothing sizes|colours and sizes|"
        r"product variants|stock details)\b"
    )

    written_content = has(
        text,
        r"\b(?:website content|written content|text content|"
        r"product descriptions?|descriptions?|copywriting|"
        r"website text|menu descriptions?|service descriptions?)\b"
    )

    written_provider_known = has(
        text,
        r"\b(?:i|we|you|client|developer|team|company)\s+"
        r"(?:will|can|shall|need to|must|should)\s+"
        r"(?:provide|write|prepare|create)\b"
        r".{0,120}\b(?:content|text|descriptions?|menu|prices?)\b"
    )

    media_mentioned = has(
        text,
        r"\b(?:videos?|video clips|animations?|audio files?|music)\b"
    )

    media_provider_known = has(
        text,
        r"\b(?:i|we|client|team|company)\s+"
        r"(?:will|can|shall)\s+provide\b"
        r".{0,120}\b(?:videos?|video clips|animations?|"
        r"audio files?|music)\b"
    )

    # --------------------------------------------------
    # 14. BUILD MISSING DECISIONS
    # --------------------------------------------------

    missing = []

    if not specific_audience:
        missing.append({
            "area": "Target audience",
            "question": (
                "Who are the main customers or users of this "
                "project? Please describe the group you want "
                "to reach."
            )
        })

    if is_mobile_app:
        if not features_found:
            missing.append({
                "area": "App features",
                "question": (
                    "What should users be able to do in the app, "
                    "and which main functions are required?"
                )
            })
        else:
            missing.append({
                "area": "Additional app features",
                "question": (
                    "Are there any additional app features "
                    "beyond the functions already listed?"
                )
            })

    elif is_website:

        if not features_found:
            missing.append({
                "area": "Scope and features",
                "question": (
                    "What should visitors be able to do on the "
                    "website, and which main functions are required?"
                )
            })

        if not pages_found:
            missing.append({
                "area": "Website pages",
                "question": (
                    "Which pages should the website include? "
                    "For example, Home, About, Services, Products "
                    "or Contact."
                )
            })

    elif not features_found:
        missing.append({
            "area": "Scope and features",
            "question": (
                "What should users be able to do, and which "
                "main functions are required?"
            )
        })

    # --------------------------------------------------
    # 15. BUSINESS-SPECIFIC QUESTIONS
    # --------------------------------------------------

    if is_clothing:

        if not product_details:
            missing.append({
                "area": "Product information",
                "question": (
                    "Will the store include different clothing "
                    "sizes, colours and product variants? "
                    "Who will provide product names, prices "
                    "and stock information?"
                )
            })

        if not has(text, r"\b(?:size guide|size chart)\b"):
            missing.append({
                "area": "Clothing size guide",
                "question": (
                    "Should customers have a size guide to help "
                    "them choose the correct clothing size?"
                )
            })

    if is_food:

        if not menu_info:
            missing.append({
                "area": "Restaurant and menu information",
                "question": (
                    "Who will provide the restaurant menus, "
                    "food-item names, prices and menu descriptions?"
                )
            })

    if is_repair:

        if not has(
            text,
            r"\b(?:service area|areas served|locations served|"
            r"service locations|home service|on-site service)\b"
        ):
            missing.append({
                "area": "Service locations",
                "question": (
                    "Which locations do you serve? Do you offer "
                    "on-site repairs, in-store repairs or both?"
                )
            })

        if not has(
            text,
            r"\b(?:repair categories|repair types|"
            r"laptop repair|desktop repair|hardware repair|"
            r"software repair|virus removal|data recovery)\b"
        ):
            missing.append({
                "area": "Repair services",
                "question": (
                    "Which specific repair and maintenance "
                    "services should be listed on the website?"
                )
            })

    # --------------------------------------------------
    # 16. DESIGN CLARIFICATION
    # --------------------------------------------------

    if not design_found:

        missing.append({
            "area": "Design preferences",
            "question": (
                "What colours, branding, layout or visual "
                "references should the design follow?"
            )
        })

    elif (
        found_vague.intersection(DESIGN_VAGUE_TERMS)
        and not reference_match
    ):

        design_terms = sorted(
            found_vague.intersection(DESIGN_VAGUE_TERMS)
        )

        term_text = ", ".join(design_terms)

        if colours_found:
            design_question = (
                f"You described the design as '{term_text}' "
                "and specified the colours. What layout, "
                "typography, imagery and visual style would "
                "make the design match your expectations?"
            )
        else:
            design_question = (
                f"You described the design as '{term_text}'. "
                "What should this look like in practice? "
                "Please describe the preferred colours, layout "
                "and visual style, or share an example."
            )

        missing.append({
            "area": "Design clarification",
            "question": design_question
        })

    # --------------------------------------------------
    # 17. USABILITY CLARIFICATION
    # --------------------------------------------------

    if found_vague.intersection(USABILITY_VAGUE_TERMS):

        if is_food:
            usability_question = (
                "How should customers navigate the app and "
                "complete an order easily? For example, should "
                "the ordering and checkout steps be kept simple?"
            )

        elif is_clothing:
            usability_question = (
                "Which shopping tasks should be especially easy "
                "for customers, such as finding products, "
                "choosing sizes or completing checkout?"
            )

        elif is_mobile_app:
            usability_question = (
                "Which tasks should users be able to complete "
                "easily? Please describe the expected navigation "
                "and user experience."
            )

        elif is_website:
            usability_question = (
                "Which actions should visitors be able to "
                "complete easily? Please describe the expected "
                "navigation and user experience."
            )

        else:
            usability_question = (
                "What should users be able to do easily? "
                "Please describe the expected user experience."
            )

        missing.append({
            "area": "Usability clarification",
            "question": usability_question
        })

    # --------------------------------------------------
    # 18. TIMELINE CLARIFICATION
    # --------------------------------------------------

    if not timeline_found:
        missing.append({
            "area": "Timeline",
            "question": (
                "What is the expected launch or completion date?"
            )
        })

    elif preferred_deadline:
        missing.append({
            "area": "Deadline confirmation",
            "question": (
                "Is the stated launch target a firm deadline "
                "or a preferred target?"
            )
        })

    # --------------------------------------------------
    # 19. BUDGET CLARIFICATION
    # --------------------------------------------------

    if not budget_found:
        missing.append({
            "area": "Budget",
            "question": "What is the available project budget?"
        })

    elif approximate_budget:
        missing.append({
            "area": "Budget confirmation",
            "question": (
                "Is the stated budget an estimate or the "
                "maximum available amount?"
            )
        })

    # --------------------------------------------------
    # 20. CONTENT AND MATERIALS
    # --------------------------------------------------

    material_questions = []

    if not has_photos:
        material_questions.append(
            "Are photographs or images required, and who will provide them?"
        )

    elif not photo_provider_known:
        material_questions.append(
            "Who will provide the required photographs or images?"
        )

    if not is_food:

        if not written_content:
            material_questions.append(
                "Who will prepare the written content and descriptions?"
            )

        elif not written_provider_known:
            material_questions.append(
                "Who will provide the written content and descriptions?"
            )

    if media_mentioned and not media_provider_known:
        material_questions.append(
            "Who will provide the videos or other media?"
        )

    if material_questions:
        missing.append({
            "area": "Content and materials",
            "question": " ".join(material_questions)
        })

    # --------------------------------------------------
    # 21. PROJECT-SPECIFIC DELIVERABLES
    # --------------------------------------------------

    deliverables = build_deliverables(
        project_label,
        text,
        is_website,
        is_mobile_app,
        is_clothing,
        is_food,
        is_repair
    )

    # --------------------------------------------------
    
    # --------------------------------------------------
    # 22. GENERATE CLIENT QUESTIONS
    # --------------------------------------------------

    questions = []

    # Add questions generated from missing decisions
    for item in missing:
        add_unique(questions, item["question"])

    vague_question_map = {

        "as soon as possible":
            "What is the expected completion date?",

        "soon":
            "What is the expected completion date?",

        "immediately":
            "What is the expected completion date?",

        "quick":
            "Is the stated delivery target a firm deadline or a preferred target?",

        "fast":
            "What loading speed or response time do you expect?",

        "high quality":
            "What quality standards or examples should the project meet?",

        "affordable":
            "What is your expected price range?",

        "cheap":
            "What is your expected budget range?",

        "latest":
            "Which specific technologies, styles or features do you want?",

        "best":
            "Which criteria should be used to decide what is best?",

        "innovative":
            "What specific new or unique features do you expect?",

        "responsive":
            "Which screen sizes and devices must the design support?",

        "secure":
            "What security requirements should the project meet?",

        "powerful":
            "What specific capabilities or performance do you expect?"
    }

    for term in sorted(found_vague):

        if term in DESIGN_VAGUE_TERMS:
            continue

        if term in USABILITY_VAGUE_TERMS:
            continue

        question = vague_question_map.get(term)

        if question:
            # Avoid adding another timeline question
            # when the missing decisions already contain one.
            if term in {
                "as soon as possible",
                "soon",
                "immediately"
            } and not timeline_found:
                continue

            add_unique(questions, question)

        else:
            add_unique(
                questions,
                f"What specifically do you mean by '{term}'?"
            )


    # --------------------------------------------------
    # 23. RETURN RESULTS
    # --------------------------------------------------

    return {
        "original": original,
        "confirmed": confirmed,
        "unclear": unclear,
        "vague_terms": sorted(found_vague),
        "missing": missing,
        "deliverables": deliverables,
        "questions": questions
    }


# --------------------------------------------------
# 24. FLASK ROUTES
# --------------------------------------------------

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/analyze", methods=["POST"])
def analyze():

    data = request.get_json(silent=True) or {}
    original = data.get("request", "")

    if not isinstance(original, str) or not original.strip():
        return jsonify({
            "error": "Please enter a project request."
        }), 400

    if len(original) > 10000:
        return jsonify({
            "error": "Please keep the request under 10,000 characters."
        }), 400

    result = analyse_request(original.strip())
    return jsonify(enhance_analysis(result))


# --------------------------------------------------
# 25. RUN APPLICATION
# --------------------------------------------------

if __name__ == "__main__":
    app.run(debug=True)
