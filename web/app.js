async function showLaunches() {
  const response = await fetch("/launches");
  const launches = await response.json();

  const list = document.getElementById("launches");
  for (const launch of launches) {
    const item = document.createElement("li");
    item.textContent = launch.name;
    list.appendChild(item);
  }
}

showLaunches();