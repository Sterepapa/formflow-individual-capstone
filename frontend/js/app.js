
const form = document.getElementById("submission-form");
const statusMessage = document.getElementById("status-message");
const submissionsList = document.getElementById("submissions-list");
const submitButton = form.querySelector("button[type='submit']");

const API_URL = "/api/submissions";

function showStatus(message, type) {
    statusMessage.textContent = message;
    statusMessage.className = type;
}

async function loadSubmissions() {
    const response = await fetch(API_URL);

    if (!response.ok) {
        throw new Error("Unable to retrieve submissions.");
    }

    const submissions = await response.json();

    submissionsList.replaceChildren();

    if (submissions.length === 0) {
        submissionsList.textContent = "No submissions yet.";
        return;
    }

    submissions.forEach(submission => {
        const card = document.createElement("div");
        card.className = "submission-card";

        const name = document.createElement("h3");
        name.textContent = submission.name;

        const message = document.createElement("p");
        message.textContent = submission.message;

        const date = document.createElement("small");
        date.textContent = new Date(
            submission.created_at
        ).toLocaleString();

        card.append(name, message, date);
        submissionsList.appendChild(card);
    });
}

form.addEventListener("submit", async event => {
    event.preventDefault();

    const data = Object.fromEntries(new FormData(form));

    submitButton.disabled = true;

    try {
        const response = await fetch(API_URL, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(data)
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.error || "Submission failed.");
        }

        showStatus("Form submitted successfully!", "success");
        form.reset();

        try {
            await loadSubmissions();
        } catch {
            showStatus(
                "Form saved, but the list could not be refreshed.",
                "error"
            );
        }

    } catch (error) {
        showStatus(error.message, "error");

    } finally {
        submitButton.disabled = false;
    }
});

loadSubmissions()
    .then(() => {
        submitButton.disabled = false;
    })
    .catch(() => {
        showStatus("Backend service is not available.", "error");
    });
