// Data for countries and their reception modes
const countryData = {
    fr: {
        name: 'France',
        modes: ['bank']
    },
    sn: {
        name: 'Sénégal',
        modes: ['phone']
    },
    cm: {
        name: 'Cameroun',
        modes: ['phone']
    },
    us: {
        name: 'États-Unis',
        modes: ['bank']
    },
    gb: {
        name: 'Royaume-Uni',
        modes: ['bank']
    }
};

const phoneServices = {
    sn: ['Wave', 'Orange Money'],
    cm: ['MTN Mobile Money', 'Orange Money']
};

// Fonction pour tracker les événements
function trackEvent(eventType, eventData) {
    fetch('/api/log-event', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({
            type: eventType,
            data: JSON.stringify(eventData)
        })
    }).catch(err => console.error('Tracking error:', err));
}

// Global variables
let currentStep = 1;
let selectedCountry = '';
let selectedMode = '';
let amount = 0;
let fees = 0;
let total = 0;

// DOM elements
const amountInput = document.getElementById('amount');
const feeBreakdown = document.getElementById('feeBreakdown');
const requestedAmount = document.getElementById('requestedAmount');
const feesSpan = document.getElementById('fees');
const totalToPay = document.getElementById('totalToPay');
const netReceived = document.getElementById('netReceived');
const nextToPayment = document.getElementById('nextToPayment');
const simulatePayment = document.getElementById('simulatePayment');
const backToAmount = document.getElementById('backToAmount');
const countrySelect = document.getElementById('countrySelect');
const nextToReception = document.getElementById('nextToReception');
const backToPayment = document.getElementById('backToPayment');
const receptionModes = document.getElementById('receptionModes');
const nextToForm = document.getElementById('nextToForm');
const backToCountry = document.getElementById('backToCountry');
const userForm = document.getElementById('userForm');
const dynamicFields = document.getElementById('dynamicFields');
const backToReception = document.getElementById('backToReception');
const startOver = document.getElementById('startOver');
const paymentAmount = document.getElementById('paymentAmount');
const receiveAmount = document.getElementById('receiveAmount');
const summaryAmount = document.getElementById('summaryAmount');
const summaryCountry = document.getElementById('summaryCountry');
const summaryMode = document.getElementById('summaryMode');

// Initialize
document.addEventListener('DOMContentLoaded', function() {
    setupEventListeners();
    updateProgressBar();
    trackEvent('page_loaded', { page: 'index' });
});

function setupEventListeners() {
    // Amount input
    amountInput.addEventListener('input', calculateFees);

    // Navigation buttons
    nextToPayment.addEventListener('click', () => navigateToStep(2));
    backToAmount.addEventListener('click', () => navigateToStep(1));
    simulatePayment.addEventListener('click', () => {
        // Simulate payment processing
        fetch('/api/process-payment', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ amount: total })
        })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                navigateToStep(3);
            } else {
                alert('Erreur de paiement. Veuillez réessayer.');
            }
        })
        .catch(error => {
            console.error('Error:', error);
            alert('Erreur de paiement. Veuillez réessayer.');
        });
    });
    nextToReception.addEventListener('click', showReceptionModes);
    backToPayment.addEventListener('click', () => navigateToStep(2));
    nextToForm.addEventListener('click', showDynamicForm);
    backToCountry.addEventListener('click', () => navigateToStep(3));
    userForm.addEventListener('submit', handleFormSubmit);
    backToReception.addEventListener('click', () => navigateToStep(4));
    startOver.addEventListener('click', resetApp);
}

function calculateFees() {
    amount = parseFloat(amountInput.value) || 0;
    fees = amount * 0.025;
    total = amount + fees;

    if (amount > 0) {
        requestedAmount.textContent = amount.toFixed(2) + ' €';
        feesSpan.textContent = fees.toFixed(2) + ' €';
        totalToPay.textContent = total.toFixed(2) + ' €';
        netReceived.textContent = amount.toFixed(2) + ' €';
        feeBreakdown.style.display = 'block';
        nextToPayment.disabled = false;
        trackEvent('amount_entered', { amount: amount });
    } else {
        feeBreakdown.style.display = 'none';
        nextToPayment.disabled = true;
    }
}

function navigateToStep(step) {
    // Hide all steps
    document.querySelectorAll('.step-content').forEach(content => {
        content.classList.remove('active');
    });

    // Show target step
    document.getElementById('step' + step).classList.add('active');

    // Update progress bar
    currentStep = step;
    updateProgressBar();
    
    trackEvent('step_changed', { step: step });

    // Update payment summary if moving to step 2
    if (step === 2) {
        paymentAmount.textContent = total.toFixed(2) + ' €';
        receiveAmount.textContent = amount.toFixed(2) + ' €';
    }
}

function updateProgressBar() {
    document.querySelectorAll('.step').forEach((step, index) => {
        if (index + 1 <= currentStep) {
            step.classList.add('active');
        } else {
            step.classList.remove('active');
        }
    });
}

function showReceptionModes() {
    selectedCountry = countrySelect.value;
    if (!selectedCountry) {
        alert('Veuillez sélectionner un pays.');
        return;
    }

    trackEvent('country_selected', { country: selectedCountry });

    const country = countryData[selectedCountry];
    receptionModes.innerHTML = '';

    country.modes.forEach(mode => {
        const modeElement = document.createElement('div');
        modeElement.className = 'reception-mode';
        modeElement.dataset.mode = mode;

        if (mode === 'phone') {
            modeElement.innerHTML = `
                <i class="fas fa-mobile-alt"></i>
                <div>
                    <h3>Réception par numéro de téléphone</h3>
                    <p>Recevez votre argent via mobile money</p>
                </div>
            `;
        } else if (mode === 'bank') {
            modeElement.innerHTML = `
                <i class="fas fa-university"></i>
                <div>
                    <h3>Réception par virement bancaire</h3>
                    <p>Recevez votre argent sur votre compte bancaire</p>
                </div>
            `;
        }

        modeElement.addEventListener('click', () => selectMode(mode));
        receptionModes.appendChild(modeElement);
    });

    navigateToStep(4);
}

function selectMode(mode) {
    selectedMode = mode;

    // Remove selected class from all modes
    document.querySelectorAll('.reception-mode').forEach(el => {
        el.classList.remove('selected');
    });

    // Add selected class to clicked mode
    event.currentTarget.classList.add('selected');

    nextToForm.disabled = false;
    
    trackEvent('reception_mode_selected', { mode: mode });
}

function showDynamicForm() {
    if (!selectedMode) {
        alert('Veuillez sélectionner un mode de réception.');
        return;
    }

    dynamicFields.innerHTML = '';

    if (selectedMode === 'phone') {
        // Phone number field
        const phoneGroup = document.createElement('div');
        phoneGroup.className = 'form-group';
        phoneGroup.innerHTML = `
            <label for="phoneNumber">Numéro de téléphone</label>
            <input type="tel" id="phoneNumber" required>
        `;

        // Service selector
        const serviceGroup = document.createElement('div');
        serviceGroup.className = 'form-group';
        serviceGroup.innerHTML = `
            <label for="service">Service mobile money</label>
            <select id="service" required>
                <option value="">Sélectionnez un service</option>
                ${phoneServices[selectedCountry].map(service => `<option value="${service}">${service}</option>`).join('')}
            </select>
        `;

        dynamicFields.appendChild(phoneGroup);
        dynamicFields.appendChild(serviceGroup);
    } else if (selectedMode === 'bank') {
        // IBAN/RIB field
        const ibanGroup = document.createElement('div');
        ibanGroup.className = 'form-group';
        ibanGroup.innerHTML = `
            <label for="iban">RIB / IBAN</label>
            <input type="text" id="iban" required placeholder="FR76 1234 5678 9012 3456 7890 123">
        `;

        // Account holder name
        const holderGroup = document.createElement('div');
        holderGroup.className = 'form-group';
        holderGroup.innerHTML = `
            <label for="accountHolder">Nom du titulaire du compte</label>
            <input type="text" id="accountHolder" required>
        `;

        dynamicFields.appendChild(ibanGroup);
        dynamicFields.appendChild(holderGroup);
    }

    navigateToStep(5);
}

function handleFormSubmit(event) {
    event.preventDefault();

    // Collect form data
    const formData = {
        firstName: document.getElementById('firstName').value,
        lastName: document.getElementById('lastName').value,
        email: document.getElementById('email').value,
        amount: amount,
        fees: fees,
        total: total,
        country: countryData[selectedCountry].name,
        mode: selectedMode
    };

    if (selectedMode === 'phone') {
        formData.phoneNumber = document.getElementById('phoneNumber').value;
        formData.service = document.getElementById('service').value;
    } else if (selectedMode === 'bank') {
        formData.iban = document.getElementById('iban').value;
        formData.accountHolder = document.getElementById('accountHolder').value;
    }

    // Send to API
    fetch('/api/transactions', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify(formData)
    })
    .then(response => response.json())
    .then(data => {
        console.log('Transaction created:', data);

        // Update summary
        summaryAmount.textContent = amount.toFixed(2) + ' €';
        summaryCountry.textContent = formData.country;
        summaryMode.textContent = selectedMode === 'phone' ? 'Téléphone (' + formData.service + ')' : 'Virement bancaire';

        navigateToStep(6);
    })
    .catch(error => {
        console.error('Error:', error);
        alert('Erreur lors de la soumission. Veuillez réessayer.');
    });
}

function resetApp() {
    // Reset all variables
    currentStep = 1;
    selectedCountry = '';
    selectedMode = '';
    amount = 0;
    fees = 0;
    total = 0;

    // Reset form
    amountInput.value = '';
    countrySelect.value = '';
    userForm.reset();
    feeBreakdown.style.display = 'none';

    // Reset navigation
    navigateToStep(1);
}