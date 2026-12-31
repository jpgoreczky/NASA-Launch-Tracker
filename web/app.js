const exactPrecisions = ["Second", "Minute", "Hour", null];

function formatDate(net, precision) {
    const date = new Date(net);

    // Exact times are shown in Florida time
    if (exactPrecisions.includes(precision)) {
        return date.toLocaleString("en-US", { timeZone: "America/New_York" });
    }

    // Rough dates are saved as midnight UTC, so they stay in UTC
    if (precision === "Day") {
        return date.toLocaleDateString("en-US", {
            month: "long", day: "numeric", year: "numeric", timeZone: "UTC",
        });
    }

    if (precision === "Month") {
        return date.toLocaleDateString("en-US", {
            month: "long", year: "numeric", timeZone: "UTC",
        });
    }

    // Anything else, such as "Quarter 1 2027"
    return `${precision} ${date.getUTCFullYear()}`;
}

function formatCountdown(net) {
    const ms = new Date(net) - new Date();
    const hours = Math.floor(ms / (1000 * 60 * 60));
    const days = Math.floor(hours / 24);

    return `${days} days, ${hours % 24} hours`;
}

function makeCard(launch) {
    const card = document.createElement("li");

    const title = document.createElement("h2");
    title.textContent = launch.name;
    card.appendChild(title);

    const date = document.createElement("p");
    date.textContent = formatDate(launch.net, launch.net_precision);
    card.appendChild(date);

    if (exactPrecisions.includes(launch.net_precision)) {
        const countdown = document.createElement("p");
        countdown.className = "countdown";
        countdown.textContent = formatCountdown(launch.net);
        card.appendChild(countdown);
    }
    
    // The pad can be missing for launches that aren't fully planned
    const pad = document.createElement("p");
    if (launch.pad === null) {
        pad.textContent = "Pad unknown";
    } else {
        pad.textContent = `Pad: ${launch.pad}`;
    }
    card.appendChild(pad);

    // Check for null, not just false, because 0 is a real score
    const risk = document.createElement("p");
    if (launch.scrub_risk === null) {
        risk.textContent = "Too early to score";
    } else {
        risk.textContent = `Scrub risk: ${launch.scrub_risk}`;
    }
    card.appendChild(risk);

    // Launches more than 7 days away have no forecast yet
    const weather = document.createElement("p");
    if (launch.summary === null) {
        weather.textContent = "No forecast yet";
    } else {
        weather.textContent = `${launch.summary}, ${launch.precip_pct}% rain, ${launch.wind_mph} mph wind`;
    }
    card.appendChild(weather);

    return card;
}

async function showLaunches() {
    const list = document.getElementById("launches");

    try{
        const response = await fetch("/launches");
        if (!response.ok) {
            throw new Error (`Server error ${response.status}`);
        }

        const launches = await response.json();
        
        for (const launch of launches) {
        list.appendChild(makeCard(launch));
        }
    } catch(error) {
        console.error(error);
        list.textContent = "Couldn't load the launches. Try again soon.";
    }
}

async function showDelays() {
    const chart = document.getElementById("delays");

    try{
        const response = await fetch("/delays");
        if (!response.ok) {
            throw new Error (`Server error ${response.status}`);
        }

        const delays = await response.json();

        if (delays.length === 0) {
            chart.textContent = "No delays yet";
            return;
        }
        const most = delays[0].times_moved;
        
        for (const delay of delays) {
        const label = document.createElement("p");
        label.textContent = `${delay.name}: ${delay.times_moved}`;
        chart.appendChild(label);

        const bar = document.createElement("div");
        bar.className = "bar";
        bar.style.width = `${(delay.times_moved / most) * 100}%`;
        chart.appendChild(bar);
        }
    } catch(error) {
        console.error(error);
        chart.textContent = "Couldn't load the delays. Try again soon.";
    }
}

showLaunches();
showDelays();