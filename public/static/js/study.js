/**
 * ResumeAI Universal Adaptive Study Center Client Logic (Milestone 2)
 * Handles:
 * - Dynamic level switching (Beginner, Intermediate, Advanced)
 * - Educational control triggers (Simpler, Deeper, Hint, Example)
 * - Try-It-Yourself interaction and practice tracking
 * - 3-5 Question Knowledge Check evaluation with immediate feedback
 * - Transparent mastery update without page reload
 * - Student personal notes autosave
 */

document.addEventListener('DOMContentLoaded', function () {
    initLevelSwitcher();
    initAdaptiveTriggers();
    initTryItYourself();
    initKnowledgeCheck();
    initNotesAutosave();
    initReadingProgressObserver();
});

// =============================================================================
// 1. Adaptive Level Switcher
// =============================================================================

function initLevelSwitcher() {
    const levelBtns = document.querySelectorAll('.study-level-btn');
    if (!levelBtns.length) return;

    levelBtns.forEach(btn => {
        btn.addEventListener('click', function () {
            const selectedLevel = this.dataset.level;
            setLevel(selectedLevel);
        });
    });
}

function setLevel(level) {
    // 1. Update button states
    document.querySelectorAll('.study-level-btn').forEach(b => {
        if (b.dataset.level === level) {
            b.classList.add('active');
        } else {
            b.classList.remove('active');
        }
    });

    // 2. Toggle content containers
    document.querySelectorAll('.study-level-content').forEach(el => {
        if (el.dataset.level === level) {
            el.style.display = 'block';
        } else {
            el.style.display = 'none';
        }
    });

    // 3. Persist preference to backend
    const topicIdInput = document.getElementById('currentTopicId');
    if (topicIdInput && topicIdInput.value) {
        fetch('/api/study/progress', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-Requested-With': 'XMLHttpRequest'
            },
            body: JSON.stringify({
                topic_id: topicIdInput.value,
                action: 'read',
                level: level
            })
        }).catch(err => console.debug('Progress update notice:', err));
    }
}

// =============================================================================
// 2. Educational Control Triggers
// =============================================================================

function initAdaptiveTriggers() {
    const btnSimpler = document.getElementById('btnExplainSimpler');
    const btnDeeper = document.getElementById('btnExplainDeeper');
    const btnExample = document.getElementById('btnShowExample');
    const btnHint = document.getElementById('btnGiveHint');

    if (btnSimpler) {
        btnSimpler.addEventListener('click', function () {
            setLevel('beginner');
            const target = document.getElementById('sectionExplanation');
            if (target) target.scrollIntoView({ behavior: 'smooth' });
        });
    }

    if (btnDeeper) {
        btnDeeper.addEventListener('click', function () {
            setLevel('advanced');
            const target = document.getElementById('sectionExplanation');
            if (target) target.scrollIntoView({ behavior: 'smooth' });
        });
    }

    if (btnExample) {
        btnExample.addEventListener('click', function () {
            const workedEx = document.getElementById('sectionWorkedExample');
            if (workedEx) {
                workedEx.scrollIntoView({ behavior: 'smooth' });
                workedEx.style.boxShadow = '0 0 20px rgba(56, 189, 248, 0.4)';
                setTimeout(() => { workedEx.style.boxShadow = ''; }, 1500);
            }
        });
    }

    if (btnHint) {
        btnHint.addEventListener('click', function () {
            const hintBox = document.getElementById('tryHintDrawer');
            if (hintBox) {
                hintBox.style.display = (hintBox.style.display === 'block') ? 'none' : 'block';
                hintBox.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
            }
        });
    }
}

// =============================================================================
// 3. Try It Yourself Practice
// =============================================================================

function initTryItYourself() {
    const btnToggleHint = document.getElementById('btnToggleHint');
    const hintBox = document.getElementById('tryHintDrawer');
    const btnToggleSolution = document.getElementById('btnToggleSolution');
    const solutionBox = document.getElementById('trySolutionDrawer');
    const topicIdInput = document.getElementById('currentTopicId');

    if (btnToggleHint && hintBox) {
        btnToggleHint.addEventListener('click', function () {
            const isHidden = (hintBox.style.display === 'none' || !hintBox.style.display);
            hintBox.style.display = isHidden ? 'block' : 'none';
            btnToggleHint.textContent = isHidden ? 'Hide Hint' : '💡 Need a Hint?';
        });
    }

    if (btnToggleSolution && solutionBox) {
        btnToggleSolution.addEventListener('click', function () {
            const isHidden = (solutionBox.style.display === 'none' || !solutionBox.style.display);
            solutionBox.style.display = isHidden ? 'block' : 'none';
            btnToggleSolution.textContent = isHidden ? 'Hide Solution' : 'Check Solution';

            // Mark practice completed
            if (isHidden && topicIdInput && topicIdInput.value) {
                fetch('/api/study/progress', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'X-Requested-With': 'XMLHttpRequest'
                    },
                    body: JSON.stringify({
                        topic_id: topicIdInput.value,
                        action: 'practice'
                    })
                })
                .then(res => res.json())
                .then(data => {
                    if (data.success && data.progress) {
                        updateMasteryUI(data.progress);
                    }
                })
                .catch(err => console.debug('Practice progress error:', err));
            }
        });
    }
}

// =============================================================================
// 4. Topic Knowledge Check (3-5 Targeted Questions)
// =============================================================================

function initKnowledgeCheck() {
    const submitBtn = document.getElementById('btnSubmitKnowledgeCheck');
    if (!submitBtn) return;

    submitBtn.addEventListener('click', function () {
        const topicIdInput = document.getElementById('currentTopicId');
        if (!topicIdInput || !topicIdInput.value) return;

        const qCards = document.querySelectorAll('.study-kc-question-card');
        const answers = {};
        let allAnswered = true;

        qCards.forEach(card => {
            const qId = card.dataset.questionId;
            const checkedRadio = card.querySelector(`input[name="ans_${qId}"]:checked`);
            if (checkedRadio) {
                answers[qId] = parseInt(checkedRadio.value, 10);
            } else {
                allAnswered = false;
            }
        });

        if (!allAnswered) {
            alert('Please select an answer for all questions before submitting.');
            return;
        }

        submitBtn.disabled = true;
        submitBtn.textContent = 'Evaluating Answers...';

        fetch('/api/study/knowledge-check', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-Requested-With': 'XMLHttpRequest'
            },
            body: JSON.stringify({
                topic_id: topicIdInput.value,
                answers: answers
            })
        })
        .then(res => res.json())
        .then(data => {
            submitBtn.disabled = false;
            submitBtn.textContent = 'Re-check Concept';

            if (!data.success) {
                alert(data.error || 'Failed to evaluate knowledge check.');
                return;
            }

            renderKnowledgeCheckResults(data.result);
        })
        .catch(err => {
            submitBtn.disabled = false;
            submitBtn.textContent = 'Check Answers';
            console.error('Knowledge check error:', err);
            alert('An error occurred while evaluating answers.');
        });
    });
}

function renderKnowledgeCheckResults(result) {
    // 1. Show individual question feedback
    if (result.detailed_results) {
        result.detailed_results.forEach(item => {
            const card = document.querySelector(`.study-kc-question-card[data-question-id="${item.question_id}"]`);
            if (!card) return;

            const feedbackBox = card.querySelector('.study-kc-feedback-box');
            if (feedbackBox) {
                feedbackBox.style.display = 'block';
                if (item.is_correct) {
                    feedbackBox.className = 'study-kc-feedback-box study-kc-feedback-correct';
                    feedbackBox.innerHTML = `<strong>✓ Correct!</strong> ${escapeHtml(item.explanation)}`;
                } else {
                    feedbackBox.className = 'study-kc-feedback-box study-kc-feedback-incorrect';
                    feedbackBox.innerHTML = `<strong>✗ Let's review:</strong> ${escapeHtml(item.explanation)}`;
                }
            }
        });
    }

    // 2. Show overall result banner
    const resultBanner = document.getElementById('kcResultBanner');
    if (resultBanner) {
        resultBanner.style.display = 'block';
        const titleEl = document.getElementById('kcResultTitle');
        const descEl = document.getElementById('kcResultDesc');
        const scoreEl = document.getElementById('kcResultScore');

        if (scoreEl) scoreEl.textContent = `${result.score_percentage}%`;
        if (titleEl) {
            titleEl.textContent = result.passed ? 'Concept Understood!' : "Let's Review This Concept";
            titleEl.style.color = result.passed ? '#34d399' : '#fbbf24';
        }
        if (descEl) {
            descEl.textContent = result.feedback;
        }

        resultBanner.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
    }

    // 3. Update Mastery Meter
    if (result.progress) {
        updateMasteryUI(result.progress);
    }
}

function updateMasteryUI(progress) {
    const pctEl = document.getElementById('masteryPercentageText');
    const fillEl = document.getElementById('masteryBarFill');
    const uEl = document.getElementById('scoreUnderstanding');
    const pEl = document.getElementById('scorePractice');
    const cEl = document.getElementById('scoreCheck');
    const statusBadge = document.getElementById('topicStatusBadge');

    if (pctEl) pctEl.textContent = `${progress.mastery_percentage}%`;
    if (fillEl) fillEl.style.width = `${progress.mastery_percentage}%`;
    if (uEl) uEl.textContent = `${progress.understanding_score}%`;
    if (pEl) pEl.textContent = `${progress.practice_score}%`;
    if (cEl) cEl.textContent = `${progress.check_score}%`;

    if (statusBadge) {
        if (progress.status === 'completed') {
            statusBadge.className = 'study-category-badge';
            statusBadge.style.background = 'rgba(52, 211, 153, 0.15)';
            statusBadge.style.color = '#34d399';
            statusBadge.style.borderColor = 'rgba(52, 211, 153, 0.3)';
            statusBadge.textContent = 'Topic Mastered';
        } else {
            statusBadge.textContent = 'In Progress';
        }
    }
}

// =============================================================================
// 5. Personal Study Notes Autosave
// =============================================================================

function initNotesAutosave() {
    const textarea = document.getElementById('studyNotesTextarea');
    const saveBtn = document.getElementById('btnSaveStudyNotes');
    const statusEl = document.getElementById('studyNotesStatus');
    const topicIdInput = document.getElementById('currentTopicId');

    if (!textarea || !topicIdInput) return;

    let debounceTimer = null;

    function saveCurrentNote() {
        if (!topicIdInput.value) return;
        if (statusEl) statusEl.textContent = 'Saving...';

        fetch('/api/study/notes', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-Requested-With': 'XMLHttpRequest'
            },
            body: JSON.stringify({
                topic_id: topicIdInput.value,
                note_text: textarea.value
            })
        })
        .then(res => res.json())
        .then(data => {
            if (statusEl) {
                statusEl.textContent = 'Saved to notebook';
                setTimeout(() => { statusEl.textContent = ''; }, 3000);
            }
        })
        .catch(err => {
            if (statusEl) statusEl.textContent = 'Save failed';
            console.error('Note save error:', err);
        });
    }

    textarea.addEventListener('input', function () {
        if (statusEl) statusEl.textContent = 'Typing...';
        clearTimeout(debounceTimer);
        debounceTimer = setTimeout(saveCurrentNote, 1200);
    });

    if (saveBtn) {
        saveBtn.addEventListener('click', function () {
            clearTimeout(debounceTimer);
            saveCurrentNote();
        });
    }
}

// =============================================================================
// 6. Reading Progress Observer
// =============================================================================

function initReadingProgressObserver() {
    const topicIdInput = document.getElementById('currentTopicId');
    if (!topicIdInput || !topicIdInput.value) return;

    // Send read confirmation once page has been opened and scrolled
    let hasSentRead = false;
    window.addEventListener('scroll', function () {
        if (hasSentRead) return;
        if (window.scrollY > 300) {
            hasSentRead = true;
            fetch('/api/study/progress', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-Requested-With': 'XMLHttpRequest'
                },
                body: JSON.stringify({
                    topic_id: topicIdInput.value,
                    action: 'read',
                    level: 'intermediate'
                })
            }).catch(e => {});
        }
    }, { passive: true });
}

function escapeHtml(str) {
    if (!str) return '';
    return str
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;')
        .replace(/'/g, '&#039;');
}
