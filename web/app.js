async function showLaunches() {
  const response = await fetch("/launches");
  const launches = await response.json();

  const list = document.getElementById("launches");

  for (const launch of launches) {
    const card = document.createElement("li");

    const title = document.createElement("h2");
    title.textContent = launch.name;
    card.appendChild(title);

    const risk = document.createElement("p");
    if (launch.scrub_risk === null) {
        risk.textContent = "Too early to score";
    } else {
        risk.textContent = `Scrub Risk: ${launch.scrub_risk}`;
    }
    card.appendChild(risk);

    const pad = document.createElement("p");
    if (launch.pad === null) {
        pad.textContent = "Pad unknown";
    } else {
        pad.textContent = `Pad: ${launch.pad}`;
    }
    card.appendChild(pad);

    list.appendChild(card);
    }
}

showLaunches();