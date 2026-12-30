
const smsMessage = document.getElementById("smsMessage");
const analyzeBtn = document.getElementById("analyzeBtn");
const clearBtn = document.getElementById("clearBtn");

const charCount = document.getElementById("charCount");
const loading = document.getElementById("loading");
const error = document.getElementById("error");
const result = document.getElementById("result");
const resultBadge = document.getElementById("resultBadge");
const resultMessage = document.getElementById("resultMessage");


smsMessage.addEventListener("input", () => {
    charCount.textContent =
        `${smsMessage.value.length} / 5000 caractères`;
});

clearBtn.addEventListener("click", () => {
    smsMessage.value = "";
    charCount.textContent = "0 / 5000 caractères";

    result.classList.add("hidden");
    error.classList.add("hidden");
});


analyzeBtn.addEventListener("click", async () => {

    const message = smsMessage.value.trim();

    result.classList.add("hidden");
    error.classList.add("hidden");

    if (!message) {
        error.textContent = "Please enter an SMS message.";
        error.classList.remove("hidden");
        return;
    }

    loading.classList.remove("hidden");
    analyzeBtn.disabled = true;

    try {
        const response = await fetch("/predict", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                message: message
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(
                data.detail || "An error occured."
            );
        }

        resultBadge.textContent =
            data.prediction.toUpperCase();

        resultBadge.className =
            data.prediction.toLowerCase() === "spam"
                ? "spam"
                : "ham";

        resultMessage.textContent = data.message;

        result.classList.remove("hidden");

    } catch (err) {
        error.textContent =
            err.message || "Unable to connect to the server.";

        error.classList.remove("hidden");

    } finally {
        loading.classList.add("hidden");
        analyzeBtn.disabled = false;
    }
});
