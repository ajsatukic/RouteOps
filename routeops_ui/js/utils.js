
function formatTime(minutes) {
    const total = Math.round(minutes);
    const hours = String(Math.floor(total / 60)).padStart(2, "0");
    return hours + ":" + String(total % 60).padStart(2, "0");
}

function number(value) {
    return new Intl.NumberFormat("de-DE", { maximumFractionDigits: 2 }).format(value);
}
function iconImage(name, className = "") {
    const icon = document.createElement("img");
    icon.src = "/ui/icons/" + name + ".svg";
    icon.alt = "";
    icon.className = className;
    return icon;
}
function vehicleLabel(type) {
    return {van: "Kombi", truck: "Kamion"}[type] ?? type;
}
function formatMetric(value) {
    return new Intl.NumberFormat("de-DE", {minimumFractionDigits:2, maximumFractionDigits:2}).format(value);
}

export { formatTime, number, iconImage, vehicleLabel, formatMetric };
