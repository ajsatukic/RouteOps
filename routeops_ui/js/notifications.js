
const noticeIcons = {
    info: "M12 11v6 M12 7v.4",
    success: "M7 12l3 3 7-7",
    warning: "M12 7v6 M12 17v.4",
    error: "M8.5 8.5l7 7 M15.5 8.5l-7 7"
};

function setStatus(element, message, kind = "info") {
    element.replaceChildren();
    if (!message) return;
    element.dataset.notice = kind;
    const icon = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    icon.setAttribute("viewBox", "0 0 24 24");
    icon.setAttribute("aria-hidden", "true");
    icon.innerHTML = '<circle cx="12" cy="12" r="9.5"/><path d="' + noticeIcons[kind] + '"/>';
    element.append(icon, document.createTextNode(message));
}
function notify(message, kind = "info") {
    const stack = document.getElementById("toast-stack");
    stack.querySelector('[data-notice="' + kind + '"]')?.remove();
    const card = document.createElement("div");
    card.className = "route-toast";
    card.setAttribute("role", kind === "error" ? "alert" : "status");
    setStatus(card, message, kind);
    const close = document.createElement("button");
    close.type = "button";
    close.setAttribute("aria-label", "Zatvori obavijest");
    close.textContent = "×";
    close.onclick = () => card.remove();
    const timer = document.createElement("span");
    timer.className = "toast-time";
    timer.addEventListener("animationend", () => card.remove());
    card.append(close, timer);
    stack.prepend(card);
}

export { setStatus, notify };
