// Run this once the page's HTML is fully loaded
document.addEventListener("DOMContentLoaded", function () {

    const form = document.getElementById("analyze-form");
    const urlInput = document.getElementById("youtube-url");
    const errorMessage = document.getElementById("error-message");
    const loadingState = document.getElementById("loading-state");
    const dashboardSection = document.getElementById("dashboard-section");
    
    let sentimentChartInstance = null;

    
    // Load past analyses as soon as the page opens
    loadHistory();

    form.addEventListener("submit", async function (event) {
        event.preventDefault();  // stop native page reload

        const youtubeUrl = urlInput.value.trim();

        // Reset UI state before starting a new analysis
        hideElement(errorMessage);
        hideElement(dashboardSection);
        showElement(loadingState);

        try {
            const response = await fetch("/analyze", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ url: youtubeUrl })
            });

            const data = await response.json();

            if (!response.ok) {
                // Backend returned an error status (400, 404, 502, etc.)
                showError(data.error || "Something went wrong. Please try again.");
                return;
            }

            populateDashboard(data);
            loadHistory();  // refresh history since a new analysis was just saved

        } catch (err) {
            // Network failure, server not running, etc.
            console.error("Analyze request failed:", err);
            showError("Could not reach the server. Please check your connection and try again.");
        } finally {
            hideElement(loadingState);
        }
    });

    function showError(message) {
        errorMessage.textContent = message;
        showElement(errorMessage);
    }

    function showElement(el) {
        el.classList.remove("hidden");
    }

    function hideElement(el) {
        el.classList.add("hidden");
    }

    function populateDashboard(data) {
        // Video info bar
        document.getElementById("video-thumbnail").src = data.thumbnail;
        document.getElementById("video-title").textContent = data.title;
        document.getElementById("video-channel").textContent = data.channel_name;
        document.getElementById("video-published").textContent =
            "Published: " + new Date(data.published_date).toLocaleDateString();
        document.getElementById("video-views").textContent =
            "Views: " + Number(data.view_count).toLocaleString();

        // Stat cards
        document.getElementById("stat-total-comments").textContent = data.total_comments_analyzed;
        document.getElementById("stat-overall-sentiment").textContent =
            capitalize(data.sentiment_summary.overall_sentiment);
        document.getElementById("stat-processing-time").textContent =
            data.processing_time_seconds + "s";
        document.getElementById("stat-positive-percent").textContent =
            data.sentiment_summary.positive_percent + "%";
        // Render the sentiment chart
        renderSentimentChart(data.sentiment_summary);
        // Keywords
        const keywordsContainer = document.getElementById("keywords-container");
        keywordsContainer.innerHTML = "";  // clear placeholder
        data.keywords.forEach(function (kw) {
            const tag = document.createElement("span");
            tag.className = "bg-blue-50 text-blue-700 text-sm px-3 py-1 rounded-full";
            tag.textContent = kw.keyword;
            keywordsContainer.appendChild(tag);
        });

        // AI Insights
        document.getElementById("insight-summary").textContent = data.insights.summary;
        document.getElementById("insight-recommendation").textContent = data.insights.final_recommendation;

        fillList("positive-points-list", data.insights.top_positive_points);
        fillList("negative-points-list", data.insights.top_negative_points);

        showElement(dashboardSection);
    }
        function renderSentimentChart(sentimentSummary) {
        const canvas = document.getElementById("sentiment-chart");
        const ctx = canvas.getContext("2d");

        // Destroy the previous chart instance if one exists,
        // otherwise Chart.js will error on re-analysis.
        if (sentimentChartInstance) {
            sentimentChartInstance.destroy();
        }

        sentimentChartInstance = new Chart(ctx, {
            type: "pie",
            data: {
                labels: ["Positive", "Neutral", "Negative"],
                datasets: [{
                    data: [
                        sentimentSummary.positive_percent,
                        sentimentSummary.neutral_percent,
                        sentimentSummary.negative_percent
                    ],
                    backgroundColor: [
                        "#16a34a",  // green-600, matches the stat card
                        "#9ca3af",  // gray-400
                        "#dc2626"   // red-600
                    ],
                    borderWidth: 0
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    legend: {
                        position: "bottom"
                    },
                    tooltip: {
                        callbacks: {
                            label: function (context) {
                                return context.label + ": " + context.raw + "%";
                            }
                        }
                    }
                }
            }
        });
    }
    function fillList(elementId, items) {
        const list = document.getElementById(elementId);
        list.innerHTML = "";  // clear placeholder

        if (!items || items.length === 0) {
            const li = document.createElement("li");
            li.textContent = "No points available.";
            list.appendChild(li);
            return;
        }

        items.forEach(function (point) {
            const li = document.createElement("li");
            li.textContent = point;
            list.appendChild(li);
        });
    }

    async function loadHistory() {
        const historyContainer = document.getElementById("history-container");

        try {
            const response = await fetch("/history");
            const data = await response.json();

            historyContainer.innerHTML = "";  // clear existing content

            if (!data.history || data.history.length === 0) {
                historyContainer.innerHTML = '<p class="text-gray-400 text-sm">No past analyses yet.</p>';
                return;
            }

            data.history.forEach(function (item) {
                const row = document.createElement("div");
                row.className = "flex items-center justify-between border-b border-gray-100 pb-2";
                row.innerHTML = `
                    <div class="flex items-center gap-3">
                        <img src="${item.thumbnail}" class="w-16 h-10 object-cover rounded">
                        <div>
                            <p class="text-sm font-medium text-gray-900">${item.title}</p>
                            <p class="text-xs text-gray-500">${item.channel_name}</p>
                        </div>
                    </div>
                    <span class="text-xs font-medium text-gray-600">${item.sentiment_summary.overall_sentiment}</span>
                `;
                historyContainer.appendChild(row);
            });

        } catch (err) {
            console.error("Failed to load history:", err);
        }
    }

    function capitalize(str) {
        return str.charAt(0).toUpperCase() + str.slice(1);
    }
});