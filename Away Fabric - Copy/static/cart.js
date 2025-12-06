// Update the total price for a single row
function updateTotal(inputElement) {
  const row = inputElement.closest('tr'); // Find the row of the cart item
  const price = parseFloat(row.getAttribute('data-price')) || 0; // Get the product price
  const discountPrice = parseFloat(
    row.querySelector('td:nth-child(5)').textContent.replace('$', '') || 0
  ); // Parse the discount price, default to 0 if empty
  const quantity = parseInt(inputElement.value) || 1; // Get the quantity, default to 1

  // Calculate the total price for the row
  const totalPrice = (price - discountPrice) * quantity;
  row.querySelector('.total').textContent = totalPrice.toFixed(2); // Update the row total

  updateCartSummary(); // Recalculate the cart summary
}

// Update the cart summary (subtotal)
function updateCartSummary() {
  let subtotal = 0;

  // Loop through all total elements and calculate the subtotal
  document.querySelectorAll('.total').forEach((totalElement) => {
      subtotal += parseFloat(totalElement.textContent) || 0;
  });

  // Update the total amount in the cart summary
  document.getElementById('total').textContent = `$${subtotal.toFixed(2)}`;
}

// Remove a product from the cart
function removeProduct(button) {
  const row = button.closest('tr');
  const productId = button.previousElementSibling.value;

  fetch('/delete_cart', {
      method: 'POST',
      headers: {
          'Content-Type': 'application/json',
      },
      body: JSON.stringify({ product_id: productId }),
  })
  .then((response) => {
      if (response.ok) {
          row.remove(); // Remove the row from the table
          updateCartSummary(); // Recalculate the summary
          location.reload(); // Reload the page to reflect the changes
      } else {
          console.error('Failed to remove product');
      }
  })
  .catch((error) => {
      console.error('Error:', error);
  });
}

// Proceed to checkout
function proceedToCheckout() {
  const cartItems = [];
  document.querySelectorAll('.cart-item').forEach((row) => {
      const productId = row.querySelector('input[name="product_id"]').value;
      const quantity = row.querySelector('.quantity-input').value;
      const size = row.querySelector('td:nth-child(2)').textContent.trim();
      cartItems.push({
          product_id: productId,
          quantity: parseInt(quantity),
          size: size,
      });
  });

  const total = document.getElementById('total').textContent.replace('$', '').trim();

  fetch('/place_order', {
      method: 'POST',
      headers: {
          'Content-Type': 'application/json',
      },
      body: JSON.stringify({ cart: cartItems, total: total }),
  })
  .then((response) => {
      if (response.ok) {
          window.location.href = '/customer_detail';
      } else {
          console.error('Failed to place order');
      }
  })
  .catch((error) => {
      console.error('Error:', error);
  });
}

// Update cart summary on page load
document.addEventListener('DOMContentLoaded', updateCartSummary);

// Prevent 'Enter' key from triggering any unwanted form submission or action
function preventEnter(event) {
  if (event.key === 'Enter') {
      event.preventDefault(); // Prevent form submission or any default action
  }
}
