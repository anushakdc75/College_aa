const $ = (s) => document.querySelector(s);

/* =========================
   METER BAR
========================= */
const meter = (p = 0) => {
  const percent = Math.max(4, Math.min(100, p));
  return `
    <div class="meter">
      <div class="fill" style="width:${percent}%"></div>
    </div>
  `;
};

/* =========================
   SAFE FETCH WRAPPER
========================= */
async function safeFetch(url, payload) {
  try {
    const res = await fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });

    if (!res.ok) throw new Error("Server error");

    return await res.json();
  } catch (err) {
    console.error(err);
    return { error: true };
  }
}

/* =========================
   BADGE FROM BACKEND TYPE
========================= */
function getBadge(type) {
  if (!type) return "";

  return `
    <span class="badge ${type.toLowerCase()}">
      ${type}
    </span>
  `;
}

/* =========================
   COLLEGE PREDICTOR
========================= */
$("#predictBtn").addEventListener("click", async () => {
  const rank = Number($("#rank").value || 0);
  const category = $("#category").value || "GM";
  const course = $("#course").value || "Computer Science and Engineering";

  if (!rank || rank < 1) {
    alert("Enter a valid rank");
    return;
  }

  const btn = $("#predictBtn");
  const ov = $("#overview");
  const box = $("#colleges");
  const tips = $("#tips");

  btn.disabled = true;
  btn.innerText = "Predicting...";
  ov.innerHTML = "⏳ Calculating admission probabilities...";
  box.innerHTML = "";
  tips.innerHTML = "";

  const data = await safeFetch("/predict", { rank, category, course });

  btn.disabled = false;
  btn.innerText = "Predict Best Colleges →";

  if (data.error || !data.colleges) {
    ov.innerHTML = "⚠️ Something went wrong. Try again.";
    return;
  }

  /* ---------- OVERVIEW ---------- */
  ov.innerHTML = `
    <b>Rank:</b> ${data.overview?.rank ?? "-"}
    • <b>Category:</b> ${data.overview?.category ?? "-"}
    • <b>Course:</b> ${data.overview?.course ?? "-"}
  `;

  if (!data.colleges.length) {
    box.innerHTML = `<div class="pill">No colleges found for this input.</div>`;
    return;
  }

  /* ---------- RENDER CARDS (NO FRONTEND RESORTING) ---------- */
  box.innerHTML = data.colleges
    .map((c) => {
      const chance = c.chance_percent ?? 0;

      const tierLabel =
        c.tier === 1 ? "Elite" : c.tier === 2 ? "Strong" : "Moderate";

      return `
      <div class="card-x">

        <div class="row">
          <div>
            <div class="title">${c.college}</div>
            <div class="sub">
              ${c.branch} • ${c.location} • ${tierLabel}
            </div>
          </div>
          ${getBadge(c.admission_type)}
        </div>

        <div class="kv">

          <div class="line">
            <div class="k">Admission Probability</div>
            <div>${chance}%</div>
          </div>

          ${meter(chance)}

          <div class="line">
            <div class="k">Placement Strength</div>
            <div>${c.placement_strength || "Varies by year"}</div>
          </div>

          <div class="line">
            <div class="k">Recruiter Type</div>
            <div>${c.recruiter_type || "-"}</div>
          </div>

          <div class="line">
            <div class="k">Campus Environment</div>
            <div>${c.vibe || "-"}</div>
          </div>

          ${
            c.summary
              ? `
          <div class="summary">
            ${c.summary}
          </div>
          `
              : ""
          }

        </div>

      </div>
    `;
    })
    .join("");

  tips.innerHTML = data.suggestion
    ? `<span class="pill">💡 ${data.suggestion}</span>`
    : "";
});

/* =========================
   SKILLS ROADMAP
========================= */
$("#skillsBtn").addEventListener("click", async () => {
  const payload = {
    interests: $("#interests").value || "",
    strengths: $("#strengths").value || "",
    goal: $("#goal").value || "Product Job",
    hours: Number($("#hours").value || 8),
    course: $("#course").value || "Computer Science and Engineering",
  };

  const btn = $("#skillsBtn");
  const box = $("#paths");
  const next = $("#next30");

  btn.disabled = true;
  btn.innerText = "Generating...";
  box.innerHTML = "⏳ Building roadmap...";
  next.innerHTML = "";

  const data = await safeFetch("/skills", payload);

  btn.disabled = false;
  btn.innerText = "Generate Roadmap →";

  if (data.error) {
    box.innerHTML = "⚠️ Could not generate roadmap.";
    return;
  }

  box.innerHTML = (data.tracks || [])
    .map(
      (t) => `
    <div class="card-x">
      <div class="row">
        <div>
          <div class="title">${t.title}</div>
          <div class="sub">Job Focus: ${t.job_focus}</div>
        </div>
        <span class="badge neutral">ROADMAP</span>
      </div>

      <div class="pills">
        ${(t.skills || [])
          .map((s) => `<span class="pill">🧩 ${s.name} • ${s.level}</span>`)
          .join("")}
      </div>

      <div class="pills">
        ${(t.projects || [])
          .map((p) => `<span class="pill">🧪 ${p.title}</span>`)
          .join("")}
      </div>

      ${t.advice ? `<div class="summary">${t.advice}</div>` : ""}
    </div>
  `,
    )
    .join("");

  next.innerHTML = (data.next_30_days || [])
    .map((x) => `<span class="pill">🗓️ ${x}</span>`)
    .join("");
});
