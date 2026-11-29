document.addEventListener("DOMContentLoaded", function () {

    const navLinks = document.querySelectorAll(".nav-link");
    const pages = document.querySelectorAll(".page");

    const breadcrumbPage = document.getElementById("breadcrumbPage");
    const currentDate = document.getElementById("currentDate");

    const sidebar = document.getElementById("sidebar");
    const menuToggle = document.getElementById("menuToggle");
    const overlay = document.getElementById("overlay");

    const pageTitles = {
        dashboard: "Dashboard",
        machines: "Vending Machines",
        inventory: "Inventory",
        analytics: "Analytics",
        maintenance: "Maintenance",
        settings: "Settings"
    };

    function showPage(pageId) {

        const selectedPage = document.getElementById(pageId);

        if (!selectedPage || !pageTitles[pageId]) {
            return;
        }

        pages.forEach(function (page) {
            page.classList.remove("active");
        });

        navLinks.forEach(function (link) {
            link.classList.remove("active");
            link.removeAttribute("aria-current");
        });

        selectedPage.classList.add("active");

        const selectedLink = document.querySelector(
            '.nav-link[data-page="' + pageId + '"]'
        );

        if (selectedLink) {
            selectedLink.classList.add("active");
            selectedLink.setAttribute("aria-current", "page");
        }

        breadcrumbPage.textContent = pageTitles[pageId];

        document.title =
            pageTitles[pageId] + " | VBox Management";

        closeMenu();

        window.scrollTo(0, 0);
    }

    navLinks.forEach(function (link) {

        link.addEventListener("click", function () {

            const pageId = this.dataset.page;

            showPage(pageId);

        });

    });

    const targetButtons = document.querySelectorAll("[data-target]");

    targetButtons.forEach(function (button) {

        button.addEventListener("click", function () {

            showPage(this.dataset.target);

        });

    });

    function openMenu() {

        sidebar.classList.add("open");
        overlay.classList.add("active");

        menuToggle.setAttribute("aria-expanded", "true");
    }

    function closeMenu() {

        sidebar.classList.remove("open");
        overlay.classList.remove("active");

        menuToggle.setAttribute("aria-expanded", "false");
    }

    menuToggle.addEventListener("click", function () {

        if (sidebar.classList.contains("open")) {
            closeMenu();
        } else {
            openMenu();
        }

    });

    overlay.addEventListener("click", closeMenu);

    document.addEventListener("keydown", function (event) {

        if (event.key === "Escape") {
            closeMenu();
        }

    });

    window.addEventListener("resize", function () {

        if (window.innerWidth > 800) {
            closeMenu();
        }

    });

    function displayCurrentDate() {

        const today = new Date();

        const options = {
            year: "numeric",
            month: "short",
            day: "numeric"
        };

        currentDate.textContent =
            today.toLocaleDateString("en-GB", options);
    }

    displayCurrentDate();

    showPage("dashboard");

    console.log("VBox Management System initialized");
    console.log("Version: 0.2");

});