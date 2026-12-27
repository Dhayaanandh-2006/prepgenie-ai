// The button that opens the payment page of Razorpay.
document.querySelectorAll("#pay").forEach((button) => {
  button.onclick = async () => {
    button.disabled = true;
    try {
      const url = new URL((await api("/pay", {})).url);
      if (url.protocol !== "https:") throw new Error("The payment page could not be opened.");
      location.href = url.href;
    } catch (error) { toast(error.message); button.disabled = false; }
  };
});
addEventListener("pageshow", () => { const button = document.getElementById("pay"); if (button) button.disabled = false; });      // back from Razorpay
