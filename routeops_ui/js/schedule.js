import { schedule, routeDetail } from "./elements.js";
import { formatTime, number } from "./utils.js";

const waitButton = document.getElementById("toggle-wait");
waitButton.onclick = function () {
    const panel = document.getElementById("delivery-schedule");
    const hidden = panel.classList.toggle("hide-wait");
    waitButton.setAttribute("aria-pressed", String(!hidden));
};

function showSchedule(route, benchmark) {
    const time = benchmark ? number : formatTime;
    const start = route.start_minutes ?? route.start_time;
    const end = route.return_minutes ?? route.return_time;
    const unit = benchmark ? "" : " min";
    let totalWait = 0;
    schedule.replaceChildren();
    schedule.closest(".table-wrap").scrollTop = 0;

    for (const [index, stop] of route.schedule.entries()) {
        const row = schedule.insertRow();
        const location = row.insertCell();
        location.dataset.order = index + 1;
        location.textContent = stop.name;
        row.insertCell().textContent = time(stop.arrival_minutes);
        row.insertCell().textContent = stop.window_minutes.map(time).join(" do ");

        const wait = Math.max(0, stop.unloading_start_minutes - stop.arrival_minutes);
        totalWait += wait;
        const cell = row.insertCell();
        cell.className = "wait";
        const value = benchmark ? number(wait) : Math.round(wait);
        if (wait > 0) {
            const badge = document.createElement("mark");
            badge.textContent = value == 0 ? (benchmark ? "< 0,01" : "< 1 min") : value + unit;
            cell.append(badge);
        } else {
            cell.textContent = "0" + unit;
        }
        row.insertCell().textContent = time(stop.unloading_start_minutes);
        row.insertCell().textContent = time(stop.departure_minutes);
    }

    const minutes = Math.round(end - start);
    let duration = Math.floor(minutes / 60) + " h " + minutes % 60 + " min";
    if (minutes < 60) duration = minutes + " min";
    if (benchmark) duration = number(end - start);
    const waitText = benchmark ? number(totalWait) :
        (totalWait > 0 && totalWait < 0.5 ? "< 1 min" : Math.round(totalWait) + unit);
    document.getElementById("departure-time").textContent = time(start);
    document.getElementById("return-time").textContent = time(end);
    document.getElementById("trip-duration").textContent = duration;
    document.getElementById("wait-total").textContent = waitText;
    routeDetail.hidden = false;
}

export { showSchedule };
