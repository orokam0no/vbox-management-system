document.addEventListener("DOMContentLoaded", function () {

    const password = document.getElementById("password");

    const togglePassword = document.getElementById(
        "togglePassword"
    );

    const icon = togglePassword.querySelector("i");

    togglePassword.addEventListener("click", function () {

        const isHidden = password.type === "password";

        password.type = isHidden ? "text" : "password";

        icon.classList.toggle("bi-eye", !isHidden);

        icon.classList.toggle("bi-eye-slash", isHidden);

        togglePassword.setAttribute(
            "aria-label",
            isHidden ? "Hide password" : "Show password"
        );

        togglePassword.setAttribute(
            "aria-pressed",
            String(isHidden)
        );

    });

    console.log("VBox authentication initialized");

});