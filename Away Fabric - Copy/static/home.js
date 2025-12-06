document.addEventListener('DOMContentLoaded', () => {
    // Get the search input element
    const searchInput = document.querySelector('.search-input');

    // Create a container for suggestions
    const searchSuggestions = document.createElement('div');
    searchSuggestions.className = 'suggestions';
    searchInput.parentNode.style.position = 'relative'; // Ensure the parent container has relative positioning
    searchInput.parentNode.appendChild(searchSuggestions);

    // Event listener for input changes
    searchInput.addEventListener('input', (event) => {
        const query = event.target.value.toLowerCase(); // Get the search query and convert to lowercase
        searchSuggestions.innerHTML = ''; // Clear previous suggestions

        // Check if query is not empty
        if (query.length > 0) {
            // Combine unique names and unique keywords, filter based on the query, and limit to 5 results
            const suggestions = [...unique_names, ...unique_keywords]
                .filter((item) => item.toLowerCase().includes(query)) // Filter matching items
                .slice(0, 5); // Limit to 5 suggestions

            // Loop through the filtered suggestions
            suggestions.forEach((suggestion) => {
                // Create a div element for each suggestion
                const suggestionItem = document.createElement('div');
                suggestionItem.className = 'suggestion-item';
                suggestionItem.textContent = suggestion;

                // Add click event to autofill the search input with the clicked suggestion
                suggestionItem.addEventListener('click', () => {
                    searchInput.value = suggestion; // Set the input value to the clicked suggestion
                    searchSuggestions.innerHTML = ''; // Clear the suggestions
                });

                // Append the suggestion item to the suggestions container
                searchSuggestions.appendChild(suggestionItem);
            });
        }
    });

    // Event listener to clear suggestions when input loses focus
    searchInput.addEventListener('blur', () => {
        setTimeout(() => {
            searchSuggestions.innerHTML = ''; // Delay clearing suggestions to allow click events
        }, 200);
    });

    const slides = document.querySelectorAll('#slideshow .slide'); // Select all slides
    let currentSlide = 0; // Track the currently active slide

    // Function to display a specific slide
    function showSlide(index) {
        slides.forEach((slide, i) => {
            slide.classList.remove('active'); // Remove active class from all slides
            if (i === index) {
                slide.classList.add('active'); // Add active class to the current slide
            }
        });
    }

    // Function to move to the next slide
    function nextSlide() {
        currentSlide = (currentSlide + 1) % slides.length; // Loop back to the first slide after the last one
        showSlide(currentSlide);
    }

    // Initialize slideshow
    showSlide(currentSlide); // Display the first slide
    setInterval(nextSlide, 3000); // Change slide every 3 seconds
});
