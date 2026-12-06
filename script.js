
const requestInput = document.getElementById("projectRequest");
const charCount = document.getElementById("charCount");
const analyzeButton = document.getElementById("analyzeBtn");

let latestResult = null;

// Update character count.
requestInput.addEventListener("input", () => {
    charCount.textContent =
        `${requestInput.value.length.toLocaleString()} / 10,000 characters`;
});

// Safely display text inside a list.
function addListItems(elementId, items, emptyMessage) {
    const list = document.getElementById(elementId);
    list.replaceChildren();

    if (!Array.isArray(items) || items.length === 0) {
        const item = document.createElement("li");
        item.textContent = emptyMessage || "No information identified.";
        list.appendChild(item);
        return;
    }

    items.forEach(text => {
        const item = document.createElement("li");
        item.textContent = text;
        list.appendChild(item);
    });
}

// Generate the editable final project brief.
function createFinalBrief(data) {

    const confirmed = data.confirmed.length
        ? data.confirmed.map(item => "- " + item).join("\n")
        : "- No explicit details identified.";

    const unclear = data.unclear.length
        ? data.unclear.map(item => "- " + item).join("\n")
        : "- No vague wording detected by the current analysis.";

    const missing = data.missing.length
        ? data.missing.map(item =>
            `- ${item.area}: ${item.question}`
        ).join("\n")
        : "- No missing decision areas identified.";

    const deliverables = data.deliverables.length
        ? data.deliverables.map(item => "- [ ] " + item).join("\n")
        : "- Confirm the main project deliverable.";

    const questions = data.questions.length
        ? data.questions.map((item, index) =>
            `${index + 1}. ${item}`
        ).join("\n")
        : "- No additional questions generated.";

    return `BRIEFREADY — PROJECT BRIEF

1. ORIGINAL CLIENT REQUEST
${data.original}

2. CONFIRMED INFORMATION
These statements were explicitly provided by the client.
${confirmed}

3. NEEDS CLARIFICATION
These statements contain wording that requires further clarification.
${unclear}

4. MISSING DECISIONS
These are unanswered questions, not confirmed project requirements.
${missing}

5. DELIVERABLES CHECKLIST
${deliverables}

6. QUESTIONS FOR THE CLIENT
${questions}

IMPORTANT:
This is an initial analysis of the client's request.
All unclear wording and missing decisions should be confirmed with the client before development begins.`;
}

// Display missing decisions.
function showMissingItems(items) {
    const container = document.getElementById("missingList");
    container.replaceChildren();

    if (!Array.isArray(items) || items.length === 0) {
        const message = document.createElement("p");
        message.textContent = "No missing decision areas identified.";
        container.appendChild(message);
        return;
    }

    items.forEach(item => {
        const wrapper = document.createElement("div");
        wrapper.className = "missing-item";

        const heading = document.createElement("strong");
        heading.textContent = item.area;

        const description = document.createElement("span");
        description.textContent = item.question;

        wrapper.append(heading, description);
        container.appendChild(wrapper);
    });
}

// Display deliverables as interactive checkboxes.
function showDeliverables(items) {
    const container = document.getElementById("deliverablesList");
    container.replaceChildren();

    if (!Array.isArray(items) || items.length === 0) {
        const message = document.createElement("p");
        message.textContent = "No deliverables identified yet.";
        container.appendChild(message);
        return;
    }

    items.forEach(item => {
        const label = document.createElement("label");
        label.className = "check-item";

        const checkbox = document.createElement("input");
        checkbox.type = "checkbox";

        const text = document.createElement("span");
        text.textContent = item;

        label.append(checkbox, text);
        container.appendChild(label);
    });
}

// Display client clarification questions.
function showQuestions(items) {
    const container = document.getElementById("questionsList");
    container.replaceChildren();

    if (!Array.isArray(items) || items.length === 0) {
        const message = document.createElement("li");
        message.textContent = "No additional questions generated.";
        container.appendChild(message);
        return;
    }

    items.forEach(question => {
        const item = document.createElement("li");
        item.textContent = question;
        container.appendChild(item);
    });
}

// Main analysis function.
async function analyseRequest() {

    const original = requestInput.value.trim();
    const error = document.getElementById("errorMessage");
    const results = document.getElementById("results");
    const copyMessage = document.getElementById("copyMessage");

    error.textContent = "";
    copyMessage.textContent = "";

    if (!original) {
        error.textContent =
            "Please enter a client project request first.";
        requestInput.focus();
        return;
    }

    if (original.length > 10000) {
        error.textContent =
            "Your request is too long. Please keep it under 10,000 characters.";
        return;
    }

    analyzeButton.disabled = true;
    analyzeButton.textContent = "Analysing...";

    try {

        const response = await fetch("/analyze", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                request: original
            })
        });

        let data;

        try {
            data = await response.json();
        } catch {
            throw new Error("The server returned an invalid response.");
        }

        if (!response.ok) {
            throw new Error(
                data.error || "Unable to analyse the request."
            );
        }

        // Validate the essential response structure.
        const requiredArrays = [
            "confirmed",
            "unclear",
            "missing",
            "deliverables",
            "questions"
        ];

        for (const key of requiredArrays) {
            if (!Array.isArray(data[key])) {
                throw new Error(
                    "The analysis response is incomplete. Please try again."
                );
            }
        }

        latestResult = data;

        // Display all analysis sections.
        addListItems(
            "confirmedList",
            data.confirmed,
            "No confirmed information identified."
        );

        addListItems(
            "unclearList",
            data.unclear,
            "No vague wording detected."
        );

        showMissingItems(data.missing);
        showDeliverables(data.deliverables);
        showQuestions(data.questions);

        document.getElementById("originalText").textContent =
            data.original;

        document.getElementById("finalBrief").value =
            createFinalBrief(data);

        results.classList.remove("hidden");

        results.scrollIntoView({
            behavior: "smooth",
            block: "start"
        });

    } catch (err) {

        error.textContent =
            err.message ||
            "Unable to analyse the request. Please try again.";

    } finally {

        analyzeButton.disabled = false;
        analyzeButton.innerHTML =
            'Analyse request <span>→</span>';
    }
}

// Copy the final brief.
async function copyBrief() {

    const editor = document.getElementById("finalBrief");
    const message = document.getElementById("copyMessage");
    const text = editor.value;

    message.textContent = "";

    if (!text.trim()) {
        message.textContent =
            "Please analyse a request first.";
        return;
    }

    try {

        if (navigator.clipboard && window.isSecureContext) {
            await navigator.clipboard.writeText(text);
        } else {
            editor.focus();
            editor.select();

            const copied = document.execCommand("copy");

            if (!copied) {
                throw new Error("Copy failed.");
            }
        }

        message.textContent =
            "Brief copied successfully!";

    } catch (err) {

        editor.focus();
        editor.select();

        message.textContent =
            "Copy unavailable. Please press Ctrl + C to copy manually.";
    }
}
