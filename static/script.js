const chatMessages = document.getElementById("chatMessages");

const userInput = document.getElementById("userInput");

const sendButton = document.getElementById("sendButton");


// ---------------- DISPLAY MESSAGE ----------------

function addMessage(text, sender) {

    const message = document.createElement("div");

    message.className = "message " +
        (sender === "user" ? "user-message" : "bot-message");

    const avatar = document.createElement("div");

    avatar.className = "message-avatar";

    avatar.textContent = sender === "user" ? "U" : "✦";

    const content = document.createElement("div");

    content.className = "message-content";

    const paragraph = document.createElement("p");

    paragraph.textContent = text;

    content.appendChild(paragraph);

    message.appendChild(avatar);

    message.appendChild(content);

    chatMessages.appendChild(message);

    chatMessages.scrollTop = chatMessages.scrollHeight;
}


// ---------------- SUGGESTIONS ----------------

function useSuggestion(text) {

    userInput.value = text;

    sendMessage();
}


// ---------------- SEND MESSAGE ----------------

async function sendMessage() {

    const message = userInput.value.trim();

    if (!message) {
        return;
    }

    addMessage(message, "user");

    userInput.value = "";

    sendButton.disabled = true;

    try {

        const response = await fetch("/api/expenses", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                message: message
            })

        });

        const data = await response.json();

        if (!response.ok || !data.success) {

            addMessage(data.message || "Unable to record expense.", "bot");

            return;
        }

        const expense = data.expense;

        addMessage(
            `Expense recorded successfully! Amount: ₹${expense.amount.toFixed(2)}. Category: ${expense.category}.`,
            "bot"
        );

        await updateDashboard();

    }

    catch (error) {

        console.error(error);

        addMessage(
            "Unable to connect to the server. Please try again.",
            "bot"
        );

    }

    finally {

        sendButton.disabled = false;

        userInput.focus();

    }

}


// ---------------- CLEAR CHAT ----------------

function clearChat() {

    chatMessages.innerHTML = "";

    addMessage(
        "Hello! I'm your Expense Assistant. Tell me about your spending.",
        "bot"
    );

}


// ---------------- LOAD EXPENSES ----------------

async function loadExpenses() {

    try {

        const response = await fetch("/api/expenses");

        const data = await response.json();

        chatMessages.innerHTML = "";

        addMessage("Here is your expense history:", "bot");

        if (data.expenses.length === 0) {

            addMessage("No expenses recorded yet.", "bot");

            return;
        }

        data.expenses.forEach(expense => {

            addMessage(
                `${expense.description} | ₹${Number(expense.amount).toFixed(2)} | ${expense.category} | ${expense.created_at}`,
                "bot"
            );

        });

    }

    catch (error) {

        console.error(error);

        addMessage("Unable to load expense history.", "bot");

    }

}


// ---------------- UPDATE DASHBOARD ----------------

async function updateDashboard() {

    try {

        const response = await fetch("/api/expenses");

        const data = await response.json();

        if (!response.ok || !data.success) {
            throw new Error("Dashboard loading failed");
        }

        document.getElementById("totalAmount").textContent =
            "₹" + Number(data.total).toFixed(2);

        document.getElementById("totalCount").textContent =
            data.count;

        document.getElementById("categoryCount").textContent =
            data.category_count;


        // CATEGORY BREAKDOWN

        const categoryList =
            document.getElementById("categoryList");

        categoryList.innerHTML = "";

        if (data.categories.length === 0) {

            categoryList.innerHTML =
                '<p class="empty-state">No expenses recorded yet.</p>';

        }

        data.categories.forEach(item => {

            const percentage = data.total > 0
                ? (item.total / data.total) * 100
                : 0;

            const row = document.createElement("div");

            row.className = "category-row";

            const info = document.createElement("div");

            info.className = "category-info";

            const name = document.createElement("span");

            name.textContent = item.category;

            const amount = document.createElement("span");

            amount.textContent =
                "₹" + Number(item.total).toFixed(2);

            info.appendChild(name);

            info.appendChild(amount);

            const progress = document.createElement("div");

            progress.className = "progress";

            const bar = document.createElement("div");

            bar.className = "progress-bar";

            bar.style.width = percentage + "%";

            progress.appendChild(bar);

            row.appendChild(info);

            row.appendChild(progress);

            categoryList.appendChild(row);

        });


        // RECENT EXPENSES

        const recentExpenses =
            document.getElementById("recentExpenses");

        recentExpenses.innerHTML = "";

        if (data.expenses.length === 0) {

            recentExpenses.innerHTML =
                '<p class="empty-state">Your expenses will appear here.</p>';

        }

        data.expenses.slice(0, 5).forEach(expense => {

            const item = document.createElement("div");

            item.className = "expense-item";

            const details = document.createElement("div");

            const name = document.createElement("div");

            name.className = "expense-name";

            name.textContent = expense.description;

            const category = document.createElement("div");

            category.className = "expense-category";

            category.textContent = expense.category;

            details.appendChild(name);

            details.appendChild(category);

            const amount = document.createElement("div");

            amount.className = "expense-amount";

            amount.textContent =
                "₹" + Number(expense.amount).toFixed(2);

            item.appendChild(details);

            item.appendChild(amount);

            recentExpenses.appendChild(item);

        });

    }

    catch (error) {

        console.error("Dashboard error:", error);

    }

}


// ---------------- ENTER KEY ----------------

userInput.addEventListener("keydown", function(event) {

    if (event.key === "Enter") {

        event.preventDefault();

        sendMessage();

    }

});


// ---------------- INITIAL LOAD ----------------

document.addEventListener("DOMContentLoaded", function() {

    updateDashboard();

});