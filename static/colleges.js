
const form = document.getElementById("collegeFinderForm");
const resultsSection = document.getElementById("resultsSection");
const collegeGrid = document.getElementById("collegeGrid");
const detailsSection = document.getElementById("collegeDetails");
const errorMessage = document.getElementById("errorMessage");
const findButton = document.getElementById("findCollegesBtn");
const buttonText = document.getElementById("buttonText");

const scoreType = document.getElementById("scoreType");
const scoreInput = document.getElementById("score");
const scoreLabel = document.getElementById("scoreLabel");
const scoreHint = document.getElementById("scoreHint");

const OFFICIAL_PORTAL = "https://cetcell.mahacet.org/";

let currentColleges = [];

function escapeHTML(value) {
    return String(value ?? "").replace(/[&<>"']/g, character => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;"
    })[character]);
}

function updateScoreLabel() {
    if (scoreType.value === "entrance_percentile") {
        scoreLabel.textContent = "Entrance percentile";
        scoreHint.textContent =
            "Enter the entrance percentile from 0 to 100. Select this only if you have an entrance percentile.";
    } else {
        scoreLabel.textContent = "Board marks (%)";
        scoreHint.textContent =
            "Enter your board marks from 0 to 100. Course eligibility and entrance requirements may differ.";
    }
}

scoreType.addEventListener("change", updateScoreLabel);
updateScoreLabel();

function setError(message) {
    errorMessage.textContent = message;
    errorMessage.classList.remove("hidden");
}

function clearError() {
    errorMessage.textContent = "";
    errorMessage.classList.add("hidden");
}

function getGroupClass(group) {
    if (group === "Safer option") return "safer";
    if (group === "Target option") return "target";
    return "reach";
}

function renderCollegeCard(college, index) {
    const group = college.admission_group || "Target option";
    const estimateRange =
        college.estimate_range || "Not available from verified information";
    const estimateYear = college.estimate_year || "Not verified";
    const estimateBasis =
        college.estimate_basis || "No verified reference information supplied.";

    return `
        <article class="college-card">
            <div class="card-topline">
                <div>
                    <h3>${escapeHTML(college.name)}</h3>
                    <div class="college-location">
                        📍 ${escapeHTML(college.district)}
                    </div>
                </div>

                <span class="category-badge ${getGroupClass(group)}">
                    ${escapeHTML(group)}
                </span>
            </div>

            <p class="course-line">
                <strong>Suggested course:</strong><br>
                ${escapeHTML(college.course)}
            </p>

            <div class="estimate-box">
                <h4>Estimated score / cutoff range</h4>
                <div class="estimate-range">
                    ${escapeHTML(estimateRange)}
                </div>
                <span class="estimate-label">
                    AI estimate, not official
                </span>
                <p class="estimate-year">
                    Reference year: ${escapeHTML(estimateYear)}
                </p>
                <p class="estimate-basis">
                    ${escapeHTML(estimateBasis)}
                </p>
            </div>

            <p class="college-reason">
                ${escapeHTML(college.reason)}
            </p>

            <div class="card-actions">
                <button
                    type="button"
                    class="secondary-button"
                    data-details-index="${index}"
                >
                    View details
                </button>

                <a
                    class="portal-link"
                    href="${OFFICIAL_PORTAL}"
                    target="_blank"
                    rel="noopener noreferrer"
                >
                    Official admission portal ↗
                </a>
            </div>
        </article>
    `;
}

function renderResults(data) {
    currentColleges = Array.isArray(data.results) ? data.results : [];

    collegeGrid.innerHTML = "";

    if (currentColleges.length === 0) {
        collegeGrid.innerHTML = `
            <p>No suitable suggestions were returned.
            Try a different profile or district.</p>
        `;
    } else {
        collegeGrid.innerHTML = currentColleges
            .map((college, index) => renderCollegeCard(college, index))
            .join("");
    }

    document.getElementById("resultSummary").textContent =
        data.general_note ||
        "These are AI-generated suggestions. Verify every admission detail officially.";

    resultsSection.classList.remove("hidden");
    detailsSection.classList.add("hidden");

    resultsSection.scrollIntoView({
        behavior: "smooth",
        block: "start"
    });
}

function showDetails(index) {
    const college = currentColleges[index];

    if (!college) return;

    document.getElementById("detailName").textContent =
        college.name || "College name unavailable";

    document.getElementById("detailLocation").textContent =
        "📍 " + (college.district || "Location not verified");

    document.getElementById("detailCourse").textContent =
        college.course || "Course details not verified";

    document.getElementById("detailGroup").textContent =
        college.admission_group || "Guidance category unavailable";

    document.getElementById("detailRange").textContent =
        college.estimate_range || "Not available from verified information";

    document.getElementById("detailYear").textContent =
        "Reference year: " + (college.estimate_year || "Not verified");

    document.getElementById("detailBasis").textContent =
        college.estimate_basis || "No verified reference information supplied.";

    document.getElementById("detailReason").textContent =
        college.reason || "No explanation provided.";

    document.getElementById("detailVerification").textContent =
        college.verification_note ||
        "AI estimate, not official. Verify eligibility, cutoffs, courses and dates with the admission authority.";

    detailsSection.classList.remove("hidden");
    resultsSection.classList.add("hidden");

    detailsSection.scrollIntoView({
        behavior: "smooth",
        block: "start"
    });
}

collegeGrid.addEventListener("click", event => {
    const button = event.target.closest("[data-details-index]");

    if (!button) return;

    showDetails(Number(button.dataset.detailsIndex));
});

document.getElementById("backToResults").addEventListener("click", () => {
    detailsSection.classList.add("hidden");
    resultsSection.classList.remove("hidden");

    resultsSection.scrollIntoView({
        behavior: "smooth",
        block: "start"
    });
});

form.addEventListener("submit", async event => {
    event.preventDefault();
    clearError();

    const score = Number(scoreInput.value);

    if (!Number.isFinite(score) || score < 0 || score > 100) {
        setError("Enter a valid score between 0 and 100.");
        return;
    }

    const payload = {
        education_level: document.getElementById("educationLevel").value,
        stream: document.getElementById("stream").value,
        district: document.getElementById("district").value,
        score: score,
        score_type: scoreType.value,
        category: document.getElementById("category").value
    };

    if (!payload.district) {
        setError("Please select a preferred district or city.");
        return;
    }

    findButton.disabled = true;
    buttonText.textContent = "Generating suggestions...";

    try {
        const response = await fetch("/api/college-finder", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            credentials: "same-origin",
            body: JSON.stringify(payload)
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(
                data.detail || "Unable to generate college suggestions."
            );
        }

        renderResults(data);
    } catch (error) {
        setError(
            error.message ||
            "Something went wrong. Check your connection and try again."
        );
    } finally {
        findButton.disabled = false;
        buttonText.textContent = "Find My College Options";
    }
});
