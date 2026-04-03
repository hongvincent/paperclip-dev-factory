const form = document.querySelector("#factory-form");
const steps = Array.from(document.querySelectorAll("[data-step]"));
const progressDots = Array.from(document.querySelectorAll("[data-progress-step]"));
const statusBox = document.querySelector("[data-prefill-status]");
const previewName = document.querySelector("[data-preview-name]");
const previewSummary = document.querySelector("[data-preview-summary]");
const previewAudience = document.querySelector("[data-preview-audience]");
const previewFeatures = document.querySelector("[data-preview-features]");
const previewConstraints = document.querySelector("[data-preview-constraints]");
const hiddenPersona = document.querySelector('input[name="persona"]');
const hiddenIntent = document.querySelector('input[name="intent"]');
const hiddenVibe = document.querySelector('input[name="vibe"]');
const hiddenLaunchSpeed = document.querySelector('input[name="launch_speed"]');
const ideaField = document.querySelector('textarea[name="idea"]');
const targetUsersField = document.querySelector('textarea[name="target_users"]');
const featuresField = document.querySelector('textarea[name="must_have_features"]');
const constraintsField = document.querySelector('textarea[name="constraints"]');

let currentStep = 0;

function parseLines(value) {
  return value
    .split("\n")
    .map((item) => item.trim())
    .filter(Boolean);
}

function renderList(container, items, fallbackText) {
  container.replaceChildren();
  const values = items.length ? items : [fallbackText];
  values.forEach((value) => {
    const item = document.createElement("li");
    item.textContent = value;
    container.appendChild(item);
  });
}

function setStep(index) {
  currentStep = index;
  steps.forEach((step, position) => {
    step.hidden = position !== index;
  });
  progressDots.forEach((dot, position) => {
    dot.dataset.active = String(position <= index);
  });
}

function setChipValue(target, value) {
  const input = document.querySelector(`input[name="${target}"]`);
  if (input) {
    input.value = value;
  }
  document
    .querySelectorAll(`[data-chip-group="${target}"] .choice-chip`)
    .forEach((button) => {
      button.dataset.selected = String(button.dataset.value === value);
    });
  updatePreview();
}

function updatePreview() {
  const defaultName = ideaField.value.trim() || "Your factory concept";
  previewName.textContent = defaultName;
  previewSummary.textContent =
    document.querySelector("[data-prefill-summary-cache]")?.value ||
    "짧은 아이디어만 입력해도 AI가 사용자층과 핵심 기능을 먼저 제안합니다.";
  previewAudience.textContent =
    targetUsersField.value.trim() || "AI가 추천한 타깃 사용자가 여기에 표시됩니다.";

  const features = parseLines(featuresField.value);
  renderList(previewFeatures, features, "핵심 기능이 여기에 표시됩니다.");

  const constraints = parseLines(constraintsField.value);
  renderList(previewConstraints, constraints, "제약 조건이 여기에 표시됩니다.");
}

async function handlePrefill() {
  const payload = {
    idea: ideaField.value.trim(),
    persona: hiddenPersona.value,
    intent: hiddenIntent.value,
    vibe: hiddenVibe.value,
    launch_speed: hiddenLaunchSpeed.value,
  };

  if (!payload.idea || payload.idea.length < 12) {
    statusBox.textContent = "아이디어는 최소 12자 이상 입력해주세요.";
    statusBox.dataset.state = "error";
    return;
  }

  if (
    !payload.persona ||
    !payload.intent ||
    !payload.vibe ||
    !payload.launch_speed
  ) {
    statusBox.textContent = "먼저 온보딩 선택 항목(역할/의도/톤/속도)을 모두 채워주세요.";
    statusBox.dataset.state = "error";
    return;
  }

  statusBox.textContent = "AI가 온보딩 초안을 생성하는 중입니다…";
  statusBox.dataset.state = "loading";

  try {
    const response = await fetch("/api/onboarding/prefill", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    if (!response.ok) {
      throw new Error("prefill-failed");
    }
    const suggestion = await response.json();
    const summaryCache = document.querySelector("[data-prefill-summary-cache]");
    previewName.textContent = suggestion.product_name;
    summaryCache.value = suggestion.hero_summary;
    previewSummary.textContent = suggestion.hero_summary;
    targetUsersField.value = suggestion.target_users;
    featuresField.value = suggestion.must_have_features.join("\n");
    constraintsField.value = suggestion.constraints.join("\n");
    statusBox.textContent = "초안이 생성되었습니다. 내용만 손보면 바로 제출할 수 있습니다.";
    statusBox.dataset.state = "success";
    setStep(2);
    updatePreview();
  } catch (error) {
    statusBox.textContent =
      "AI 초안 생성에 실패했습니다. 현재 입력 상태를 그대로 유지한 채 수동 수정이 가능합니다.";
    statusBox.dataset.state = "error";
  }
}

document.querySelectorAll(".choice-chip").forEach((button) => {
  button.addEventListener("click", () => {
    setChipValue(button.dataset.target, button.dataset.value);
  });
});

document.querySelectorAll("[data-next-step]").forEach((button) => {
  button.addEventListener("click", () => {
    setStep(Math.min(currentStep + 1, steps.length - 1));
  });
});

document.querySelectorAll("[data-prev-step]").forEach((button) => {
  button.addEventListener("click", () => {
    setStep(Math.max(currentStep - 1, 0));
  });
});

document.querySelectorAll("[data-run-prefill]").forEach((button) => {
  button.addEventListener("click", handlePrefill);
});

document.querySelectorAll("[data-fill-example]").forEach((button) => {
  button.addEventListener("click", () => {
    ideaField.value = "운영팀의 반복 요청을 자동 분류하고, 승인과 작업 생성을 한 화면에서 처리하는 AI 워크스페이스";
    updatePreview();
  });
});

document.querySelectorAll("[data-quick-select]").forEach((button) => {
  button.addEventListener("click", () => {
    setChipValue("persona", "ops-manager");
    setChipValue("intent", "automate-workflow");
    setChipValue("vibe", "premium");
    setChipValue("launch_speed", "this-month");
  });
});

form?.addEventListener("input", updatePreview);

updatePreview();
setStep(0);
