// ============================================
// JOURNEYQUEST LOGIN & REGISTER
// ============================================


// ============================================
// FORM SWITCHING
// ============================================

function showRegister() {

    document
        .getElementById("loginForm")
        .classList.remove("active");

    document
        .getElementById("registerForm")
        .classList.add("active");
}


function showLogin() {

    document
        .getElementById("registerForm")
        .classList.remove("active");

    document
        .getElementById("loginForm")
        .classList.add("active");
}


// ============================================
// LOGIN
// ============================================

document
    .getElementById("login")
    .addEventListener("submit", async function (event) {

        event.preventDefault();


        // Get values

        const studentId =
            document
                .getElementById("loginStudentId")
                .value
                .trim();


        const password =
            document
                .getElementById("loginPassword")
                .value;


        // Check empty fields

        if (
            studentId === "" ||
            password === ""
        ) {

            alert("Please fill in all fields.");

            return;
        }


        try {


            // ========================================
            // SEND LOGIN REQUEST TO FASTAPI
            // ========================================

            const response =
                await fetch(
                    "/api/login",
                    {

                        method: "POST",

                        headers: {
                            "Content-Type":
                                "application/json"
                        },

                        body: JSON.stringify({

                            student_id:
                                studentId,

                            password:
                                password

                        })

                    }
                );


            // Convert response to JSON

            const data =
                await response.json();


            // ========================================
            // LOGIN SUCCESS
            // ========================================

            if (response.ok) {

                // Directly open dashboard

                window.location.href =
                    "/dashboard";

                return;
            }


            // ========================================
            // LOGIN FAILED
            // ========================================

            else {

                alert(
                    data.detail ||
                    "Login failed!"
                );

            }

        }


        // ========================================
        // SERVER CONNECTION ERROR
        // ========================================

        catch (error) {

            console.error(
                "Login Error:",
                error
            );

            alert(
                "Unable to connect to server!"
            );

        }

    });


// ============================================
// REGISTER
// ============================================

document
    .getElementById("register")
    .addEventListener("submit", async function (event) {

        event.preventDefault();


        // Get values

        const fullName =
            document
                .getElementById("fullName")
                .value
                .trim();


        const studentId =
            document
                .getElementById("studentId")
                .value
                .trim();


        const email =
            document
                .getElementById("email")
                .value
                .trim();


        const education =
            document
                .getElementById("education")
                .value;


        const password =
            document
                .getElementById("registerPassword")
                .value;


        const confirmPassword =
            document
                .getElementById("confirmPassword")
                .value;


        // ========================================
        // BASIC VALIDATION
        // ========================================

        if (
            fullName === "" ||
            studentId === "" ||
            email === "" ||
            education === "" ||
            password === "" ||
            confirmPassword === ""
        ) {

            alert(
                "Please fill in all fields."
            );

            return;
        }


        // Check password

        if (
            password !== confirmPassword
        ) {

            alert(
                "Passwords do not match!"
            );

            return;
        }


        try {


            // ====================================
            // SEND REGISTRATION REQUEST
            // ====================================

            const response =
                await fetch(
                    "/api/register",
                    {

                        method: "POST",

                        headers: {
                            "Content-Type":
                                "application/json"
                        },

                        body: JSON.stringify({

                            full_name:
                                fullName,

                            student_id:
                                studentId,

                            email:
                                email,

                            education:
                                education,

                            password:
                                password,

                            confirm_password:
                                confirmPassword

                        })

                    }
                );


            // Get backend response

            const data =
                await response.json();


            // ====================================
            // REGISTRATION SUCCESS
            // ====================================

            if (response.ok) {

                alert(
                    data.message ||
                    "Account created successfully!"
                );


                // Clear registration form

                document
                    .getElementById("register")
                    .reset();


                // Go back to login

                showLogin();

            }


            // ====================================
            // REGISTRATION FAILED
            // ====================================

            else {

                alert(
                    data.detail ||
                    "Registration failed!"
                );

            }

        }


        // ========================================
        // SERVER CONNECTION ERROR
        // ========================================

        catch (error) {

            console.error(
                "Registration Error:",
                error
            );

            alert(
                "Unable to connect to server!"
            );

        }

    });