// Function to update the total price of the cart
function updateCartTotal() {
    let subtotal = 0;
    let tax = 5; // Assuming tax is fixed at $5
    let discount = 5; // Assuming discount is fixed at $5
  
    // Loop through each cart item and update the subtotal
    const cartItems = document.querySelectorAll('.cart-item');
    cartItems.forEach(item => {
      const price = parseFloat(item.getAttribute('data-price'));
      const quantity = parseInt(item.querySelector('.quantity-input').value);
      const totalPrice = price * quantity;
      
      // Update the total price for this item
      item.querySelector('.total').textContent = totalPrice.toFixed(2);
  
      // Add to the subtotal
      subtotal += totalPrice;
    });
  
    // Calculate the final total after tax and discount
    const finalTotal = subtotal + tax - discount;
  
    // Update the subtotal and final total in the cart summary
    document.getElementById('subtotal').textContent = `$${subtotal.toFixed(2)}`;
    document.getElementById('total').textContent = `$${finalTotal.toFixed(2)}`;
}
  
  // Function to handle the quantity change event
document.querySelectorAll('.quantity-input').forEach(input => {
    input.addEventListener('change', updateCartTotal); // Trigger when quantity changes
});
  
  // Call the function initially to set the correct totals
updateCartTotal();
  