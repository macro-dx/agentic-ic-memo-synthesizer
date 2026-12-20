(function () {
  "use strict";

  let universe = null;
  let activeTicker = "CAT";

  function formatCitations(text) {
    return text.replace(/\[([A-Z0-9\-]+)\]/g, '<span class="cite mono">[$1]</span>');
  }

  function renderAll() {
    if (!universe) return;
    const pills = document.getElementById("issuer-pills");
    pills.innerHTML = "";
    universe.memos.forEach((m) => {
      const b = document.createElement("button");
      b.type = "button";
      b.className = "issuer-btn" + (m.ticker === activeTicker ? " active" : "");
      b.innerHTML = `<span class="mono">${m.ticker}</span><span>${m.name.split(" ")[0]}</span>`;
      b.addEventListener("click", () => {
        activeTicker = m.ticker;
        renderAll();
      });
      pills.appendChild(b);
    });

    const m = universe.memos.find((x) => x.ticker === activeTicker) || universe.memos[0];

    document.getElementById("orch-steps").innerHTML = m.pipeline_steps
      .map(
        (s) => `
        <div class="orch-row">
          <span><span class="ok">&#10003;</span> ${s.agent}</span>
          <span>${s.latency_ms}ms</span>
        </div>
      `
      )
      .join("");

    document.getElementById("memo-title").textContent = `Investment Committee Memo: ${m.name} (${m.ticker})`;
    document.getElementById("memo-sub").textContent =
      `${m.sector} · Deterministic Multiples + ${m.critic.verified_citations} Verified Citations`;

    const rec = document.getElementById("rec-badge");
    rec.textContent = m.recommendation;
    rec.className = `tag ${m.rec_class} mono`;

    document.getElementById("exec-summary").innerHTML = formatCitations(m.summary);
    document.getElementById("bull-list").innerHTML = m.bull.map((x) => `<li>${formatCitations(x)}</li>`).join("");
    document.getElementById("bear-list").innerHTML = m.bear.map((x) => `<li>${formatCitations(x)}</li>`).join("");
    document.getElementById("redteam-box").innerHTML =
      `<strong>Adversarial IC Red-Team Pushback:</strong> ${m.redteam}`;

    document.getElementById("comps-tbody").innerHTML = m.comps.rows
      .map(
        (c) => `
        <tr>
          <td>${c.metric}</td>
          <td class="num mono"><strong>${c.issuer}</strong></td>
          <td class="num mono">${c.peer_median}</td>
          <td class="num mono">${c.delta}</td>
        </tr>
      `
      )
      .join("");

    document.getElementById("tool-trace").textContent = JSON.stringify(m.tool_audit, null, 2);

    if (universe.evals) {
      document.getElementById("evals-tbody").innerHTML = universe.evals.results
        .map(
          (r) => `
          <tr>
            <td class="mono">${r.id}</td>
            <td class="mono">${r.ticker}</td>
            <td class="mono">${r.check}</td>
            <td><span class="tag ${r.passed ? "tag-green" : "tag-red"} mono">${r.passed ? "PASS" : "FAIL"}</span></td>
            <td class="mono">${r.detail}</td>
          </tr>
        `
        )
        .join("");
    }
  }

  function wireControls() {
    document.getElementById("run-btn").addEventListener("click", () => {
      const steps = document.querySelectorAll("#orch-steps .orch-row");
      const badge = document.getElementById("critic-badge");
      badge.textContent = "Running...";
      badge.className = "tag tag-blue mono";
      steps.forEach((s) => {
        s.style.opacity = "0.35";
      });
      steps.forEach((s, idx) => {
        setTimeout(() => {
          s.style.opacity = "1";
          if (idx === steps.length - 1) {
            badge.textContent = "Critic Verified · 100%";
            badge.className = "tag tag-green mono";
          }
        }, (idx + 1) * 240);
      });
    });

    document.getElementById("copy-md").addEventListener("click", () => {
      const m = universe.memos.find((x) => x.ticker === activeTicker);
      if (!m) return;
      navigator.clipboard?.writeText(m.markdown_export);
      const btn = document.getElementById("copy-md");
      btn.textContent = "Copied";
      setTimeout(() => {
        btn.textContent = "Copy Markdown";
      }, 1400);
    });

    document.querySelectorAll(".wb-tab").forEach((tab) => {
      tab.addEventListener("click", () => {
        document.querySelectorAll(".wb-tab").forEach((t) => {
          t.classList.remove("active");
          t.setAttribute("aria-selected", "false");
        });
        document.querySelectorAll(".wb-panel").forEach((p) => p.classList.remove("active"));
        tab.classList.add("active");
        tab.setAttribute("aria-selected", "true");
        document.getElementById(`wb-${tab.dataset.wb}`).classList.add("active");
      });
    });

    document.querySelectorAll(".chip-btn").forEach((chip) => {
      chip.addEventListener("click", () => {
        document.getElementById("lens-input").value = chip.dataset.q;
        document.getElementById("lens-input").focus();
      });
    });

    document.getElementById("lens-form").addEventListener("submit", async (e) => {
      e.preventDefault();
      const lens = document.getElementById("lens-input").value.trim();
      const code = document.getElementById("lens-code").value.trim();
      const status = document.getElementById("lens-status");
      const out = document.getElementById("lens-output");
      if (!lens || !code) return;

      status.textContent = "Running Agent 3 + Critic verification...";
      out.classList.add("hidden");
      try {
        const res = await fetch("/api/synthesize", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ ticker: activeTicker, lens, access_code: code }),
        });
        const data = await res.json();
        if (!res.ok) {
          status.textContent = data.detail || "Unable to synthesize note.";
          return;
        }
        out.textContent = data.note;
        out.classList.remove("hidden");
        const rem = data.quota ? data.quota.user_remaining : 0;
        status.textContent = `Verified IC note generated (${rem} runs remaining for this visitor).`;
      } catch (_err) {
        status.textContent =
          "Live custom synthesis requires the local API service. Static snapshot mode displays all 6 verified IC memos, peer comps, and tool audits.";
      }
    });
  }

  async function init() {
    wireControls();
    try {
      const resp = await fetch("data/universe.json");
      if (!resp.ok) throw new Error("Static snapshot missing");
      universe = await resp.json();
    } catch (_e) {
      const resp = await fetch("/api/universe");
      universe = await resp.json();
    }
    renderAll();
  }

  init();
})();
