(() => {
  const STATUS_COLORS = {
    matched: "#b7f7b7",
    contradicted: "#ffb3b3",
    no_match: "#fff3a3",
  };

  const IGNORE_PATTERNS = [
    "skip to content",
    "register",
    "sign in",
    "privacy policy",
    "terms of use",
    "cookies",
    "copyright",
    "all rights reserved",
    "read more",
    "related",
    "advertisement",
    "bbc shop",
    "britbox",
    "follow us",
    "subscribe",
    "share this",
    "save",
    "google",
    "home",
    "menu"
  ];

  function splitIntoSentences(text) {
    return (
      text
        .replace(/\s+/g, " ")
        .match(/[^.!?]+[.!?]+|[^.!?]+$/g)
        ?.map(s => s.trim())
        .filter(Boolean) || []
    );
  }

  function looksLikeClaim(sentence) {
    const text = sentence.trim();

    if (text.length < 50 || text.length > 300)
      return false;

    const lower = text.toLowerCase();

    if (IGNORE_PATTERNS.some(p => lower.includes(p)))
      return false;

    if (text.split(" ").length < 8)
      return false;

    if (!/\b(is|are|was|were|has|have|had|said|says|reported|reports|found|finds|announced|announces|revealed|reveals|confirmed|confirms|showed|shows|claimed|claims)\b/i.test(text))
      return false;

    return true;
  }

  function extractCandidateClaims() {
    const article =
      document.querySelector("article") ||
      document.querySelector('[role="main"]') ||
      document.querySelector("main") ||
      document.body;

    const paragraphs = [
      ...article.querySelectorAll("p")
    ];

    let claims = [];

    paragraphs.forEach(p => {
      const txt = p.innerText.trim();

      if (txt.length < 40)
        return;

      claims.push(...splitIntoSentences(txt));
    });

    claims = claims.filter(looksLikeClaim);

    return [...new Set(claims)];
  }

  function escapeRegExp(str) {
    return str.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  }

  function highlightClaim(claim, status) {
    const color = STATUS_COLORS[status] || STATUS_COLORS.no_match;

    const walker = document.createTreeWalker(
      document.body,
      NodeFilter.SHOW_TEXT
    );

    while (walker.nextNode()) {
      const node = walker.currentNode;

      if (!node.parentNode)
        continue;

      if (
        ["SCRIPT", "STYLE", "NOSCRIPT", "TEXTAREA"].includes(
          node.parentNode.nodeName
        )
      ) {
        continue;
      }

      if (!node.nodeValue.includes(claim))
        continue;

      const span = document.createElement("span");
      span.style.backgroundColor = color;
      span.style.padding = "2px";
      span.style.borderRadius = "3px";
      span.title = status;
      span.textContent = claim;

      const html = node.nodeValue.replace(
        new RegExp(escapeRegExp(claim), "g"),
        span.outerHTML
      );

      const wrapper = document.createElement("span");
      wrapper.innerHTML = html;

      node.parentNode.replaceChild(wrapper, node);
      break;
    }
  }

  const candidateClaims = extractCandidateClaims();

  console.group("Fact Checker");
  console.log("Candidate Claims:", candidateClaims.length);
  candidateClaims.forEach((c, i) => console.log(`${i + 1}. ${c}`));
  console.groupEnd();

  candidateClaims.slice(0, 5).forEach(claim => {
    chrome.runtime.sendMessage(
      {
        type: "CHECK_CLAIM",
        claim
      },
      response => {
        if (chrome.runtime.lastError) {
          console.error(chrome.runtime.lastError.message);
          return;
        }

        if (!response?.ok) {
          console.error(response?.error);
          return;
        }

        console.log("Fact Checker result:", response.result);

        highlightClaim(
          response.result.claim,
          response.result.status
        );
      }
    );
  });
})();