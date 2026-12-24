const pages = ["dashboard", "verification", "honeypot", "games", "moderation", "deploy", "checklist"];

function show(id) {
  pages.forEach((p) => {
    const el = document.getElementById("page-" + p);
    if (el) el.classList.toggle("hidden", p !== id);
  });
  document.querySelectorAll(".nav button").forEach((btn) => {
    btn.classList.toggle("active", btn.dataset.page === id);
  });
  const title = document.getElementById("page-title");
  const map = {
    dashboard: "Dashboard",
    verification: "Voice Verification",
    honeypot: "Honeypot",
    games: "Games & Economy",
    moderation: "Moderation",
    deploy: "Deploy & Secrets",
    checklist: "Admin Checklist",
  };
  if (title) title.textContent = map[id] || "Admin";
  history.replaceState(null, "", "#" + id);
  // persist checklist
  saveChecks();
}

function loadChecks() {
  try {
    const data = JSON.parse(localStorage.getItem("lunar_admin_checks") || "{}");
    document.querySelectorAll(".checklist input[type=checkbox]").forEach((cb) => {
      if (data[cb.id]) cb.checked = true;
    });
  } catch (e) {}
}

function saveChecks() {
  const data = {};
  document.querySelectorAll(".checklist input[type=checkbox]").forEach((cb) => {
    data[cb.id] = cb.checked;
  });
  localStorage.setItem("lunar_admin_checks", JSON.stringify(data));
}

function copyText(text) {
  navigator.clipboard.writeText(text).then(() => {
    const t = document.getElementById("toast");
    if (!t) return;
    t.textContent = "Copied";
    t.classList.remove("hidden");
    setTimeout(() => t.classList.add("hidden"), 1200);
  });
}

document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll(".nav button").forEach((btn) => {
    btn.addEventListener("click", () => show(btn.dataset.page));
  });
  document.querySelectorAll(".checklist input").forEach((cb) => {
    cb.addEventListener("change", saveChecks);
  });
  loadChecks();
  const hash = (location.hash || "#dashboard").slice(1);
  show(pages.includes(hash) ? hash : "dashboard");
});
