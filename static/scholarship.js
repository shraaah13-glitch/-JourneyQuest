document.addEventListener("DOMContentLoaded", () => {
    const form = document.getElementById("scholarship-form");
    const resultsContainer = document.getElementById("scholarship-results");

    // Stop safely if the required HTML elements do not exist.
    if (!form || !resultsContainer) {
        console.error(
            "Missing #scholarship-form or #scholarship-results in scholarship.html"
        );
        return;
    }
    resultsContainer.innerHTML = `
    <p class="status-message">
        Complete your profile to explore matching scholarships.
    </p>
`;

    form.addEventListener("submit", async (event) => {
        event.preventDefault();

        const formData = new FormData(form);

        const state = String(formData.get("state") || "").trim();
        const educationLevel = String(
            formData.get("education_level") || ""
        ).trim();
        const incomeText = String(formData.get("income") ?? "").trim();
        const marksText = String(formData.get("marks") ?? "").trim();
        const category = String(
            formData.get("category") || "Prefer not to say"
        ).trim();
        const scholarshipType = String(
            formData.get("scholarship_type") || ""
        ).trim();

        // Validate required fields.
        if (
            !state ||
            !educationLevel ||
            incomeText === "" ||
            marksText === ""
        ) {
            showMessage("Please complete all required fields.", "error");
            return;
        }

        const income = Number(incomeText);
        const marks = Number(marksText);

        if (!Number.isFinite(income) || income < 0) {
            showMessage(
                "Please enter a valid, non-negative family income.",
                "error"
            );
            return;
        }

        if (!Number.isFinite(marks) || marks < 0 || marks > 100) {
            showMessage(
                "Marks must be a number between 0 and 100.",
                "error"
            );
            return;
        }

        // Prepare query parameters for the FastAPI endpoint.
        const params = new URLSearchParams({
            state: state,
            education_level: educationLevel,
            income: String(income),
            marks: String(marks),
            category: category,
            scholarship_type:
                scholarshipType === "All" ? "" : scholarshipType
        });

        const submitButton = form.querySelector(
            'button[type="submit"], input[type="submit"]'
        );

        if (submitButton) {
            submitButton.disabled = true;
        }

        resultsContainer.setAttribute("aria-live", "polite");
        showMessage("Searching for matching scholarships...", "info");

        try {
            const response = await fetch(
                `/api/scholarship-search?${params.toString()}`
            );

            if (!response.ok) {
                let errorMessage = `Request failed (${response.status}).`;

                try {
                    const errorData = await response.json();
                    if (errorData.detail) {
                        errorMessage = errorData.detail;
                    }
                } catch {
                    // Keep the default error message if the response is not JSON.
                }

                throw new Error(errorMessage);
            }

            const data = await response.json();
            const scholarships = Array.isArray(data.scholarships)
                ? data.scholarships
                : [];

            document.getElementById("eligible-count").textContent =
                data.count ?? scholarships.length;

            document.getElementById("potential-funding").textContent =
                Number(data.potential_funding ?? 0).toLocaleString("en-IN", {
                    style: "currency",
                    currency: "INR",
                    maximumFractionDigits: 0
                });

            document.getElementById("closing-soon").textContent =
                data.closing_soon ?? 0;

            displayScholarships(scholarships);

        } catch (error) {
            console.error("Scholarship search error:", error);

            showMessage(
                error.message ||
                    "Unable to load scholarships. Please try again.",
                "error"
            );
        } finally {
            if (submitButton) {
                submitButton.disabled = false;
            }
        }
    });

    // Display the returned scholarship cards.
    function displayScholarships(scholarships) {
        const countElement = document.getElementById("eligible-count");
        const fundingElement = document.getElementById("potential-funding");
        const closingElement = document.getElementById("closing-soon");

        if (scholarships.length === 0) {
            resultsContainer.innerHTML = `
                <div class="empty-results">
                    <h3>No matching scholarships found</h3>
                    <p>
                        No scholarships currently match your profile.
                        Once scholarship data is added to the database,
                        matching opportunities will appear here.
                    </p>
                </div>
            `;
            return;
        }

        resultsContainer.innerHTML = scholarships.map((scholarship) => {
            const name = escapeHTML(
                scholarship.name || "Unnamed scholarship"
            );

            const description = escapeHTML(
                scholarship.description ||
                    "No description available."
            );

            const education = escapeHTML(
                scholarship.education_level || "Not specified"
            );

            const deadline = escapeHTML(
                scholarship.deadline || "Not specified"
            );

            const amount = Number(scholarship.benefit_amount ?? 0);

            const score = Number(scholarship.recommendation_score ?? 0);

            // A benefit of 0 means the amount is unknown / varies.
            const amountText = Number.isFinite(amount) && amount > 0
                ? amount.toLocaleString("en-IN", {
                    style: "currency",
                    currency: "INR",
                    maximumFractionDigits: 0
                })
                : "Not specified";

            const website = getSafeWebsite(
                scholarship.official_website
            );

            return `
                <article class="scholarship-card">
                    <h3>${name}</h3>

                    <p><strong>Recommendation score:</strong> ${score}/100</p>

                    <p>${description}</p>

                    <p class="benefit-line">
                        <strong>Benefit:</strong>
                        ${amountText}
                    </p>

                    <p>
                        <strong>Education level:</strong>
                        ${education}
                    </p>

                    <p>
                        <strong>Application deadline:</strong>
                        ${deadline}
                    </p>

                    ${
                        website
                            ? `<a class="card-link"
                                  href="${website}"
                                  target="_blank"
                                  rel="noopener noreferrer">
                                  Visit official website
                               </a>`
                            : ""
                    }
                </article>
            `;
        }).join("");
    }

    // Show a simple status or error message.
    function showMessage(message, type) {
        const paragraph = document.createElement("p");
        paragraph.className =
            type === "error" ? "error-message" : "status-message";
        paragraph.textContent = message;

        resultsContainer.replaceChildren(paragraph);
    }

    // Escape database text before inserting it into HTML.
    function escapeHTML(value) {
        return String(value).replace(/[&<>"']/g, (character) => {
            const entities = {
                "&": "&amp;",
                "<": "&lt;",
                ">": "&gt;",
                '"': "&quot;",
                "'": "&#39;"
            };

            return entities[character];
        });
    }

    // Only allow HTTP and HTTPS links.
    function getSafeWebsite(value) {
        if (!value) {
            return "";
        }

        try {
            const url = new URL(value);

            if (url.protocol !== "http:" && url.protocol !== "https:") {
                return "";
            }

            return escapeHTML(url.href);
        } catch {
            return "";
        }
    }

    async function loadScholarshipInsights() {
        try {
            const response = await fetch("/api/scholarship-insights");

            if (!response.ok) {
                throw new Error("Unable to load scholarship insights.");
            }

            const data = await response.json();

            // Dark theme defaults for every chart.
            if (typeof Chart !== "undefined") {
                Chart.defaults.color = "#aab4d4";
                Chart.defaults.borderColor = "rgba(255, 255, 255, 0.08)";
            }

            const palette = [
                "#46b9ff",
                "#8b5cf6",
                "#3ddc97",
                "#f0a64a",
                "#ff6b9a",
                "#22d3ee"
            ];

            function createChart(canvasId, type, labels, values, label) {
                const canvas = document.getElementById(canvasId);

                if (!canvas || typeof Chart === "undefined") {
                    return;
                }

                // Prevent duplicate charts if this function runs again.
                if (Chart.getChart(canvas)) {
                    Chart.getChart(canvas).destroy();
                }

                // Show a friendly note when there is nothing to plot yet.
                if (!labels.length) {
                    const note = document.createElement("div");
                    note.className = "chart-placeholder";
                    note.textContent = "No data available yet.";
                    canvas.style.display = "none";
                    canvas.insertAdjacentElement("afterend", note);
                    return;
                }

                const dataset = {
                    label: label,
                    data: values
                };

                if (type === "doughnut") {
                    dataset.backgroundColor = labels.map(
                        (_, index) => palette[index % palette.length]
                    );
                    dataset.borderColor = "#111830";
                    dataset.borderWidth = 2;
                } else if (type === "line") {
                    dataset.borderColor = "#46b9ff";
                    dataset.backgroundColor = "rgba(70, 185, 255, 0.18)";
                    dataset.pointBackgroundColor = "#46b9ff";
                    dataset.fill = true;
                    dataset.tension = 0.35;
                } else {
                    dataset.backgroundColor = "#46b9ff";
                    dataset.borderRadius = 6;
                }

                const options = {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: {
                            display: type === "doughnut"
                        }
                    }
                };

                if (type !== "doughnut") {
                    options.scales = {
                        x: {
                            grid: { color: "rgba(255, 255, 255, 0.06)" }
                        },
                        y: {
                            beginAtZero: true,
                            ticks: { precision: 0 },
                            grid: { color: "rgba(255, 255, 255, 0.06)" }
                        }
                    };
                }

                new Chart(canvas, {
                    type: type,
                    data: {
                        labels: labels,
                        datasets: [dataset]
                    },
                    options: options
                });
            }

            createChart(
                "state-chart",
                "bar",
                (data.by_state || []).map(item => item.state),
                (data.by_state || []).map(item => item.total),
                "Scholarships"
            );

            createChart(
                "type-chart",
                "doughnut",
                (data.by_type || []).map(item => item.scholarship_type),
                (data.by_type || []).map(item => item.total),
                "Scholarships"
            );

            createChart(
                "education-chart",
                "bar",
                (data.by_education || []).map(item => item.education_level),
                (data.by_education || []).map(item => item.total),
                "Scholarships"
            );

        } catch (error) {
            console.error("Scholarship insights error:", error);
        }
    }

    loadScholarshipInsights();
});