document.addEventListener('DOMContentLoaded', function() {
    const menuItems = document.querySelectorAll('.menu-item');
    const orderSummary = document.getElementById('order-summary');
    const selectedItemsList = document.getElementById('selected-items-list');
    const totalPriceElement = document.getElementById('total-price');
    const submitBtn = document.getElementById('submit-btn');
    
    const prices = {
        'Pizza': 250,
        'Burger': 150,
        'Pasta': 200,
        'Coffee': 80,
        'Ice Cream': 100
    };
    
    let selectedItems = {};
    
    // Initialize menu items
    menuItems.forEach(item => {
        const checkbox = item.querySelector('input[type="checkbox"]');
        const minusBtn = item.querySelector('.minus');
        const plusBtn = item.querySelector('.plus');
        const quantityElement = item.querySelector('.quantity');
        const itemName = item.dataset.item;
        
        let quantity = 1;
        
        // Toggle selection
        checkbox.addEventListener('change', function() {
            item.classList.toggle('selected', this.checked);
            updateOrderSummary();
            updateSubmitButton();
        });
        
        // Quantity controls
        minusBtn.addEventListener('click', function() {
            if (quantity > 1) {
                quantity--;
                quantityElement.textContent = quantity;
                updateOrderSummary();
            }
        });
        
        plusBtn.addEventListener('click', function() {
            quantity++;
            quantityElement.textContent = quantity;
            updateOrderSummary();
        });
        
        // Add hidden input for quantity
        const quantityInput = document.createElement('input');
        quantityInput.type = 'hidden';
        quantityInput.name = `${itemName}_quantity`;
        quantityInput.value = quantity;
        item.appendChild(quantityInput);
        
        // Update quantity input when quantity changes
        const updateQuantityInput = () => {
            quantityInput.value = quantity;
        };
        
        minusBtn.addEventListener('click', updateQuantityInput);
        plusBtn.addEventListener('click', updateQuantityInput);
    });
    
    function updateOrderSummary() {
        selectedItems = {};
        let total = 0;
        
        menuItems.forEach(item => {
            const checkbox = item.querySelector('input[type="checkbox"]');
            const quantity = parseInt(item.querySelector('.quantity').textContent);
            const itemName = item.dataset.item;
            
            if (checkbox.checked) {
                selectedItems[itemName] = quantity;
                total += prices[itemName] * quantity;
            }
        });
        
        // Update UI
        if (Object.keys(selectedItems).length > 0) {
            selectedItemsList.innerHTML = '';
            
            Object.entries(selectedItems).forEach(([item, quantity]) => {
                const li = document.createElement('li');
                li.innerHTML = `
                    <span>${item} x${quantity}</span>
                    <span>₹${prices[item] * quantity}</span>
                `;
                selectedItemsList.appendChild(li);
            });
            
            totalPriceElement.textContent = `Total: ₹${total}`;
            orderSummary.classList.add('visible');
        } else {
            orderSummary.classList.remove('visible');
        }
    }
    
    function updateSubmitButton() {
        submitBtn.disabled = Object.keys(selectedItems).length === 0;
    }
    
    // Form submission handling
    document.getElementById('order-form').addEventListener('submit', function(e) {
        if (Object.keys(selectedItems).length === 0) {
            e.preventDefault();
            alert('Please select at least one item from the menu!');
        }
    });
});