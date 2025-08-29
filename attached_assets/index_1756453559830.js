document.addEventListener('DOMContentLoaded', () => {
  const userTypeSelect = document.getElementById('user-type');
  const userSelectForm = document.getElementById('user-select-form');
  const donorForm = document.getElementById('donor-form');
  const submissionMessage = document.getElementById('submission-message');

  function resetForms() {
    donorForm.style.display = 'none';
    submissionMessage.textContent = '';
    userTypeSelect.value = '';
  }

  userSelectForm.addEventListener('submit', (e) => {
    e.preventDefault();
    const selectedUser = userTypeSelect.value;

    if (selectedUser === 'donor') {
      // Show donor form only if user type is donor
      donorForm.style.display = 'block';
      submissionMessage.textContent = '';
    } else if (selectedUser === 'ngo') {
      // Redirect NGO to ngo.html login page
      window.location.href = 'ngo.html';
    }
  });

  donorForm.addEventListener('submit', (e) => {
    e.preventDefault();

    // Get input values
    const name = document.getElementById('donor-name').value.trim();
    const location = document.getElementById('pickup-location').value.trim();
    const pickupTime = document.getElementById('pickup-time').value;
    const mealType = document.getElementById('meal-type').value.trim();
    const quantity = document.getElementById('quantity').value.trim();
    const bestBefore = document.getElementById('best-before').value;

    // Basic validation done by required attributes
    const newDonation = {
      id: Date.now(),
      donor: name,
      pickupLocation: location,
      pickupTime,
      mealType,
      quantity,
      bestBefore,
      status: 'Requested',
    };

    // Save donation to localStorage
    const donations = JSON.parse(localStorage.getItem('donations') || '[]');
    donations.push(newDonation);
    localStorage.setItem('donations', JSON.stringify(donations));

    // Save donor name as current logged-in user
    localStorage.setItem('currentDonor', name);

    // Show success and link to donor dashboard
    submissionMessage.innerHTML = `
      <p>Thank you, <strong>${name}</strong>, for your donation request!</p>
      <p><a href='donor.html'>Go to Donor Dashboard</a></p>
    `;

    // Reset form and hide it
    donorForm.reset();
    donorForm.style.display = 'none';
    userSelectForm.reset();
  });

  resetForms();
});

