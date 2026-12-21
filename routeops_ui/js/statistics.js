import { stats } from "./elements.js";
import { iconImage } from "./utils.js";

const statIcons = {
    markets: "building-storefront", vehicles: "truck",
    distance: "arrow-trending-up", cost: "banknotes"
};
function addStat(label, value, kind, detail = "") {
    const stat = document.createElement("div");
    stat.className = "stat stat-" + kind;
    const caption = document.createElement("span");
    caption.textContent = label;
    const amount = document.createElement("strong");
    amount.textContent = value;
    stat.append(iconImage(statIcons[kind], "stat-icon"), caption, amount);
    if (detail) {
        const note = document.createElement("small");
        note.textContent = detail;
        stat.append(note);
    }
    stats.append(stat);
}

export { addStat };
