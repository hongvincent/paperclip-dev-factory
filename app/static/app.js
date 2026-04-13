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
const summaryCache = document.querySelector("[data-prefill-summary-cache]");
const ideaField = document.querySelector('textarea[name="idea"]');
const targetUsersField = document.querySelector('textarea[name="target_users"]');
const featuresField = document.querySelector('textarea[name="must_have_features"]');
const constraintsField = document.querySelector('textarea[name="constraints"]');
const submitButton = document.querySelector("[data-submit-button]");
const submitFeedbackPanel = document.querySelector("[data-submit-feedback]");
const submitFeedbackTitle = document.querySelector("[data-submit-feedback-title]");
const submitFeedbackBody = document.querySelector("[data-submit-feedback-body]");
const resultCard = document.querySelector("[data-result-card]");
const stepErrors = new Map(
  Array.from(document.querySelectorAll("[data-step-error]")).map((node) => [
    Number(node.dataset.stepError),
    node,
  ]),
);

const personaTargets = {
  "solo-founder": "아이디어를 빠르게 검증하고 싶은 1인 창업자와 초기 운영자",
  "ops-manager": "반복 요청과 승인 플로우를 줄이고 싶은 운영 매니저와 팀 리드",
  creator: "콘텐츠·커뮤니티·팬 경험을 빠르게 출시하려는 크리에이터 팀",
  agency: "클라이언트별 워크플로를 표준화하고 싶은 에이전시 운영팀",
  "team-lead": "내부 툴과 실험 프로젝트를 빠르게 검증하려는 팀 리드",
};

const intentFeatures = {
  "launch-product": ["AI 요구사항 정리", "베타 온보딩 플로우", "출시 체크리스트"],
  "automate-workflow": ["AI 요청 분류", "자동 작업 생성", "승인 큐"],
  "internal-tool": ["업무 폼 생성", "내부 권한별 화면", "운영 로그 보드"],
  "client-delivery": ["클라이언트별 워크스페이스", "상태 공유 보드", "리뷰 요청 자동화"],
};

const intentLabels = {
  "launch-product": "제품 출시",
  "automate-workflow": "운영 자동화",
  "internal-tool": "내부 툴 구축",
  "client-delivery": "클라이언트 납품",
};

const vibePrefix = {
  premium: "프리미엄 감도의",
  bold: "에너지 있는",
  minimal: "군더더기 없는",
  playful: "가볍고 친근한",
};

const launchConstraints = {
  "this-week": ["이번 주 내 데모 가능한 범위로 MVP를 제한", "핵심 흐름 한두 개만 우선 출시"],
  "this-month": ["한 달 내 출시 가능하도록 범위를 통제", "핵심 자동화 시나리오에 집중"],
  "research-first": ["가설 검증과 사용자 인터뷰용 경험에 집중", "지표 수집 가능한 프로토타입부터 구성"],
};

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

function setStepError(stepIndex, message) {
  const node = stepErrors.get(stepIndex);
  if (!node) {
    return;
  }
  node.textContent = message;
  node.hidden = !message;
}

function clearStepError(stepIndex) {
  setStepError(stepIndex, "");
}
function setSubmitButtonLoading(isLoading) {
  if (!submitButton) {
    return;
  }
  submitButton.disabled = isLoading;
  submitButton.dataset.loading = String(isLoading);
  submitButton.textContent = isLoading
    ? submitButton.dataset.loadingLabel || "청사진 생성 중…"
    : submitButton.dataset.defaultLabel || "청사진 만들기";
}

function setSubmitFeedback(state, title, body) {
  if (!submitFeedbackPanel || !submitFeedbackTitle || !submitFeedbackBody) {
    return;
  }
  submitFeedbackPanel.hidden = false;
  submitFeedbackPanel.dataset.state = state;
  submitFeedbackTitle.textContent = title;
  submitFeedbackBody.textContent = body;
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

function validateStep(stepIndex) {
  if (stepIndex === 0) {
    const idea = ideaField.value.trim();
    if (!idea || idea.length < 12) {
      setStepError(0, "아이디어는 최소 12자 이상 입력해주세요.");
      return false;
    }
    clearStepError(0);
  }

  if (stepIndex === 1) {
    if (!hiddenPersona.value || !hiddenIntent.value || !hiddenVibe.value || !hiddenLaunchSpeed.value) {
      setStepError(1, "먼저 온보딩 선택 항목(역할/의도/톤/속도)을 모두 채워주세요.");
      return false;
    }
    clearStepError(1);
  }

  return true;
}

function goToStep(targetIndex) {
  const safeIndex = Math.max(0, Math.min(targetIndex, steps.length - 1));

  if (safeIndex <= currentStep) {
    setStep(safeIndex);
    return;
  }

  for (let stepIndex = currentStep; stepIndex < safeIndex; stepIndex += 1) {
    if (!validateStep(stepIndex)) {
      setStep(stepIndex);
      return;
    }
  }

  setStep(safeIndex);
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
  if (hiddenPersona.value && hiddenIntent.value && hiddenVibe.value && hiddenLaunchSpeed.value) {
    clearStepError(1);
  }
  updatePreview();
}

function updatePreview() {
  const defaultName = ideaField.value.trim() || "Your factory concept";
  previewName.textContent = defaultName;
  previewSummary.textContent =
    summaryCache?.value ||
    (hiddenIntent.value && hiddenVibe.value
      ? `${vibePrefix[hiddenVibe.value]} ${intentLabels[hiddenIntent.value]} 경험을 위한 AI 런치 패드`
      : "짧은 아이디어만 입력해도 AI가 사용자층과 핵심 기능을 먼저 제안합니다.");
  previewAudience.textContent =
    targetUsersField.value.trim() ||
    personaTargets[hiddenPersona.value] ||
    "AI가 추천한 타깃 사용자가 여기에 표시됩니다.";

  const features = parseLines(featuresField.value);
  if (features.length) {
    renderList(previewFeatures, features, "핵심 기능이 여기에 표시됩니다.");
  } else {
    renderList(
      previewFeatures,
      intentFeatures[hiddenIntent.value] || [],
      "핵심 기능이 여기에 표시됩니다.",
    );
  }

  const constraints = parseLines(constraintsField.value);
  if (constraints.length) {
    renderList(previewConstraints, constraints, "제약 조건이 여기에 표시됩니다.");
  } else {
    renderList(
      previewConstraints,
      launchConstraints[hiddenLaunchSpeed.value] || [],
      "제약 조건이 여기에 표시됩니다.",
    );
  }
}

function revealResultCard() {
  if (!resultCard || resultCard.dataset.resultReady !== "true") {
    return;
  }
  resultCard.dataset.highlighted = "true";
  const rect = resultCard.getBoundingClientRect();
  if (rect.top > window.innerHeight * 0.35 || rect.bottom > window.innerHeight) {
    resultCard.scrollIntoView({ behavior: "smooth", block: "start" });
  }
  resultCard.focus({ preventScroll: true });
}

async function handlePrefill() {
  const payload = {
    idea: ideaField.value.trim(),
    persona: hiddenPersona.value,
    intent: hiddenIntent.value,
    vibe: hiddenVibe.value,
    launch_speed: hiddenLaunchSpeed.value,
  };

  if (!validateStep(0)) {
    setStep(0);
    return;
  }

  if (!validateStep(1)) {
    setStep(1);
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
    setStep(2);
    statusBox.textContent =
      "AI 초안 생성에 실패했습니다. 현재 입력 상태를 그대로 유지한 채 수동 수정이 가능합니다.";
    statusBox.dataset.state = "error";
    updatePreview();
  }
}

document.querySelectorAll(".choice-chip").forEach((button) => {
  button.addEventListener("click", () => {
    setChipValue(button.dataset.target, button.dataset.value);
  });
});

document.querySelectorAll("[data-next-step]").forEach((button) => {
  button.addEventListener("click", () => {
    goToStep(currentStep + 1);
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
    clearStepError(0);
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

progressDots.forEach((button, index) => {
  button.addEventListener("click", () => {
    goToStep(index);
  });
});

form?.addEventListener("input", () => {
  if (ideaField.value.trim().length >= 12) {
    clearStepError(0);
  }
  updatePreview();
});

form?.addEventListener("submit", () => {
  setSubmitButtonLoading(true);
  setSubmitFeedback(
    "loading",
    "청사진 생성 중",
    "입력값을 검증하고 결과 카드에 Approval, Agent hires, Dashboard 상태를 준비하고 있습니다.",
  );
});
[
  ["persona", hiddenPersona.value],
  ["intent", hiddenIntent.value],
  ["vibe", hiddenVibe.value],
  ["launch_speed", hiddenLaunchSpeed.value],
].forEach(([target, value]) => {
  if (value) {
    setChipValue(target, value);
  }
});

updatePreview();

if (statusBox && (summaryCache?.value || targetUsersField.value.trim() || featuresField.value.trim())) {
  statusBox.textContent = "초안이 준비되었습니다. 내용을 확인한 뒤 제출하세요.";
  statusBox.dataset.state = "success";
}

setStep(Number(form?.dataset.initialStep || 0));
revealResultCard();
