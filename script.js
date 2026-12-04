
// RIVALS AI website settings
const DEMO_VIDEO_URL = "https://drive.google.com/file/d/1lH7JdqYe3bMHe1IECnia3NbgyeT7LIJo/view?usp=drive_link";

// Footer year
const yearElement = document.getElementById("year");
if (yearElement) {
  yearElement.textContent = new Date().getFullYear();
}

// Mobile navigation
const menuToggle = document.getElementById("menuToggle");
const mainNav = document.getElementById("mainNav");

if (menuToggle && mainNav) {
  menuToggle.addEventListener("click", () => {
    const isOpen = mainNav.classList.toggle("open");
    menuToggle.setAttribute("aria-expanded", String(isOpen));
  });

  mainNav.querySelectorAll("a").forEach(link => {
    link.addEventListener("click", () => {
      mainNav.classList.remove("open");
      menuToggle.setAttribute("aria-expanded", "false");
    });
  });
}

// Demo video
const videoLink = document.getElementById("videoLink");
const videoHint = document.getElementById("videoHint");

if (videoLink && videoHint) {
  if (DEMO_VIDEO_URL.trim()) {
    videoLink.href = DEMO_VIDEO_URL;
    videoHint.textContent =
      "Opens the RIVALS AI demonstration video in a new tab.";
  }
}

// DARK MODE
const themeToggle = document.getElementById("themeToggle");

function applyTheme(theme) {
  document.body.classList.toggle("dark-mode", theme === "dark");

  if (themeToggle) {
    themeToggle.textContent =
      theme === "dark" ? "☀️ Light" : "🌙 Dark";

    themeToggle.setAttribute(
      "aria-label",
      theme === "dark"
        ? "Switch to light mode"
        : "Switch to dark mode"
    );
  }
}

// Restore saved theme
let savedTheme = "light";

try {
  savedTheme = localStorage.getItem("rivalsTheme") || "light";
} catch (error) {
  savedTheme = "light";
}

applyTheme(savedTheme);

// Switch themes
if (themeToggle) {
  themeToggle.addEventListener("click", () => {
    const newTheme = document.body.classList.contains("dark-mode")
      ? "light"
      : "dark";

    applyTheme(newTheme);

    try {
      localStorage.setItem("rivalsTheme", newTheme);
    } catch (error) {
      // Theme still works for this visit.
    }
  });
}
// SIMPLY_AI - Progressive Web App
if ("serviceWorker" in navigator) {
  window.addEventListener("load", () => {
    navigator.serviceWorker.register("./sw.js")
      .then(() => console.log("SIMPLY_AI app ready"))
      .catch(error => console.error("Service worker error:", error));
  });
}
// SIMPLY_AI Screenshot Upload
const screenshotUpload = document.getElementById("screenshotUpload");
const screenshotPreview = document.getElementById("screenshotPreview");
const screenshotStatus = document.getElementById("screenshotStatus");

if (screenshotUpload && screenshotPreview && screenshotStatus) {
  screenshotUpload.addEventListener("change", () => {
    const file = screenshotUpload.files[0];

    if (!file) return;

    if (!file.type.startsWith("image/")) {
      screenshotStatus.textContent = "Please choose an image.";
      return;
    }

    screenshotPreview.src = URL.createObjectURL(file);
    screenshotPreview.hidden = false;
    screenshotStatus.textContent = "Image uploaded! Ready for analysis.";
  });
}


// SIMPLY_AI Screenshot Analysis Button
document.addEventListener("DOMContentLoaded", () => {
  const button = document.getElementById("analyseScreenshot");
  const results = document.getElementById("screenshotResults");
  const upload = document.getElementById("screenshotUpload");

  if (!button || !results || !upload) return;

  button.onclick = async () => {
    const file = upload.files[0];

    if (!file) {
      results.textContent = "Please upload a screenshot first.";
      return;
    }

    button.disabled = true;
    results.textContent = "Analysing screenshot... Please wait.";

    const formData = new FormData();
    formData.append("file", file);

    try {
      const response = await fetch(
        "https://rivals-ai-website.onrender.com/analyse",
        {
          method: "POST",
          body: formData
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Analysis failed.");
      }

      const safeAnalysis = String(data.analysis || "")
        .replace(/\\+\s*\r?\n/g, "\n")
        .replace(/\\+\*/g, "*")
        .replace(/\\+$/gm, "");

      const escapedAnalysis = safeAnalysis
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;");

      results.innerHTML = escapedAnalysis
        .replace(/\*\*(.*?)\*\*/g, "<strong>$1</strong>")
        .replace(/^\s*\*\s+/gm, "• ")
        .replace(/\n/g, "<br>");

    } catch (error) {
      results.textContent = "Analysis error: " + error.message;
    } finally {
      button.disabled = false;
    }
  };
});

