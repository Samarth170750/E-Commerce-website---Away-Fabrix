document.addEventListener("DOMContentLoaded", () => {
    // Select all buttons and anchor tags in the document
    const elements = document.querySelectorAll("button, a");

    // Check if the user has been redirected to a page after submitting the form
    if (window.location.pathname === "/homepage") {
        // Re-enable all buttons and anchor tags after the page load
        elements.forEach((element) => {
            element.disabled = false;
            element.innerText = element.getAttribute("data-original-text") || "Submit"; // Reset to original text
        });
    } else {
        // Add event listener to each element
        elements.forEach((element) => {
            // Store the original text for later use
            if (!element.hasAttribute("data-original-text")) {
                element.setAttribute("data-original-text", element.innerText);
            }

            element.addEventListener("click", (event) => {
                // Prevent default behavior of the element (if necessary)
                event.preventDefault();
                
                // Find the form that the button or link belongs to (if any)
                const form = element.closest('form');
                
                // Disable the element after the first click
                element.disabled = true;

                // Change the element text to indicate processing
                element.innerText = "Processing...";

                // If it is a button, submit the form
                if (form && element.tagName.toLowerCase() === 'button') {
                    form.submit();
                } else if (element.tagName.toLowerCase() === 'a') {
                    // Handle the link by redirecting after a delay if needed
                    window.location.href = element.getAttribute("href");
                }

                // Handle re-enabling of the element if user navigates back
                // (This re-enables buttons and links upon navigating back to the page)
                window.addEventListener('pageshow', () => {
                    element.disabled = false;
                    element.innerText = element.getAttribute("data-original-text"); // Reset to original text
                });
            });
        });
    }
});
