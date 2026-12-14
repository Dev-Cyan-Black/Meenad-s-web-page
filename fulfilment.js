
// Fulfilment options
const pickupOption = document.getElementById("pickup");
const deliveryOption = document.getElementById("delivery");

const pickupDetails = document.getElementById("pickup-details");
const deliveryDetails = document.getElementById("delivery-details");

// Show the correct section
pickupOption.addEventListener("change", () => {
    pickupDetails.hidden = false;
    deliveryDetails.hidden = true;
});

deliveryOption.addEventListener("change", () => {
    deliveryDetails.hidden = false;
    pickupDetails.hidden = true;
});


// Delivery fee calculator
const distanceInput = document.getElementById("distance");
const calculateFeeButton = document.getElementById("calculate-fee");
const deliveryFeeMessage = document.getElementById("delivery-fee");

const feeDisplay = document.getElementById("fee");
const totalDisplay = document.getElementById("total");
const subtotalDisplay = document.getElementById("subtotal");

let deliveryFee = 0;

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
    feeDisplay.textContent = formatNaira(deliveryFee);
    totalDisplay.textContent = formatNaira(subtotal + deliveryFee);
}

// Calculate delivery fee
calculateFeeButton.addEventListener("click", async () => {
    const distance = Number(distanceInput.value);

    if (distanceInput.value.trim() === "" || !Number.isFinite(distance) || distance < 0 || distance > 50) {
        alert("Please enter a test distance between 0 and 50 km.");
        return;
    }

    try {
        const response = await fetch(
            "http://127.0.0.1:5000/api/delivery-fee",
            {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    distance_km: distance
                })
            }
        );

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Unable to calculate delivery fee.");
        }

        deliveryFee = data.delivery_fee;

        deliveryFeeMessage.textContent =
            `Test distance: ${data.distance_km} km | Delivery fee: ${formatNaira(deliveryFee)}`;

        updateOrderSummary();

    } catch (error) {
        alert("Could not connect to the backend. Make sure Flask is running.");
        console.error(error);
    }
});

// Display subtotal when the page loads
updateOrderSummary();
