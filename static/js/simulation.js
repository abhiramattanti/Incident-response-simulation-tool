// NIST Simulation Room Interactivity Engine

document.addEventListener('DOMContentLoaded', () => {
    const decisionForm = document.getElementById('decision-form');
    const hintBtn = document.getElementById('hint-btn');

    if (decisionForm) {
        decisionForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            const formData = new FormData(decisionForm);
            const sessionId = decisionForm.dataset.sessionId;

            try {
                const response = await fetch(`/simulation/room/${sessionId}/submit-decision`, {
                    method: 'POST',
                    body: formData
                });
                const data = await response.json();

                if (data.success) {
                    showDecisionFeedbackModal(data);
                } else {
                    showToast(data.message || 'Error submitting decision', 'danger');
                }
            } catch (err) {
                console.error(err);
                showToast('Failed to connect to simulation server.', 'danger');
            }
        });
    }

    if (hintBtn) {
        hintBtn.addEventListener('click', async () => {
            const sessionId = hintBtn.dataset.sessionId;
            try {
                const res = await fetch(`/simulation/room/${sessionId}/hint`);
                const data = await res.json();
                if (data.success) {
                    document.getElementById('hint-text-box').innerText = data.hint;
                    toggleModal('hint-modal', true);
                    const hintUsedInput = document.getElementById('use_hint_input');
                    if (hintUsedInput) hintUsedInput.value = 'true';
                }
            } catch (e) {
                console.error(e);
            }
        });
    }
});

function showDecisionFeedbackModal(data) {
    const modal = document.getElementById('feedback-modal');
    if (!modal) {
        window.location.reload();
        return;
    }

    const titleEl = document.getElementById('feedback-title');
    const bodyEl = document.getElementById('feedback-body');
    const iconEl = document.getElementById('feedback-icon');
    const nextBtn = document.getElementById('feedback-next-btn');

    if (data.is_correct) {
        titleEl.className = 'text-2xl font-bold text-emerald-400';
        titleEl.innerText = 'CORRECT DECISION (+100 PTS)';
        iconEl.className = 'fa-solid fa-circle-check text-5xl text-emerald-400 mb-4';
    } else {
        titleEl.className = 'text-2xl font-bold text-rose-400';
        titleEl.innerText = 'SUB-OPTIMAL DECISION (-50 PTS)';
        iconEl.className = 'fa-solid fa-triangle-exclamation text-5xl text-rose-400 mb-4';
    }

    bodyEl.innerHTML = `
        <div class="mb-4">
            <span class="text-gray-400 text-sm">Correct Option:</span>
            <span class="font-bold text-cyan-300 ml-1">Option ${data.correct_option}</span>
        </div>
        <p class="text-gray-300 text-sm leading-relaxed border-t border-gray-700 pt-3">${data.explanation}</p>
    `;

    nextBtn.onclick = () => {
        if (data.is_completed) {
            window.location.href = `/simulation/results/${decisionForm.dataset.sessionId}`;
        } else {
            window.location.reload();
        }
    };

    toggleModal('feedback-modal', true);
}

function switchTab(tabName) {
    const tabs = ['tab-decision', 'tab-logs', 'tab-evidence', 'tab-network', 'tab-mitre'];
    tabs.forEach(t => {
        const el = document.getElementById(t);
        const btn = document.getElementById(`btn-${t}`);
        if (el) el.classList.add('hidden');
        if (btn) btn.classList.remove('border-cyan-400', 'text-cyan-400', 'bg-cyan-950/40');
    });

    const activeEl = document.getElementById(`tab-${tabName}`);
    const activeBtn = document.getElementById(`btn-tab-${tabName}`);

    if (activeEl) activeEl.classList.remove('hidden');
    if (activeBtn) activeBtn.classList.add('border-cyan-400', 'text-cyan-400', 'bg-cyan-950/40');
}
