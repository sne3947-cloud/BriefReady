
const requestInput = document.getElementById("projectRequest");
const charCount = document.getElementById("charCount");
const analyzeButton = document.getElementById("analyzeBtn");
const finalEditor = document.getElementById("finalBrief");

let latestResult = null;
let clarifications = [];
let deliverables = [];
let editorDirty = false;

// CHARACTER COUNTER

requestInput.addEventListener("input", () => {
    charCount.textContent =
        `${requestInput.value.length.toLocaleString()} / 10,000 characters`;
});

finalEditor.addEventListener("input", () => {
    editorDirty = true;

    document.getElementById("editorNotice").textContent =
        "Manual edits are preserved. Regenerate the brief to include newer workspace changes.";
});

// SAFE ELEMENT CREATION

function createElement(tag, className, text) {
    const element = document.createElement(tag);

    if (className) {
        element.className = className;
    }

    if (text !== undefined) {
        element.textContent = text;
    }

    return element;
}

// STANDARD LISTS

function addListItems(elementId, items, emptyMessage) {

    const list = document.getElementById(elementId);
    list.replaceChildren();

    if (!Array.isArray(items) || !items.length) {
        list.appendChild(
            createElement("li", "", emptyMessage)
        );
        return;
    }

    items.forEach(text => {
        list.appendChild(createElement("li", "", text));
    });
}

// FEATURE TAGS

function showFeatureTags(elementId, items) {

    const container = document.getElementById(elementId);
    container.replaceChildren();

    if (!Array.isArray(items) || !items.length) {

        container.appendChild(
            createElement("span", "muted-text", "None detected")
        );

        return;
    }

    items.forEach(item => {
        container.appendChild(
            createElement("span", "feature-chip", item)
        );
    });
}

// MISSING DECISIONS

function showMissingItems(items) {

    const container = document.getElementById("missingList");
    container.replaceChildren();

    const pending = items.filter(item => {

        const clarification = clarifications.find(
            q => q.question === item.question
        );

        return !clarification ||
            !(clarification.confirmed && clarification.answer.trim());
    });

    if (!pending.length) {

        container.appendChild(
            createElement("p", "muted-text",
                "No outstanding missing decisions detected.")
        );

        return;
    }

    pending.forEach(item => {

        const wrapper = createElement("div", "missing-item");

        wrapper.append(
            createElement("strong", "", item.area),
            createElement("span", "", item.question)
        );

        container.appendChild(wrapper);
    });
}

// CONTRADICTIONS

function showContradictions(items) {

    const container = document.getElementById("contradictionList");
    container.replaceChildren();

    if (!items.length) {

        container.appendChild(
            createElement("p", "muted-text",
                "No potential conflicts detected by the current rules.")
        );

        return;
    }

    items.forEach(item => {

        const card = createElement("div", "conflict-item");

        const decision = clarifications.find(
            q => q.question === item.question
        );

        const resolved = decision &&
            decision.confirmed &&
            decision.answer.trim();

        card.append(
            createElement("strong", "", item.area),
            createElement("p", "", item.description),
            createElement(
                "span",
                resolved ? "resolved-label" : "pending-label",
                resolved
                    ? "Client decision recorded"
                    : "Requires clarification"
            )
        );

        if (resolved) {
            card.appendChild(
                createElement("p", "", decision.answer)
            );
        }

        container.appendChild(card);
    });
}

// EDITABLE DELIVERABLES

function showDeliverables() {

    const container = document.getElementById("deliverablesList");
    container.replaceChildren();

    if (!deliverables.length) {
        container.appendChild(
            createElement("p", "muted-text", "No deliverables added.")
        );
    }

    deliverables.forEach((item, index) => {

        const row = createElement("div", "deliverable-row");

        const checkbox = document.createElement("input");
        checkbox.type = "checkbox";
        checkbox.checked = item.checked;
        checkbox.setAttribute("aria-label", "Mark deliverable reviewed");

        checkbox.addEventListener("change", () => {
            item.checked = checkbox.checked;
            updateBrief();
        });

        const input = createElement("input", "deliverable-input");
        input.value = item.text;
        input.maxLength = 300;
        input.setAttribute("aria-label", "Edit deliverable");

        input.addEventListener("input", () => {
            item.text = input.value;
            item.checked = false;
            checkbox.checked = false;
            updateBrief();
        });

        const remove = createElement(
            "button", "remove-button", "×"
        );

        remove.type = "button";
        remove.setAttribute("aria-label", "Remove deliverable");

        remove.addEventListener("click", () => {
            deliverables.splice(index, 1);
            showDeliverables();
            updateBrief();
        });

        row.append(checkbox, input, remove);
        container.appendChild(row);
    });
}

function addDeliverable() {

    const input = document.getElementById("newDeliverable");
    const value = input.value.trim();

    if (!value) {
        input.focus();
        return;
    }

    if (deliverables.some(
        item => item.text.toLowerCase() === value.toLowerCase()
    )) {
        input.focus();
        return;
    }

    deliverables.push({
        text: value,
        checked: false
    });

    input.value = "";

    showDeliverables();
    updateBrief();
}

// INTERACTIVE CLARIFICATION

function showQuestions() {

    const container = document.getElementById("questionsList");
    container.replaceChildren();

    if (!clarifications.length) {

        container.appendChild(
            createElement("p", "muted-text",
                "No outstanding clarification questions generated.")
        );

        return;
    }

    clarifications.forEach((item, index) => {

        const card = createElement("article", "clarification-card");

        const header = createElement("div", "clarification-header");

        const title = createElement(
            "strong",
            "",
            `${index + 1}. ${item.area}`
        );

        const status = createElement(
            "span",
            "pending-label",
            "Pending"
        );

        header.append(title, status);

        const question = createElement(
            "p", "clarification-question", item.question
        );

        const answer = createElement("textarea", "answer-input");

        answer.placeholder = "Enter the client's confirmed answer...";
        answer.maxLength = 2000;
        answer.value = item.answer || "";
        answer.setAttribute("aria-label", item.question);

        const label = createElement("label", "confirm-answer");

        const checkbox = document.createElement("input");
        checkbox.type = "checkbox";
        checkbox.checked = item.confirmed === true;
        checkbox.disabled = !answer.value.trim();

        label.append(
            checkbox,
            createElement("span", "", "Confirm client answer")
        );

        function updateStatus() {

            const resolved =
                item.confirmed && item.answer.trim();

            status.textContent = resolved
                ? "Resolved"
                : "Pending";

            status.className = resolved
                ? "resolved-label"
                : "pending-label";
        }

        answer.addEventListener("input", () => {

            item.answer = answer.value;
            item.confirmed = false;

            checkbox.checked = false;
            checkbox.disabled = !answer.value.trim();

            updateStatus();
            refreshWorkspace();
        });

        checkbox.addEventListener("change", () => {

            item.confirmed =
                checkbox.checked && Boolean(item.answer.trim());

            updateStatus();
            refreshWorkspace();
        });

        card.append(header, question, answer, label);

        container.appendChild(card);

        updateStatus();
    });
}

// LIVE READINESS ASSESSMENT

function calculateReadiness() {

    const total = clarifications.length;

    const resolved = clarifications.filter(
        item => item.confirmed && item.answer.trim()
    ).length;

    const pending = total - resolved;

    const score = total
        ? Math.round(resolved / total * 100)
        : 100;

    let status;

    if (!total) {
        status = "No outstanding decisions detected";
    } else if (pending === 0) {
        status = "All tracked decisions resolved";
    } else if (score >= 75) {
        status = "Almost ready";
    } else if (score >= 40) {
        status = "Further clarification required";
    } else {
        status = "Requirements incomplete";
    }

    return {total, resolved, pending, score, status};
}

function updateReadiness() {

    const readiness = calculateReadiness();

    document.getElementById("readinessScore").textContent =
        `${readiness.score}%`;

    document.getElementById("readinessStatus").textContent =
        readiness.status;

    document.getElementById("totalDecisions").textContent =
        readiness.total;

    document.getElementById("resolvedDecisions").textContent =
        readiness.resolved;

    document.getElementById("pendingDecisions").textContent =
        readiness.pending;

    document.getElementById("readinessProgress").style.width =
        `${readiness.score}%`;

    document.getElementById("readinessRing").style.setProperty(
        "--progress",
        `${readiness.score}%`
    );

    const container = document.getElementById("readinessList");
    container.replaceChildren();

    clarifications.forEach(item => {

        const resolved = item.confirmed && item.answer.trim();

        const row = createElement("div", "readiness-row");

        row.append(
            createElement("span", "", item.area),
            createElement(
                "span",
                resolved ? "resolved-label" : "pending-label",
                resolved ? "Resolved" : "Pending"
            )
        );

        container.appendChild(row);
    });
}

// FINAL BRIEF GENERATION

function createFinalBrief() {

    if (!latestResult) {
        return "";
    }

    const data = latestResult;
    const readiness = calculateReadiness();

    const bulletList = items => items.length
        ? items.map(item => "- " + item).join("\n")
        : "- None detected.";

    const confirmedAnswers = clarifications.filter(
        item => item.confirmed && item.answer.trim()
    );

    const pendingQuestions = clarifications.filter(
        item => !(item.confirmed && item.answer.trim())
    );

    const answers = confirmedAnswers.length
        ? confirmedAnswers.map(item =>
            `- ${item.area}\n  Question: ${item.question}\n  Answer: ${item.answer}`
        ).join("\n\n")
        : "- No client answers confirmed yet.";

    const pending = pendingQuestions.length
        ? pendingQuestions.map(item =>
            `- ${item.area}: ${item.question}`
        ).join("\n")
        : "- All tracked clarification questions resolved.";

    const checklist = deliverables
        .filter(item => item.text.trim())
        .map(item =>
            `- [${item.checked ? "x" : " "}] ${item.text}`
        ).join("\n") || "- No deliverables added.";

    const conflicts = data.contradictions.length
        ? data.contradictions.map(item => {

            const decision = confirmedAnswers.find(
                q => q.question === item.question
            );

            return `- ${item.description}\n  ${
                decision
                    ? "Client decision: " + decision.answer
                    : "Resolution pending"
            }`;

        }).join("\n")
        : "- No potential conflicts detected.";

    return `BRIEFREADY 3.0 — PROJECT BRIEF

1. ORIGINAL CLIENT REQUEST
${data.original}

2. EXPLICIT CLIENT STATEMENTS
${bulletList(data.confirmed)}

3. INITIALLY DETECTED VAGUE WORDING
${bulletList(data.unclear)}

4. DETECTED PLATFORMS
${bulletList(data.platforms)}

5. DETECTED FEATURES

Requested:
${bulletList(data.features.requested)}

Excluded:
${bulletList(data.features.excluded)}

Uncertain:
${bulletList(data.features.uncertain)}

6. POTENTIAL REQUIREMENT CONFLICTS
${conflicts}

7. CONFIRMED CLIENT ANSWERS
${answers}

8. OUTSTANDING DECISIONS
${pending}

9. PROPOSED DELIVERABLES CHECKLIST
${checklist}

10. PROJECT READINESS ASSESSMENT

Decision resolution: ${readiness.score}%
Tracked decisions: ${readiness.total}
Resolved: ${readiness.resolved}
Pending: ${readiness.pending}
Status: ${readiness.status}

IMPORTANT:
Detected requirements and proposed deliverables require human review.
Confirmed client answers clarify or supersede earlier ambiguous statements.
A 100% score means all tracked questions have been resolved.
It does not guarantee technical feasibility or complete project scope.`;
}

function updateBrief() {

    if (!editorDirty) {

        finalEditor.value = createFinalBrief();

        document.getElementById("editorNotice").textContent =
            "Automatically updated from your workspace.";

    } else {

        document.getElementById("editorNotice").textContent =
            "Workspace changed. Your manual edits are preserved. Regenerate to include the latest changes.";
    }
}

function regenerateBrief() {

    if (!latestResult) {
        return;
    }

    if (editorDirty && !window.confirm(
        "Regenerating will replace your manual edits. Continue?"
    )) {
        return;
    }

    editorDirty = false;
    updateBrief();
}

function refreshWorkspace() {

    if (!latestResult) {
        return;
    }

    updateReadiness();
    showMissingItems(latestResult.missing);
    showContradictions(latestResult.contradictions);
    updateBrief();
}

// MAIN ANALYSIS

async function analyseRequest() {

    const original = requestInput.value.trim();
    const error = document.getElementById("errorMessage");
    const results = document.getElementById("results");

    error.textContent = "";

    if (!original) {

        error.textContent = "Please enter a client project request.";
        requestInput.focus();
        return;
    }

    if (original.length > 10000) {

        error.textContent = "Maximum 10,000 characters allowed.";
        return;
    }

    if (latestResult && !window.confirm(
        "Starting a new analysis will replace the current workspace. Continue?"
    )) {
        return;
    }

    analyzeButton.disabled = true;
    analyzeButton.textContent = "Analysing requirements...";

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

        const data = await response.json();

        if (!response.ok) {

            throw new Error(
                data.error || "Unable to analyse request."
            );
        }

        const requiredArrays = [
            "confirmed",
            "unclear",
            "missing",
            "deliverables",
            "questions",
            "clarifications",
            "platforms",
            "contradictions"
        ];

        for (const key of requiredArrays) {

            if (!Array.isArray(data[key])) {

                throw new Error(
                    "Incomplete Round 3 analysis response: " + key
                );
            }
        }

        if (!data.features ||
            !Array.isArray(data.features.requested) ||
            !Array.isArray(data.features.excluded) ||
            !Array.isArray(data.features.uncertain)) {

            throw new Error("Feature analysis is unavailable.");
        }

        latestResult = data;

        clarifications = data.clarifications.map(item => ({
            ...item,
            answer: "",
            confirmed: false
        }));

        deliverables = data.deliverables.map(text => ({
            text,
            checked: false
        }));

        editorDirty = false;

        addListItems(
            "confirmedList",
            data.confirmed,
            "No explicit statements identified."
        );

        addListItems(
            "unclearList",
            data.unclear,
            "No vague wording detected."
        );

        showFeatureTags("platformList", data.platforms);

        showFeatureTags(
            "requestedFeatures",
            data.features.requested
        );

        showFeatureTags(
            "excludedFeatures",
            data.features.excluded
        );

        showFeatureTags(
            "uncertainFeatures",
            data.features.uncertain
        );

        document.getElementById("originalText").textContent =
            data.original;

        document.getElementById("copyMessage").textContent = "";

        showDeliverables();
        showQuestions();
        refreshWorkspace();

        results.classList.remove("hidden");

        results.scrollIntoView({
            behavior: "smooth",
            block: "start"
        });

    } catch (err) {

        error.textContent =
            err.message || "Unable to analyse the request.";

    } finally {

        analyzeButton.disabled = false;

        analyzeButton.innerHTML =
            'Analyse request <span>→</span>';
    }
}

// COPY FINAL BRIEF

async function copyBrief() {

    const message = document.getElementById("copyMessage");

    if (!finalEditor.value.trim()) {

        message.textContent = "Please analyse a request first.";
        return;
    }

    if (editorDirty && !window.confirm(
        "Copy the manually edited brief as displayed?"
    )) {
        return;
    }

    try {

        if (navigator.clipboard && window.isSecureContext) {

            await navigator.clipboard.writeText(
                finalEditor.value
            );

        } else {

            finalEditor.focus();
            finalEditor.select();

            if (!document.execCommand("copy")) {
                throw new Error("Copy unavailable.");
            }
        }

        message.textContent = "Brief copied successfully!";

    } catch {

        finalEditor.focus();
        finalEditor.select();

        message.textContent =
            "Press Ctrl + C to copy the selected brief.";
    }
}
