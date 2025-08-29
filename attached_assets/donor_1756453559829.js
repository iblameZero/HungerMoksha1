document.addEventListener("DOMContentLoaded", () => {
  const donorNameSpan = document.getElementById("donor-name");
  const donationList = document.getElementById("donor-history");
  const logoutBtn = document.getElementById("logout-btn");

  function loadDonations() {
    const currentDonor = localStorage.getItem("currentDonor");
    if (!currentDonor) {
      // If no logged in donor, redirect to home page
      alert("Please submit a donation request first on the Home page.");
      window.location.href = "index.html";
      return;
    }
    donorNameSpan.textContent = currentDonor;

    const donations = JSON.parse(localStorage.getItem("donations") || "[]");
    const donorDonations = donations.filter(donation => donation.donor === currentDonor);

    if (donorDonations.length === 0) {
      donationList.innerHTML = "<li>No donation requests found.</li>";
    } else {
      donationList.innerHTML = "";
      donorDonations.forEach(d => {
        const li = document.createElement("li");
        li.innerHTML = `
          <strong>Pickup Location:</strong> ${d.pickupLocation} <br/>
          <strong>Pickup Time:</strong> ${new Date(d.pickupTime).toLocaleString()} <br/>
          <strong>Meal Type:</strong> ${d.mealType} <br/>
          <strong>Quantity:</strong> ${d.quantity} <br/>
          <strong>Best Before:</strong> ${d.bestBefore} <br/>
          <strong>Status:</strong> ${d.status}
        `;
        donationList.appendChild(li);
      });
    }
  }

  function logout() {
    localStorage.removeItem("currentDonor");
    window.location.href = "index.html";
  }

  logoutBtn.addEventListener("click", logout);

  loadDonations();
});
