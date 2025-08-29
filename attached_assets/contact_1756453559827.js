document.addEventListener("DOMContentLoaded", () => {
  const contactForm = document.getElementById("contact-form");
  const responseDiv = document.getElementById("contact-response");

  contactForm.addEventListener("submit", (e) => {
    e.preventDefault();

    const name = document.getElementById("contact-name").value.trim();
    const email = document.getElementById("contact-email").value.trim();
    const message = document.getElementById("contact-message").value.trim();

    if (!name || !email || !message) {
      alert("Please fill in all fields.");
      return;
    }

    // Fake submission: just display a thank-you message
    responseDiv.textContent = `Thank you, ${name}! Your message has been received. We will get back to you soon.`;

    contactForm.reset();
  });
});
