// Attach click event to Razorpay button
document.getElementById('rzp-button').onclick = function (e) {
    e.preventDefault(); // Prevent default button behavior
  
    const button = document.getElementById('rzp-button');
    button.disabled = true;
    button.innerText = "Processing...";
  
    // Get user input values
    const userName = document.getElementById('name').value;
    const userPhone = document.getElementById('phone').value;
    const userEmail = document.getElementById('email').value;
  
    // Validate inputs
    if (!userName || !userPhone) {
      alert("Please fill in your name and phone number.");
      button.disabled = false;
      button.innerText = "Place the order and Pay";
      return;
    }
  
    // Razorpay options configuration with dynamic prefill
    const options = {
      "key": "{{ key }}", // Replace with your Razorpay Test Key
      "amount": "{{ amount }}", // Amount in paise (e.g., 10000 for 100 INR)
      "currency": "INR",
      "name": "Test Payment",
      "description": "Payment for your order",
      "order_id": "{{ order_id }}", // Replace with your Razorpay Order ID
      "prefill": {
        "name": userName, // Dynamic name from input
        "email": userEmail, // Dynamic email from input
        "contact": userPhone, // Dynamic phone number from input
        "method": "upi", // Default payment method
        "vpa": "success@razorpay" // Replace with your UPI ID
      },
      "handler": function (response) {
        if (response.razorpay_payment_id && response.razorpay_order_id && response.razorpay_signature) {
          // Populate form with payment details
          document.getElementById('razorpay_payment_id').value = response.razorpay_payment_id;
          document.getElementById('razorpay_order_id').value = response.razorpay_order_id;
          document.getElementById('razorpay_signature').value = response.razorpay_signature;
  
          // Disable the button after successful payment
          document.getElementById('rzp-button').disabled = true;
          document.getElementById('rzp-button').innerText = "Payment Completed";
  
          // Mark payment completion in localStorage
          localStorage.setItem('payment_completed', 'true');
  
          // Submit the form
          document.getElementById('payment-form').submit();
        } else {
          alert("Payment failed! Please try again.");
          // Re-enable the button if payment fails
          button.disabled = false;
          button.innerText = "Place the order and Pay";
        }
      },
      "theme": {
        "color": "#528FF0" // Razorpay theme color
      }
    };
  
    // Initialize Razorpay instance
    const rzp = new Razorpay(options);
    rzp.open(); // Open Razorpay payment modal
  };
  