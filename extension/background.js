const API_BASE_URL = "http://127.0.0.1:5001";
console.log("Fact Checker background loaded");

chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
  if (message?.type !== "CHECK_CLAIM") {
    return false;
  }

  const claim = String(message.claim ?? "").trim();

  if (!claim) {
    sendResponse({ ok: false, error: "Claim is required." });
    return false;
  }

  console.log("Checking claim:", claim);
  fetch(`${API_BASE_URL}/check-claim`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ claim }),
  })
    .then(async (response) => {
      const text = await response.text();
      console.log("HTTP Status:", response.status);
      console.log("Raw Response:", text);

      let data;
      try {
        data = text ? JSON.parse(text) : {};
      } catch {
        throw new Error(`Server returned invalid JSON: ${text || "<empty response>"}`);
      }

      if (!response.ok) {
        console.error("Backend returned error:", data);
        throw new Error(data.error || `HTTP ${response.status}`);
      }

      console.log("Parsed JSON:", data);
      sendResponse({ ok: true, result: data });
    })
    .catch((error) => {
      console.error("Fact Checker API error:", error);
      sendResponse({ ok: false, error: error.message });
    });

  return true;
});