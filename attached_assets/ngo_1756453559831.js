document.addEventListener("DOMContentLoaded", () => {
  const ngoLoginSection = document.getElementById("ngo-login-section");
  const ngoLoginForm = document.getElementById("ngo-login-form");
  const ngoDashboard = document.getElementById("ngo-dashboard");
  const ngoNameSpan = document.getElementById("ngo-name");
  const donationList = document.getElementById("donation-list");
  const ngoLogoutBtn = document.getElementById("ngo-logout-btn");

  function showDashboard() {
    ngoLoginSection.classList.add("hidden");
    ngoDashboard.classList.remove("hidden");

    const currentNGO = localStorage.getItem("currentNGO");
    ngoNameSpan.textContent = currentNGO || "NGO User";

    renderDonations();
  }

  function renderDonations() {
    const donations = JSON.parse(localStorage.getItem("donations") || "[]");
    donationList.innerHTML = "";

    if (donations.length === 0) {
      donationList.innerHTML = "<li>No donation requests currently.</li>";
      return;
    }

    donations.forEach((donation, idx) => {
      const li = document.createElement("li");
      li.innerHTML = `
        <strong>Donor:</strong> ${donation.donor} <br/>
        <strong>Pickup Location:</strong> ${donation.pickupLocation} <br/>
        <strong>Pickup Time:</strong> ${new Date(donation.pickupTime).toLocaleString()} <br/>
        <strong>Meal Type:</strong> ${donation.mealType} <br/>
        <strong>Quantity:</strong> ${donation.quantity} <br/>
        <strong>Best Before:</strong> ${donation.bestBefore} <br/>
        <strong>Status:</strong> ${donation.status} 
      `;

      if (donation.status === "Requested") {
        const acceptBtn = document.createElement("button");
        acceptBtn.textContent = "Accept";
        acceptBtn.style.marginTop = "10px";
        acceptBtn.onclick = () => acceptDonation(idx);
        li.appendChild(acceptBtn);
      }

      donationList.appendChild(li);
    });
  }

  function acceptDonation(index) {
    const donations = JSON.parse(localStorage.getItem("donations") || "[]");
    donations[index].status = "Accepted by NGO";
    localStorage.setItem("donations", JSON.stringify(donations));
    alert(`Donation from ${donations[index].donor} accepted!`);
    renderDonations();
  }

  ngoLoginForm.addEventListener("submit", (e) => {
    e.preventDefault();
    const username = document.getElementById("ngo-username").value.trim();
    if (!username) {
      alert("Please enter your NGO username.");
      return;
    }
    localStorage.setItem("currentNGO", username);
    showDashboard();
  });

  ngoLogoutBtn.addEventListener("click", () => {
    localStorage.removeItem("currentNGO");
    ngoDashboard.classList.add("hidden");
    ngoLoginSection.classList.remove("hidden");
    ngoLoginForm.reset();
  });

  // On page load, if NGO logged in, show dashboard
  if (localStorage.getItem("currentNGO")) {
    showDashboard();
  }
});
