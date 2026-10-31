// =====================================================
// CURRENT DATE
// =====================================================

function updateDate() {

    const today = new Date();

    const days = [
        "Sunday",
        "Monday",
        "Tuesday",
        "Wednesday",
        "Thursday",
        "Friday",
        "Saturday"
    ];

    const months = [
        "January",
        "February",
        "March",
        "April",
        "May",
        "June",
        "July",
        "August",
        "September",
        "October",
        "November",
        "December"
    ];


    document.getElementById("calendarDay").textContent =
        days[today.getDay()];


    document.getElementById("calendarDate").textContent =
        `${today.getDate()} ${months[today.getMonth()]} ${today.getFullYear()}`;


    createCalendar(today);

}


// =====================================================
// CALENDAR
// =====================================================

function createCalendar(date) {

    const container =
        document.getElementById("calendarDays");

    container.innerHTML = "";


    const year =
        date.getFullYear();

    const month =
        date.getMonth();


    const firstDay =
        new Date(year, month, 1);


    let startDay =
        firstDay.getDay();


    // Convert Sunday-first to Monday-first

    startDay =
        startDay === 0
            ? 6
            : startDay - 1;


    const daysInMonth =
        new Date(
            year,
            month + 1,
            0
        ).getDate();


    // Empty cells before first day

    for (
        let i = 0;
        i < startDay;
        i++
    ) {

        const empty =
            document.createElement("div");

        container.appendChild(empty);

    }


    // Days

    for (
        let day = 1;
        day <= daysInMonth;
        day++
    ) {

        const element =
            document.createElement("div");


        element.textContent = day;


        if (
            day === date.getDate()
        ) {

            element.classList.add("today");

        }


        container.appendChild(element);

    }

}


// =====================================================
// TODO LIST
// =====================================================

let tasks = [];


// =====================================================
// LOAD TASKS FROM BACKEND
// =====================================================

async function loadTasks() {

    try {

        const response =
            await fetch("/api/tasks");


        if (!response.ok) {

            if (response.status === 401) {

                window.location.href = "/login";

                return;

            }

            throw new Error(
                "Failed to load tasks"
            );

        }


        const data =
            await response.json();


        // Convert backend format to frontend format

        tasks =
            data.map(task => ({

                id: task.id,

                text: task.title,

                completed: task.completed

            }));


        renderTasks();

    }

    catch (error) {

        console.error(
            "Error loading tasks:",
            error
        );

    }

}


// =====================================================
// OPEN MODAL
// =====================================================

function openTaskModal() {

    document
        .getElementById("taskModal")
        .classList.add("show");


    setTimeout(() => {

        document
            .getElementById("taskInput")
            .focus();

    }, 100);

}


// =====================================================
// CLOSE MODAL
// =====================================================

function closeTaskModal() {

    document
        .getElementById("taskModal")
        .classList.remove("show");


    document
        .getElementById("taskInput")
        .value = "";

}


// =====================================================
// ADD TASK
// =====================================================

async function addTask() {

    const input =
        document.getElementById("taskInput");


    const text =
        input.value.trim();


    if (text === "") {

        alert("Please enter a task.");

        return;

    }


    try {

        const response =
            await fetch(
                "/api/tasks",
                {
                    method: "POST",

                    headers: {
                        "Content-Type":
                            "application/json"
                    },

                    body: JSON.stringify({
                        title: text
                    })
                }
            );


        const data =
            await response.json();


        if (!response.ok) {

            alert(
                data.detail ||
                "Failed to add task."
            );

            return;

        }


        // Add task returned by backend

        tasks.unshift({

            id: data.id,

            text: data.title,

            completed: data.completed

        });


        input.value = "";

        closeTaskModal();

        renderTasks();

    }

    catch (error) {

        console.error(
            "Error adding task:",
            error
        );

        alert(
            "Something went wrong while adding the task."
        );

    }

}


// =====================================================
// UPDATE TASK COMPLETION
// =====================================================

async function toggleTask(
    taskId,
    completed
) {

    try {

        const response =
            await fetch(
                `/api/tasks/${taskId}`,
                {
                    method: "PUT",

                    headers: {
                        "Content-Type":
                            "application/json"
                    },

                    body: JSON.stringify({
                        completed: completed
                    })
                }
            );


        const data =
            await response.json();


        if (!response.ok) {

            alert(
                data.detail ||
                "Failed to update task."
            );

            return;

        }


        // Update local task

        const task =
            tasks.find(
                t => t.id === taskId
            );


        if (task) {

            task.completed =
                completed;

        }


        renderTasks();

    }

    catch (error) {

        console.error(
            "Error updating task:",
            error
        );

    }

}


// =====================================================
// DELETE TASK
// =====================================================

async function deleteTask(taskId) {

    try {

        const response =
            await fetch(
                `/api/tasks/${taskId}`,
                {
                    method: "DELETE"
                }
            );


        const data =
            await response.json();


        if (!response.ok) {

            alert(
                data.detail ||
                "Failed to delete task."
            );

            return;

        }


        tasks =
            tasks.filter(
                task => task.id !== taskId
            );


        renderTasks();

    }

    catch (error) {

        console.error(
            "Error deleting task:",
            error
        );

    }

}


// =====================================================
// RENDER TASKS
// =====================================================

function renderTasks() {

    const container =
        document.getElementById("todoList");


    if (tasks.length === 0) {

        container.innerHTML = `

            <div class="todo-empty">

                <div class="todo-icon">
                    ✓
                </div>

                <h3>
                    No tasks yet
                </h3>

                <p>
                    Add your first task to stay
                    organized on your journey.
                </p>

                <button
                    onclick="openTaskModal()">

                    + Add a task

                </button>

            </div>

        `;

        return;

    }


    container.innerHTML = "";


    tasks.forEach(task => {

        const item =
            document.createElement("div");


        item.style.display = "flex";

        item.style.alignItems = "center";

        item.style.gap = "9px";

        item.style.width = "100%";

        item.style.padding = "11px 0";

        item.style.borderBottom =
            "1px solid rgba(255,255,255,.07)";


        item.innerHTML = `

            <input
                type="checkbox"
                ${task.completed ? "checked" : ""}
            >

            <span
                style="
                    flex:1;
                    font-size:10px;
                    color:${task.completed ? "#53677b" : "#b6c5d4"};
                    text-decoration:${task.completed ? "line-through" : "none"};
                "
            >
                ${escapeHTML(task.text)}
            </span>

            <button
                style="
                    border:none;
                    background:none;
                    color:#5d7185;
                    font-size:17px;
                    cursor:pointer;
                "
            >
                ×
            </button>

        `;


        // -----------------------------------------
        // CHECKBOX
        // -----------------------------------------

        const checkbox =
            item.querySelector("input");


        checkbox.addEventListener(
            "change",
            function () {

                toggleTask(
                    task.id,
                    this.checked
                );

            }
        );


        // -----------------------------------------
        // DELETE BUTTON
        // -----------------------------------------

        const deleteButton =
            item.querySelector("button");


        deleteButton.addEventListener(
            "click",
            function () {

                deleteTask(
                    task.id
                );

            }
        );


        container.appendChild(item);

    });

}


// =====================================================
// HTML ESCAPE
// =====================================================

function escapeHTML(text) {

    const div =
        document.createElement("div");

    div.textContent = text;

    return div.innerHTML;

}


// =====================================================
// CLOSE MODAL OUTSIDE
// =====================================================

document
    .getElementById("taskModal")
    .addEventListener(
        "click",
        function(event) {

            if (
                event.target === this
            ) {

                closeTaskModal();

            }

        }
    );


// =====================================================
// ENTER / ESCAPE KEY
// =====================================================

document
    .getElementById("taskInput")
    .addEventListener(
        "keydown",
        function(event) {

            if (
                event.key === "Enter"
            ) {

                addTask();

            }


            if (
                event.key === "Escape"
            ) {

                closeTaskModal();

            }

        }
    );


// =====================================================
// INITIALIZE
// =====================================================

updateDate();

loadTasks();

// =========================================
// ACTIVITY TRACKER DASHBOARD
// =========================================

async function loadActivity(period = "week") {
    try {
        const response = await fetch(
            `/api/activity?period=${period}`,
            {
                credentials: "same-origin"
            }
        );

        if (!response.ok) {
            console.error("Activity loading failed:", response.status);
            return;
        }

        const data = await response.json();

        // Total activity time
        const totalSeconds = data.total_seconds || 0;

        const hours = Math.floor(totalSeconds / 3600);
        const minutes = Math.floor((totalSeconds % 3600) / 60);

        const activityTime = document.querySelector(
            ".activity-time strong"
        );

        if (activityTime) {
            activityTime.textContent =
                `${hours} hrs ${minutes} min`;
        }

        // Total minutes in breakdown
        const totalMinutes = Math.floor(totalSeconds / 60);

        const donutTotal = document.querySelector(
            ".donut-center strong"
        );

        if (donutTotal) {
            donutTotal.textContent = totalMinutes;
        }

        // Individual section activity
        const sectionNames = {
            "roadmap": "Roadmap",
            "college": "College Finder",
            "scholarship": "Scholarships",
            "assistant": "AI Assistant"
        };

        const activityRows = document.querySelectorAll(
            ".activity-list > div"
        );

        activityRows.forEach(row => {
            const label = row.querySelector("p");
            const value = row.querySelector("strong");

            if (!label || !value) return;

            const section = Object.keys(sectionNames).find(
                key => sectionNames[key] === label.textContent.trim()
            );

            if (section) {
                const seconds = data.sections[section] || 0;
                const minutes = Math.floor(seconds / 60);

                value.textContent = `${minutes} min`;
            }
        });

    } catch (error) {
        console.error("Activity tracker error:", error);
    }
}


// Activity period selector
const activityPeriod = document.querySelector(
    "#activityPeriod"
);

if (activityPeriod) {
    activityPeriod.addEventListener("change", () => {
        loadActivity(activityPeriod.value);
    });
}


// Load activity when dashboard opens
loadActivity(
    activityPeriod ? activityPeriod.value : "week"
);