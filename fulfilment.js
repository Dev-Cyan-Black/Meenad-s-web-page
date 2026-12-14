// Customer information
const customerInfoForm = document.getElementById("customer-info-form");
const deliveryForm = document.getElementById("delivery-form");
const continueButton = document.getElementById("continue-button");
const formMessage = document.getElementById("form-message");

// Fulfilment options
const pickupOption = document.getElementById("pickup");
const deliveryOption = document.getElementById("delivery");

const pickupDetails = document.getElementById("pickup-details");
const deliveryDetails = document.getElementById("delivery-details");

const deliveryPaymentInfo = document.getElementById("delivery-payment-info");

// Order summary
const subtotalDisplay = document.getElementById("subtotal");
const totalDisplay = document.getElementById("total");

// Get cart subtotal
function getCartSubtotal() {
    const cart = JSON.parse(localStorage.getItem("meenadsCart")) || [];

    return cart.reduce((total, item) => {
        return total + (Number(item.price) * Number(item.quantity));
    }, 0);
}

// Format prices in Naira
function formatNaira(amount) {
    return "₦" + amount.toLocaleString("en-NG");
}

// Update order summary
function updateOrderSummary() {
    const subtotal = getCartSubtotal();

    subtotalDisplay.textContent = formatNaira(subtotal);
    totalDisplay.textContent = formatNaira(subtotal);

    deliveryPaymentInfo.hidden = !deliveryOption.checked;
}

// Show pickup details
pickupOption.addEventListener("change", () => {
    pickupDetails.hidden = false;
    deliveryDetails.hidden = true;

    updateOrderSummary();
});

// Show delivery details
deliveryOption.addEventListener("change", () => {
    deliveryDetails.hidden = false;
    pickupDetails.hidden = true;

    updateOrderSummary();
});

// Display order summary when page loads
updateOrderSummary();

// Validate customer information before continuing
continueButton.addEventListener("click", () => {

    // Check customer information
    if (!customerInfoForm.checkValidity()) {
        customerInfoForm.reportValidity();
        return;
    }

    // Check fulfilment option
    if (!pickupOption.checked && !deliveryOption.checked) {
        formMessage.textContent = "Please select Pickup or Delivery.";
        formMessage.style.color = "#ff5555";
        return;
    }

    // Check delivery address if Delivery is selected
    if (deliveryOption.checked && !deliveryForm.checkValidity()) {
        deliveryForm.reportValidity();
        return;
    }

    // Display success message
    formMessage.textContent = "Your details have been completed successfully!";
    formMessage.style.color = "#d4af37";
});