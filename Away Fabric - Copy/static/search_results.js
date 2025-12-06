document.addEventListener('DOMContentLoaded', function () {
    let page = 1;
    let hasMore = true;
    const productList = document.getElementById('product-list');
    const loadingIndicator = document.getElementById('loading');
    const searchInput = document.querySelector('.search-input');
    const searchSuggestions = document.querySelector('.suggestions');

    function loadMoreProducts() {
        if (!hasMore) return;

        loadingIndicator.style.display = 'block';
        const searchQuery = searchInput.value;

        fetch(`/product_search?searched=${encodeURIComponent(searchQuery)}&page=${page + 1}`, {
            headers: { 'X-Requested-With': 'XMLHttpRequest' }
        })
        .then(response => response.json())
        .then(data => {
            if (data.products.length > 0) {
                data.products.forEach(product => {
                    const productCard = document.createElement('a');
                    productCard.href = `/product?product_id=${product._id}`;
                    productCard.style.textDecoration = "none";
                    productCard.style.color = "inherit";

                    productCard.innerHTML = `
                        <div class="product-card">
                            <img src="/static/${product.images}" alt="${product.name}" style="max-width: 200px; max-height: 200px;">
                            <h4>${product.name}</h4>
                            <p><strong>Category:</strong> ${product.category}</p>
                            <p><strong>Subcategory:</strong> ${product.subcategory}</p>
                            <p class="price">₹${product.selling_price}</p>
                        </div>
                    `;
                    
                    productList.appendChild(productCard);
                });
                page++;
                hasMore = data.has_more;
            } else {
                hasMore = false;
            }
        })
        .finally(() => {
            loadingIndicator.style.display = 'none';
        });
    }

    window.addEventListener('scroll', () => {
        if (window.innerHeight + window.scrollY >= document.body.offsetHeight - 100) {
            loadMoreProducts();
        }
    });

    searchInput.addEventListener('input', (event) => {
        const query = event.target.value.toLowerCase();
        searchSuggestions.innerHTML = '';

        if (query.length > 0) {
            const suggestions = [...unique_names, ...unique_keywords]
                .filter(item => item && item.toLowerCase().includes(query))
                .slice(0, 5);

            if (suggestions.length > 0) {
                searchSuggestions.style.display = 'block';
                suggestions.forEach(suggestion => {
                    const suggestionItem = document.createElement('div');
                    suggestionItem.className = 'suggestion-item';
                    suggestionItem.textContent = suggestion;
                    
                    suggestionItem.addEventListener('click', () => {
                        searchInput.value = suggestion;
                        searchSuggestions.innerHTML = '';
                        searchSuggestions.style.display = 'none';
                    });
                    
                    searchSuggestions.appendChild(suggestionItem);
                });
            } else {
                searchSuggestions.style.display = 'none';
            }
        } else {
            searchSuggestions.style.display = 'none';
        }
    });

    searchInput.addEventListener('blur', () => {
        setTimeout(() => {
            searchSuggestions.innerHTML = '';
            searchSuggestions.style.display = 'none';
        }, 200);
    });
});