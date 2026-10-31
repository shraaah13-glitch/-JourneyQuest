/* =========================================================
   JOURNEYQUEST - CAREER ROADMAP
   ROADMAP JAVASCRIPT
   ========================================================= */


/* =========================================================
   GLOBAL ELEMENTS
   ========================================================= */

const coursesGrid = document.getElementById("coursesGrid");
const selectedStream = document.getElementById("selectedStream");
const coursesLoading = document.getElementById("coursesLoading");
const coursesError = document.getElementById("coursesError");

const courseDetails = document.getElementById("courseDetails");
const detailsSection = document.getElementById("detailsSection");

const courseModal = document.getElementById("courseModal");

const modalCertifications =
    document.getElementById(
        "modalCertifications"
    );


/* =========================================================
   LOAD COURSES FOR SELECTED STREAM
   ========================================================= */

async function loadCourses(stream) {

    console.log("Loading courses for:", stream);

    /* -----------------------------------------
       Highlight selected stream
    ----------------------------------------- */

    document.querySelectorAll(".stream-card").forEach(card => {

        card.classList.remove("active");

        if (card.dataset.stream === stream) {
            card.classList.add("active");
        }

    });


    /* -----------------------------------------
       Update selected stream
    ----------------------------------------- */

    if (selectedStream) {
        selectedStream.textContent = stream;
    }


    /* -----------------------------------------
       Show loading
    ----------------------------------------- */

    if (coursesLoading) {
        coursesLoading.style.display = "flex";
    }

    if (coursesError) {
        coursesError.style.display = "none";
    }


    if (coursesGrid) {
        coursesGrid.innerHTML = "";
    }


    try {

        /* -----------------------------------------
           Call backend
        ----------------------------------------- */

        const response = await fetch(
            `/api/roadmap/${encodeURIComponent(stream)}`
        );


        if (!response.ok) {

            throw new Error(
                `Unable to load ${stream} courses`
            );

        }


        const courses = await response.json();


        console.log("Courses received:", courses);


        /* -----------------------------------------
           Hide loading
        ----------------------------------------- */

        if (coursesLoading) {
            coursesLoading.style.display = "none";
        }


        /* -----------------------------------------
           No courses
        ----------------------------------------- */

        if (!courses || courses.length === 0) {

            coursesGrid.innerHTML = `
                <div class="empty-state">

                    <div class="empty-icon">
                        ◇
                    </div>

                    <h4>
                        No courses found
                    </h4>

                    <p>
                        No courses are currently available
                        for this stream.
                    </p>

                </div>
            `;

            return;
        }


        /* -----------------------------------------
           Create course cards
        ----------------------------------------- */

        courses.forEach(course => {

            const card = document.createElement("div");

            card.className = "course-card";


            card.innerHTML = `

                <span class="course-degree">
                    ${escapeHTML(course.degree || "Course")}
                </span>

                <h4>
                    ${escapeHTML(course.name)}
                </h4>

                <p>
                    ${escapeHTML(
                        course.description ||
                        "Explore this course and discover where it can lead."
                    )}
                </p>

                <div class="course-duration">
                    ${escapeHTML(course.duration || "Duration varies")}
                </div>

                <button
                    type="button"
                    class="course-details-btn"
                    onclick="loadCourseDetails(${course.id})"
                >
                    View Details →
                </button>

            `;


            coursesGrid.appendChild(card);

        });


        /* -----------------------------------------
           Scroll to courses
        ----------------------------------------- */

        setTimeout(() => {

            const section =
                document.getElementById("coursesSection");

            if (section) {

                section.scrollIntoView({
                    behavior: "smooth",
                    block: "start"
                });

            }

        }, 100);


    } catch (error) {

        console.error(
            "Course loading error:",
            error
        );


        if (coursesLoading) {
            coursesLoading.style.display = "none";
        }


        if (coursesError) {

            coursesError.style.display = "block";

            coursesError.textContent =
                "Unable to load courses. Please try again.";

        }

    }

}


/* =========================================================
   LOAD COURSE DETAILS
   ========================================================= */

async function loadCourseDetails(courseId) {

    console.log(
        "Loading details for course:",
        courseId
    );


    try {

        /* -----------------------------------------
           Call backend course details API
        ----------------------------------------- */

        const response = await fetch(
            `/api/roadmap/course/${courseId}`
        );


        if (!response.ok) {

            throw new Error(
                "Unable to load course details"
            );

        }


        const course = await response.json();


        console.log(
            "Course details received:",
            course
        );


        /* -----------------------------------------
           Update Step 3
        ----------------------------------------- */

        showCourseDetailsSection(course);


        /* -----------------------------------------
           Update modal
        ----------------------------------------- */

        updateCourseModal(course);


        /* -----------------------------------------
           Open modal
        ----------------------------------------- */

        if (courseModal) {

            courseModal.classList.add("show");

            document.body.style.overflow = "hidden";

        }


    } catch (error) {

        console.error(
            "Course details error:",
            error
        );

        alert(
            "Unable to load course details. Please try again."
        );

    }

}


/* =========================================================
   SHOW COURSE DETAILS IN STEP 3
   ========================================================= */

function showCourseDetailsSection(course) {

    if (!courseDetails) {
        return;
    }


    courseDetails.innerHTML = `

        <div class="course-details-content">

            <div class="details-main">

                <span class="course-degree">
                    ${escapeHTML(course.degree || "Course")}
                </span>

                <h2>
                    ${escapeHTML(course.name)}
                </h2>

                <p class="details-description">
                    ${escapeHTML(
                        course.description ||
                        "Course information is available below."
                    )}
                </p>

            </div>


            <div class="details-grid">

                <div class="info-card">

                    <span class="info-label">
                        Duration
                    </span>

                    <strong>
                        ${escapeHTML(
                            course.duration || "—"
                        )}
                    </strong>

                </div>


                <div class="info-card">

                    <span class="info-label">
                        Eligibility
                    </span>

                    <p>
                        ${escapeHTML(
                            course.eligibility || "—"
                        )}
                    </p>

                </div>


                <div class="info-card">

                    <span class="info-label">
                        What You'll Study
                    </span>

                    <p>
                        ${escapeHTML(
                            course.subjects || "—"
                        )}
                    </p>

                </div>


                <div class="info-card">

                    <span class="info-label">
                        Entrance / Admission
                    </span>

                    <p>
                        ${escapeHTML(
                            course.entrance_exams || "—"
                        )}
                    </p>

                </div>

            </div>


            <div class="career-box">

                <div class="career-heading">

                    <span>
                        CAREER PATHS
                    </span>

                    <h3>
                        Where can this course lead?
                    </h3>

                </div>


                <div class="career-tags">

                    ${createCareerTags(
                        course.career_options
                    )}

                </div>

            </div>

        </div>

    `;


    /* -----------------------------------------
       Show Step 3
    ----------------------------------------- */

    if (detailsSection) {

        detailsSection.scrollIntoView({
            behavior: "smooth",
            block: "start"
        });

    }

}


/* =========================================================
   UPDATE COURSE MODAL
   ========================================================= */

function updateCourseModal(course) {

    const modalDegree =
        document.getElementById("modalDegree");

    const modalCourseName =
        document.getElementById("modalCourseName");

    const modalDescription =
        document.getElementById("modalDescription");

    const modalDuration =
        document.getElementById("modalDuration");

    const modalEligibility =
        document.getElementById("modalEligibility");

    const modalSubjects =
        document.getElementById("modalSubjects");

    const modalEntrance =
        document.getElementById("modalEntrance");

    const modalCareers =
        document.getElementById("modalCareers");


    /* -----------------------------------------
       Course degree
    ----------------------------------------- */

    if (modalDegree) {

        modalDegree.textContent =
            course.degree || "Course";

    }


    /* -----------------------------------------
       Course name
    ----------------------------------------- */

    if (modalCourseName) {

        modalCourseName.textContent =
            course.name || "Course Name";

    }


    /* -----------------------------------------
       Description
    ----------------------------------------- */

    if (modalDescription) {

        modalDescription.textContent =
            course.description ||
            "No description available.";

    }


    /* -----------------------------------------
       Duration
    ----------------------------------------- */

    if (modalDuration) {

        modalDuration.textContent =
            course.duration || "—";

    }


    /* -----------------------------------------
       Eligibility
    ----------------------------------------- */

    if (modalEligibility) {

        modalEligibility.textContent =
            course.eligibility || "—";

    }


    /* -----------------------------------------
       Subjects
    ----------------------------------------- */

    if (modalSubjects) {

        modalSubjects.textContent =
            course.subjects || "—";

    }


    /* -----------------------------------------
       Entrance exams
    ----------------------------------------- */

    if (modalEntrance) {

        modalEntrance.textContent =
            course.entrance_exams || "—";

    }


    /* -----------------------------------------
       Career options
    ----------------------------------------- */

    if (modalCareers) {

        modalCareers.innerHTML =
            createCareerTags(
                course.career_options
            );

    }


    /* -----------------------------------------
       Certifications
    ----------------------------------------- */

    if (modalCertifications) {

        modalCertifications.innerHTML =
            createCertificationCards(
                course.certifications
            );

    }

}


/* =========================================================
   CREATE CAREER TAGS
   ========================================================= */

function createCareerTags(careers) {

    if (!careers) {

        return `
            <span class="career-tag">
                Career information unavailable
            </span>
        `;

    }


    /* -----------------------------------------
       Convert comma-separated careers
       into an array
    ----------------------------------------- */

    const careerList =
        careers
            .split(",")
            .map(item => item.trim())
            .filter(item => item.length > 0);


    if (careerList.length === 0) {

        return `
            <span class="career-tag">
                Career information unavailable
            </span>
        `;

    }


    return careerList
        .map(career => {

            return `
                <span class="career-tag">
                    ${escapeHTML(career)}
                </span>
            `;

        })
        .join("");

}


/* =========================================================
   CREATE CERTIFICATION CARDS
========================================================= */

function createCertificationCards(
    certifications
) {

    if (
        !certifications ||
        certifications.length === 0
    ) {

        return `
            <div class="certification-empty">

                <div class="cert-empty-icon">
                    🏆
                </div>

                <h4>
                    No certifications added yet
                </h4>

                <p>
                    Certification information
                    will be available soon.
                </p>

            </div>
        `;

    }


    return certifications.map(
        certification => {

            const skills =
                certification.skills
                    ? certification.skills
                        .split(",")
                        .map(
                            skill =>
                                skill.trim()
                        )
                        .filter(
                            skill =>
                                skill.length > 0
                        )
                    : [];


            return `

                <div class="certification-card">


                    <div class="certification-top">

                        <div class="certification-icon">
                            🏆
                        </div>


                        <div>

                            <h4>
                                ${escapeHTML(
                                    certification.name
                                )}
                            </h4>

                            <p class="cert-provider">
                                ${escapeHTML(
                                    certification.provider
                                )}
                            </p>

                        </div>

                    </div>


                    <p class="cert-description">

                        ${escapeHTML(
                            certification.description ||
                            "Certification details unavailable."
                        )}

                    </p>


                    <div class="cert-meta">


                        <span>

                            <small>
                                Level
                            </small>

                            <strong>
                                ${escapeHTML(
                                    certification.level ||
                                    "—"
                                )}
                            </strong>

                        </span>


                        <span>

                            <small>
                                Duration
                            </small>

                            <strong>
                                ${escapeHTML(
                                    certification.duration ||
                                    "—"
                                )}
                            </strong>

                        </span>


                    </div>


                    ${
                        skills.length > 0

                        ?

                        `
                        <div class="cert-skills">

                            <p>
                                Skills Covered
                            </p>

                            <div>

                                ${
                                    skills.map(
                                        skill => `
                                            <span>
                                                ${escapeHTML(
                                                    skill
                                                )}
                                            </span>
                                        `
                                    ).join("")
                                }

                            </div>

                        </div>
                        `

                        :

                        ""

                    }


                    ${
                        certification.official_link

                        ?

                        `
                        <a
                            href="${escapeHTML(
                                certification.official_link
                            )}"
                            target="_blank"
                            rel="noopener noreferrer"
                            class="cert-link"
                        >

                            Official Certification →
                            
                        </a>
                        `

                        :

                        ""

                    }


                </div>

            `;

        }
    ).join("");

}


/* =========================================================
   CLOSE COURSE MODAL
   ========================================================= */

function closeCourseModal() {

    if (courseModal) {

        courseModal.classList.remove("show");

    }


    document.body.style.overflow = "";

}


/* =========================================================
   CLOSE MODAL WHEN CLICKING OUTSIDE
   ========================================================= */

if (courseModal) {

    courseModal.addEventListener(
        "click",
        function(event) {

            if (
                event.target === courseModal
            ) {

                closeCourseModal();

            }

        }
    );

}


/* =========================================================
   ESCAPE KEY CLOSES MODAL
   ========================================================= */

document.addEventListener(
    "keydown",
    function(event) {

        if (event.key === "Escape") {

            closeCourseModal();

        }

    }
);


/* =========================================================
   FUTURE FEATURES
   ========================================================= */

function showComingSoon(feature) {

    alert(
        `${feature} will be connected to JourneyQuest soon.`
    );

}


/* =========================================================
   HTML ESCAPE FUNCTION
   ========================================================= */

function escapeHTML(value) {

    if (value === null || value === undefined) {

        return "";

    }


    return String(value)
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#039;");

}


/* =========================================================
   COURSE CARD BUTTON STYLE
   Added dynamically, so CSS is included here as well.
   ========================================================= */

const dynamicStyle =
    document.createElement("style");

dynamicStyle.textContent = `

    .course-details-btn {

        margin-top: 16px;

        padding: 8px 13px;

        border-radius: 10px;

        border: 1px solid rgba(255,255,255,0.65);

        background: rgba(255,255,255,0.035);

        color: #ffffff;

        font-family: inherit;

        font-size: 10px;

        cursor: pointer;

        transition: 0.25s ease;

    }


    .course-details-btn:hover {

        background: rgba(255,255,255,0.08);

        border-color: #ffffff;

        box-shadow:
            0 0 10px rgba(255,255,255,0.12);

        transform: translateY(-2px);

    }


    .course-details-content {

        width: 100%;

        animation: detailsFadeIn 0.35s ease;

    }


    .details-main {

        margin-bottom: 24px;

    }


    .details-main h2 {

        margin-top: 12px;

        margin-bottom: 10px;

        color: #ffffff;

        font-size: 28px;

    }


    .details-description {

        max-width: 800px;

        color: #999da6;

        font-size: 13px;

        line-height: 1.7;

    }


    .details-grid {

        display: grid;

        grid-template-columns:
            repeat(2, minmax(0, 1fr));

        gap: 13px;

    }


    @keyframes detailsFadeIn {

        from {

            opacity: 0;

            transform: translateY(8px);

        }

        to {

            opacity: 1;

            transform: translateY(0);

        }

    }


    @media (max-width: 700px) {

        .details-grid {

            grid-template-columns: 1fr;

        }

    }

`;

document.head.appendChild(dynamicStyle);


/* =========================================================
   INITIAL STATE
   ========================================================= */

console.log(
    "JourneyQuest Roadmap JS loaded successfully."
);