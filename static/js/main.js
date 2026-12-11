document.addEventListener("DOMContentLoaded", function () {

    const navLinks = document.querySelectorAll(".nav-link[data-page]");
    const pages = document.querySelectorAll(".page");

    const breadcrumbPage = document.getElementById("breadcrumbPage");
    const currentDate = document.getElementById("currentDate");
    const sidebar = document.getElementById("sidebar");
    const menuToggle = document.getElementById("menuToggle");
    const overlay = document.getElementById("overlay");


    // Page navigation

    const pageTitles = {
        dashboard: "Dashboard",
        machines: "Vending Machines",
        inventory: "Inventory",
        analytics: "Analytics",
        maintenance: "Maintenance",
        settings: "Settings"
    };


    function showPage(pageId, updateUrl = true) {

        const selectedPage = document.getElementById(pageId);

        if (!selectedPage || !Object.hasOwn(pageTitles, pageId)) {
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

        document.title = pageTitles[pageId] + " | VBox Management";

        if (updateUrl) {

            const url = new URL(window.location.href);

            if (pageId === "dashboard") {
                url.searchParams.delete("page");
            } else {
                url.searchParams.set("page", pageId);
            }

            window.history.replaceState(null, "", url);

        }

        closeMenu();

        window.scrollTo(0, 0);

    }


    navLinks.forEach(function (link) {

        link.addEventListener("click", function () {
            showPage(this.dataset.page);
        });

    });


    document.querySelectorAll("[data-target]")
        .forEach(function (button) {

            button.addEventListener("click", function () {
                showPage(this.dataset.target);
            });

        });


    // Mobile navigation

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


    // Current date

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


    // Stock indicators

    document.querySelectorAll("[data-stock]")
        .forEach(function (element) {

            const stock = Number(element.dataset.stock);

            const percentage = Number.isFinite(stock)
                ? Math.max(0, Math.min(100, stock))
                : 0;

            element.style.width = percentage + "%";

        });


    // Machine search and filtering

    const machineSearch = document.getElementById("machineSearch");

    const machineStatusFilter =
        document.getElementById("machineStatusFilter");

    const resetMachineFilters =
        document.getElementById("resetMachineFilters");

    const machineRows =
        document.querySelectorAll(".machine-row");

    const machineResultCount =
        document.getElementById("machineResultCount");

    const machineEmptyRow =
        document.getElementById("machineEmptyRow");


    function filterMachines() {

        const searchValue =
            machineSearch.value.trim().toLowerCase();

        const selectedStatus = machineStatusFilter.value;

        let visibleCount = 0;

        machineRows.forEach(function (row) {

            const searchableText = [
                row.dataset.code,
                row.dataset.name,
                row.dataset.location
            ].join(" ").toLowerCase();

            const matchesSearch =
                searchableText.includes(searchValue);

            const matchesStatus =
                selectedStatus === "" ||
                row.dataset.status === selectedStatus;

            const visible =
                matchesSearch && matchesStatus;

            row.hidden = !visible;

            if (visible) {
                visibleCount++;
            }

        });

        machineResultCount.textContent = visibleCount;

        machineEmptyRow.hidden = visibleCount !== 0;

    }


    if (machineSearch && machineStatusFilter) {

        machineSearch.addEventListener(
            "input",
            filterMachines
        );

        machineStatusFilter.addEventListener(
            "change",
            filterMachines
        );

        resetMachineFilters.addEventListener(
            "click",
            function () {

                machineSearch.value = "";
                machineStatusFilter.value = "";

                filterMachines();

            }
        );

        filterMachines();

    }


    // Machine modal

    const machineModal = document.getElementById("machineModal");
    const machineForm = document.getElementById("machineForm");

    const addMachineButton =
        document.getElementById("addMachineButton");

    const closeMachineModal =
        document.getElementById("closeMachineModal");

    const cancelMachineModal =
        document.getElementById("cancelMachineModal");

    const machineModalTitle =
        document.getElementById("machineModalTitle");

    const machineModalDescription =
        document.getElementById("machineModalDescription");

    const machineCode = document.getElementById("machineCode");
    const machineName = document.getElementById("machineName");
    const machineLocation = document.getElementById("machineLocation");
    const machineStatus = document.getElementById("machineStatus");


    function openAddModal() {

        machineForm.reset();

        machineForm.action = machineForm.dataset.addUrl;

        machineModalTitle.textContent = "Add Machine";

        machineModalDescription.textContent =
            "Register a new vending machine.";

        machineStatus.value = "Online";

        machineModal.showModal();

        machineCode.focus();

    }


    function openEditModal(button) {

        machineForm.reset();

        machineForm.action = button.dataset.url;

        machineModalTitle.textContent = "Edit Machine";

        machineModalDescription.textContent =
            "Update vending machine information.";

        machineCode.value = button.dataset.code;
        machineName.value = button.dataset.name;
        machineLocation.value = button.dataset.location;
        machineStatus.value = button.dataset.status;

        machineModal.showModal();

        machineCode.focus();

    }


    function closeModal() {

        if (machineModal.open) {
            machineModal.close();
        }

    }


    if (machineModal && machineForm) {

        addMachineButton.addEventListener(
            "click",
            openAddModal
        );

        closeMachineModal.addEventListener(
            "click",
            closeModal
        );

        cancelMachineModal.addEventListener(
            "click",
            closeModal
        );

        document.querySelectorAll(".edit-machine")
            .forEach(function (button) {

                button.addEventListener("click", function () {
                    openEditModal(this);
                });

            });

    }


    // Delete confirmation

    document.querySelectorAll(".delete-machine-form")
        .forEach(function (form) {

            form.addEventListener("submit", function (event) {

                const machineCode = this.dataset.code;

                const confirmed = window.confirm(
                    "Delete machine " + machineCode + "?\n\n" +
                    "This action cannot be undone."
                );

                if (!confirmed) {
                    event.preventDefault();
                }

            });

        });


    // Inventory search and filtering

    const inventorySearch =
        document.getElementById("inventorySearch");

    const inventoryMachineFilter =
        document.getElementById("inventoryMachineFilter");

    const inventoryStatusFilter =
        document.getElementById("inventoryStatusFilter");

    const resetInventoryFilters =
        document.getElementById("resetInventoryFilters");

    const inventoryRows =
        document.querySelectorAll(".inventory-row");

    const inventoryResultCount =
        document.getElementById("inventoryResultCount");

    const inventoryEmptyRow =
        document.getElementById("inventoryEmptyRow");


    function filterInventory() {

        const searchValue =
            inventorySearch.value.trim().toLowerCase();

        const selectedMachine = inventoryMachineFilter.value;
        const selectedStatus = inventoryStatusFilter.value;

        let visibleCount = 0;

        inventoryRows.forEach(function (row) {

            const searchableText = [
                row.dataset.name,
                row.dataset.code
            ].join(" ").toLowerCase();

            const matchesSearch =
                searchableText.includes(searchValue);

            const matchesMachine =
                selectedMachine === "" ||
                row.dataset.machine === selectedMachine;

            const matchesStatus =
                selectedStatus === "" ||
                row.dataset.status === selectedStatus;

            const visible =
                matchesSearch &&
                matchesMachine &&
                matchesStatus;

            row.hidden = !visible;

            if (visible) {
                visibleCount++;
            }

        });

        inventoryResultCount.textContent = visibleCount;

        inventoryEmptyRow.hidden = visibleCount !== 0;

    }


    if (
        inventorySearch &&
        inventoryMachineFilter &&
        inventoryStatusFilter
    ) {

        inventorySearch.addEventListener(
            "input",
            filterInventory
        );

        inventoryMachineFilter.addEventListener(
            "change",
            filterInventory
        );

        inventoryStatusFilter.addEventListener(
            "change",
            filterInventory
        );

        resetInventoryFilters.addEventListener(
            "click",
            function () {

                inventorySearch.value = "";
                inventoryMachineFilter.value = "";
                inventoryStatusFilter.value = "";

                filterInventory();

            }
        );

        filterInventory();

    }


    // Inventory modal

    const inventoryModal =
        document.getElementById("inventoryModal");

    const inventoryForm =
        document.getElementById("inventoryForm");

    const inventoryQuantity =
        document.getElementById("inventoryQuantity");

    const inventoryCapacity =
        document.getElementById("inventoryCapacity");

    const inventoryProductName =
        document.getElementById("inventoryProductName");

    const inventoryMachineName =
        document.getElementById("inventoryMachineName");

    const closeInventoryModal =
        document.getElementById("closeInventoryModal");

    const cancelInventoryModal =
        document.getElementById("cancelInventoryModal");

    const refillInventoryButton =
        document.getElementById("refillInventoryButton");


    function openInventoryModal(button) {

        inventoryForm.reset();

        inventoryForm.action = button.dataset.url;

        inventoryProductName.textContent = button.dataset.name;

        inventoryMachineName.textContent = button.dataset.code;

        inventoryQuantity.value = button.dataset.quantity;

        inventoryQuantity.max = button.dataset.capacity;

        inventoryCapacity.textContent = button.dataset.capacity;

        inventoryModal.showModal();

        inventoryQuantity.focus();

    }


    function hideInventoryModal() {

        if (inventoryModal.open) {
            inventoryModal.close();
        }

    }


    if (inventoryModal && inventoryForm) {

        document.querySelectorAll(".edit-inventory")
            .forEach(function (button) {

                button.addEventListener("click", function () {
                    openInventoryModal(this);
                });

            });

        closeInventoryModal.addEventListener(
            "click",
            hideInventoryModal
        );

        cancelInventoryModal.addEventListener(
            "click",
            hideInventoryModal
        );

        refillInventoryButton.addEventListener(
            "click",
            function () {

                inventoryQuantity.value =
                    inventoryQuantity.max;

            }
        );

    }


    // Revenue chart

    document.querySelectorAll("[data-chart-height]")
        .forEach(function (bar) {

            const value = Number(bar.dataset.chartHeight);

            const height = Number.isFinite(value)
                ? Math.max(0, Math.min(100, value))
                : 0;

            bar.style.height = height + "%";

        });


    // Product ranking

    document.querySelectorAll("[data-ranking-width]")
        .forEach(function (bar) {

            const value = Number(bar.dataset.rankingWidth);

            const width = Number.isFinite(value)
                ? Math.max(0, Math.min(100, value))
                : 0;

            bar.style.width = width + "%";

        });


    // Sales history search

    const salesSearch =
        document.getElementById("salesSearch");

    const resetSalesSearch =
        document.getElementById("resetSalesSearch");

    const salesRows =
        document.querySelectorAll(".sales-row");

    const salesResultCount =
        document.getElementById("salesResultCount");

    const salesEmptyRow =
        document.getElementById("salesEmptyRow");


    function filterSales() {

        const searchValue =
            salesSearch.value.trim().toLowerCase();

        let visibleCount = 0;

        salesRows.forEach(function (row) {

            const text = row.textContent.toLowerCase();

            const visible = text.includes(searchValue);

            row.hidden = !visible;

            if (visible) {
                visibleCount++;
            }

        });

        salesResultCount.textContent = visibleCount;

        salesEmptyRow.hidden = visibleCount !== 0;

    }


    if (
        salesSearch &&
        resetSalesSearch &&
        salesResultCount &&
        salesEmptyRow
    ) {

        salesSearch.addEventListener(
            "input",
            filterSales
        );

        resetSalesSearch.addEventListener(
            "click",
            function () {

                salesSearch.value = "";

                filterSales();

            }
        );

        filterSales();

    }


    // Notifications

    document.querySelectorAll(".notification-close")
        .forEach(function (button) {

            button.addEventListener("click", function () {

                this.closest(".notification").remove();

            });

        });


    // Initialize application

    displayCurrentDate();

    const params =
        new URLSearchParams(window.location.search);

    const initialPage = params.get("page");

    if (
        initialPage &&
        Object.hasOwn(pageTitles, initialPage)
    ) {

        showPage(initialPage, false);

    } else {

        showPage("dashboard", false);

    }

    console.log("VBox Management System initialized");
    console.log("Version: 0.8");

});