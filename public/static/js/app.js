/**
 * ResumeAI - Core Vanilla JavaScript Application
 * Handles file ingestion, validation, drag-and-drop UX, and submission.
 */

document.addEventListener('DOMContentLoaded', () => {
    // DOM Elements
    const dropZone = document.getElementById('dropZone');
    const fileInput = document.getElementById('resumeFileInput');
    const dropZoneEmpty = document.getElementById('dropZoneEmpty');
    const filePreviewCard = document.getElementById('filePreviewCard');
    const previewFileName = document.getElementById('previewFileName');
    const previewFileSize = document.getElementById('previewFileSize');
    const previewTypeBadge = document.getElementById('previewTypeBadge');
    const removeFileBtn = document.getElementById('removeFileBtn');
    
    const targetRoleInput = document.getElementById('targetRoleInput');
    const rolePills = document.querySelectorAll('.role-pill');
    
    const jdTextarea = document.getElementById('jdInput') || document.getElementById('jobDescriptionInput');
    const jdCounter = document.getElementById('jdCounter');
    
    const uploadForm = document.getElementById('resumeUploadForm');
    const submitBtn = document.getElementById('submitBtn') || document.getElementById('analyzeSubmitBtn');
    const btnSpinner = document.getElementById('submitSpinner') || document.getElementById('btnSpinner');
    const btnIcon = document.getElementById('btnIcon');
    const btnText = document.getElementById('submitBtnText') || document.getElementById('btnText');
    
    // Genuine Analysis State Card elements (ROLE 5, 6, 7, 10)
    const analysisStatusCard = document.getElementById('analysisStatusCard');
    const analysisStateProcessing = document.getElementById('analysisStateProcessing');
    const analysisStateCompleted = document.getElementById('analysisStateCompleted');
    const analysisStateFailed = document.getElementById('analysisStateFailed');
    const analysisTargetRoleDisplay = document.getElementById('analysisTargetRoleDisplay');
    const analysisFileNameDisplay = document.getElementById('analysisFileNameDisplay');
    const btnViewReport = document.getElementById('btnViewReport');
    const btnViewCareer = document.getElementById('btnViewCareer');
    const btnRetryAnalysis = document.getElementById('btnRetryAnalysis');
    const analysisErrorDesc = document.getElementById('analysisErrorDesc');

    const fileError = document.getElementById('fileError');
    const roleError = document.getElementById('roleError');
    const jdError = document.getElementById('jdError');
    
    const statusBanner = document.getElementById('statusBanner');
    const statusBannerDesc = document.getElementById('statusBannerDesc');
    const viewReportBtn = document.getElementById('viewReportBtn');
    const viewCareerBtn = document.getElementById('viewCareerBtn');
    
    const mobileMenuBtn = document.getElementById('mobileMenuBtn');
    const navMenu = document.getElementById('navMenu');
    const globalSidebar = document.getElementById('globalSidebar');
    const sidebarBackdrop = document.getElementById('sidebarBackdrop');

    // Constants
    const MAX_FILE_SIZE_BYTES = 10 * 1024 * 1024; // 10 MB
    const ALLOWED_EXTENSIONS = ['pdf', 'docx'];

    // -------------------------------------------------------------------------
    // Mobile Menu & Sidebar Drawer Toggle
    // -------------------------------------------------------------------------
    function setSidebarOpen(isOpen) {
        if (globalSidebar) {
            globalSidebar.classList.toggle('open', isOpen);
        }
        if (sidebarBackdrop) {
            sidebarBackdrop.classList.toggle('open', isOpen);
        }
        if (mobileMenuBtn) {
            mobileMenuBtn.setAttribute('aria-expanded', isOpen ? 'true' : 'false');
        }
    }

    if (mobileMenuBtn && globalSidebar) {
        mobileMenuBtn.addEventListener('click', (e) => {
            e.stopPropagation();
            const isOpen = !globalSidebar.classList.contains('open');
            setSidebarOpen(isOpen);
        });
    } else if (mobileMenuBtn && navMenu) {
        mobileMenuBtn.addEventListener('click', () => {
            navMenu.classList.toggle('open');
        });
    }

    if (sidebarBackdrop) {
        sidebarBackdrop.addEventListener('click', () => setSidebarOpen(false));
    }

    if (globalSidebar) {
        globalSidebar.querySelectorAll('.ref-nav-link').forEach(link => {
            link.addEventListener('click', () => {
                if (window.innerWidth <= 900) {
                    setSidebarOpen(false);
                }
            });
        });
    }

    // -------------------------------------------------------------------------
    // Quick-Select Role Pills
    // -------------------------------------------------------------------------
    if (rolePills.length > 0 && targetRoleInput) {
        rolePills.forEach(pill => {
            pill.addEventListener('click', () => {
                const roleValue = pill.getAttribute('data-role');
                targetRoleInput.value = roleValue;
                
                // Update active styles
                rolePills.forEach(p => p.classList.remove('active'));
                pill.classList.add('active');
                
                clearFieldError(roleError);
                targetRoleInput.focus();
            });
        });

        // Unset active pill if user types custom role
        targetRoleInput.addEventListener('input', () => {
            clearFieldError(roleError);
            const currentVal = targetRoleInput.value.trim().toLowerCase();
            rolePills.forEach(pill => {
                if (pill.getAttribute('data-role').toLowerCase() === currentVal) {
                    pill.classList.add('active');
                } else {
                    pill.classList.remove('active');
                }
            });
        });
    }

    // -------------------------------------------------------------------------
    // Job Description Character Counter
    // -------------------------------------------------------------------------
    if (jdTextarea && jdCounter) {
        const updateCounter = () => {
            const currentLength = jdTextarea.value.length;
            jdCounter.textContent = `${currentLength.toLocaleString()} / 20,000`;
            if (currentLength > 20000) {
                jdCounter.style.color = '#ef4444';
            } else {
                jdCounter.style.color = '';
            }
        };

        jdTextarea.addEventListener('input', () => {
            clearFieldError(jdError);
            updateCounter();
        });
        updateCounter();
    }

    // -------------------------------------------------------------------------
    // Drag & Drop File Upload Interactions
    // -------------------------------------------------------------------------
    if (dropZone && fileInput) {
        // Click on dropzone opens native file picker (except when clicking remove button)
        dropZone.addEventListener('click', (e) => {
            if (e.target.closest('#removeFileBtn')) return;
            fileInput.click();
        });

        const chooseResumeBtn = document.getElementById('chooseResumeBtn');
        if (chooseResumeBtn) {
            chooseResumeBtn.addEventListener('click', (e) => {
                e.stopPropagation();
                fileInput.click();
            });
        }

        // Keyboard accessibility
        dropZone.addEventListener('keydown', (e) => {
            if (e.key === 'Enter' || e.key === ' ') {
                e.preventDefault();
                fileInput.click();
            }
        });

        // Drag Events
        ['dragenter', 'dragover'].forEach(eventName => {
            dropZone.addEventListener(eventName, (e) => {
                e.preventDefault();
                e.stopPropagation();
                dropZone.classList.add('is-dragover');
            });
        });

        ['dragleave', 'dragend', 'drop'].forEach(eventName => {
            dropZone.addEventListener(eventName, (e) => {
                e.preventDefault();
                e.stopPropagation();
                dropZone.classList.remove('is-dragover');
            });
        });

        // Drop Event
        dropZone.addEventListener('drop', (e) => {
            const dt = e.dataTransfer;
            if (dt && dt.files && dt.files.length > 0) {
                handleFileSelection(dt.files[0]);
            }
        });

        // File Input Change Event
        fileInput.addEventListener('change', () => {
            if (fileInput.files && fileInput.files.length > 0) {
                handleFileSelection(fileInput.files[0]);
            }
        });

        // Remove File Button
        if (removeFileBtn) {
            removeFileBtn.addEventListener('click', (e) => {
                e.stopPropagation();
                resetFileSelection();
            });
        }
    }

    /**
     * Validate and preview a selected file
     */
    function handleFileSelection(file) {
        clearFieldError(fileError);
        
        if (!file) return;

        const fileName = file.name;
        const fileExt = fileName.split('.').pop().toLowerCase();
        
        // Check extension
        if (!ALLOWED_EXTENSIONS.includes(fileExt)) {
            showFieldError(fileError, `Unsupported file format (.${fileExt}). Please upload a .PDF or .DOCX file.`);
            resetFileInputOnly();
            return;
        }

        // Check file size
        if (file.size === 0) {
            showFieldError(fileError, 'The selected file is empty (0 bytes). Please select a valid document.');
            resetFileInputOnly();
            return;
        }

        if (file.size > MAX_FILE_SIZE_BYTES) {
            showFieldError(fileError, `File size (${formatFileSize(file.size)}) exceeds the 10 MB limit.`);
            resetFileInputOnly();
            return;
        }

        // Sync with input files if dropped via drag-and-drop
        if (fileInput.files[0] !== file) {
            try {
                const dataTransfer = new DataTransfer();
                dataTransfer.items.add(file);
                fileInput.files = dataTransfer.files;
            } catch (err) {
                // Fallback for older browsers
                console.warn('DataTransfer sync fallback:', err);
            }
        }

        // Show preview
        previewFileName.textContent = fileName;
        previewFileSize.textContent = formatFileSize(file.size);
        previewTypeBadge.textContent = fileExt.toUpperCase();
        
        if (fileExt === 'pdf') {
            previewTypeBadge.style.background = 'linear-gradient(135deg, #ef4444 0%, #dc2626 100%)';
        } else {
            previewTypeBadge.style.background = 'linear-gradient(135deg, #2563eb 0%, #1d4ed8 100%)';
        }

        dropZoneEmpty.style.display = 'none';
        filePreviewCard.style.display = 'flex';
        
        // Hide previous status banner if any
        if (statusBanner) statusBanner.style.display = 'none';
    }

    function resetFileInputOnly() {
        if (fileInput) fileInput.value = '';
    }

    function resetFileSelection() {
        resetFileInputOnly();
        if (dropZoneEmpty) dropZoneEmpty.style.display = 'flex';
        if (filePreviewCard) filePreviewCard.style.display = 'none';
        clearFieldError(fileError);
    }

    function formatFileSize(bytes) {
        if (bytes < 1024) return bytes + ' B';
        if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB';
        return (bytes / (1024 * 1024)).toFixed(2) + ' MB';
    }

    function showFieldError(element, msg) {
        if (!element) return;
        element.textContent = msg;
        element.style.display = 'block';
    }

    function clearFieldError(element) {
        if (!element) return;
        element.textContent = '';
        element.style.display = 'none';
    }

    // -------------------------------------------------------------------------
    // Form Submission & Validation (AJAX + Progressive Fallback)
    // -------------------------------------------------------------------------
    if (uploadForm) {
        uploadForm.addEventListener('submit', async (e) => {
            e.preventDefault();

            // Clear errors
            clearFieldError(fileError);
            clearFieldError(roleError);
            clearFieldError(jdError);
            if (statusBanner) statusBanner.style.display = 'none';

            let hasError = false;

            // 1. Validate File
            if (!fileInput.files || fileInput.files.length === 0) {
                showFieldError(fileError, 'Please select a resume file (.pdf or .docx) to continue.');
                hasError = true;
            } else {
                const file = fileInput.files[0];
                const fileExt = file.name.split('.').pop().toLowerCase();
                if (!ALLOWED_EXTENSIONS.includes(fileExt)) {
                    showFieldError(fileError, `Unsupported file format (.${fileExt}). Please upload a .PDF or .DOCX file.`);
                    hasError = true;
                } else if (file.size === 0) {
                    showFieldError(fileError, 'The selected file is empty (0 bytes). Please upload a valid resume.');
                    hasError = true;
                } else if (file.size > MAX_FILE_SIZE_BYTES) {
                    showFieldError(fileError, `File size (${formatFileSize(file.size)}) exceeds the 10 MB limit.`);
                    hasError = true;
                }
            }

            // 2. Validate Target Role
            const roleVal = targetRoleInput ? targetRoleInput.value.trim() : '';
            if (!roleVal) {
                showFieldError(roleError, 'Target job role is required. Please specify a role.');
                hasError = true;
            } else if (roleVal.length < 2) {
                showFieldError(roleError, 'Target job role must be at least 2 characters long.');
                hasError = true;
            } else if (roleVal.length > 100) {
                showFieldError(roleError, 'Target job role cannot exceed 100 characters.');
                hasError = true;
            }

            // 3. Validate Optional Job Description length
            const jdVal = jdTextarea ? jdTextarea.value.trim() : '';
            if (jdVal.length > 20000) {
                showFieldError(jdError, 'Job description cannot exceed 20,000 characters.');
                hasError = true;
            }

            if (hasError) {
                return;
            }

            // Set loading state and immediately display genuine "Analyzing your resume..." state (ROLE 3, 5, 10)
            setSubmitLoading(true);
            if (analysisStatusCard) {
                analysisStatusCard.style.display = 'block';
                if (analysisStateProcessing) analysisStateProcessing.style.display = 'block';
                if (analysisStateCompleted) analysisStateCompleted.style.display = 'none';
                if (analysisStateFailed) analysisStateFailed.style.display = 'none';
                if (analysisTargetRoleDisplay) analysisTargetRoleDisplay.textContent = roleVal;
                if (analysisFileNameDisplay && fileInput.files[0]) analysisFileNameDisplay.textContent = fileInput.files[0].name;
                analysisStatusCard.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
            }

            // Prepare FormData
            const formData = new FormData();
            formData.append('resume_file', fileInput.files[0]);
            formData.append('target_role', roleVal);
            if (jdVal) {
                formData.append('job_description', jdVal);
            }

            try {
                const response = await fetch(uploadForm.action, {
                    method: 'POST',
                    body: formData,
                    headers: {
                        'X-Requested-With': 'XMLHttpRequest'
                    }
                });

                const data = await response.json();

                if (response.ok && data.success) {
                    // State 3: Completed (ROLE 5, 8, 10)
                    if (analysisStatusCard) {
                        if (analysisStateProcessing) analysisStateProcessing.style.display = 'none';
                        if (analysisStateCompleted) analysisStateCompleted.style.display = 'block';
                        if (btnViewReport && data.submission_id) {
                            btnViewReport.href = `/analyze?id=${data.submission_id}`;
                        }
                        if (btnViewCareer && data.submission_id) {
                            btnViewCareer.href = `/career/dashboard?id=${data.submission_id}`;
                        }
                        analysisStatusCard.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
                    }

                    // Existing status banner support if present
                    if (statusBanner) {
                        statusBanner.style.display = 'flex';
                        statusBannerDesc.textContent = data.message || "Resume uploaded and analyzed successfully.";
                        if (viewReportBtn && data.submission_id) {
                            viewReportBtn.href = `/analyze?id=${data.submission_id}`;
                        }
                        if (viewCareerBtn && data.submission_id) {
                            viewCareerBtn.href = `/career/dashboard?id=${data.submission_id}`;
                            viewCareerBtn.style.display = 'inline-flex';
                        }
                    }

                    // PRESERVE EXISTING NOTIFICATION (ROLE 8)
                    showToast('success', data.message || 'Analysis complete! Your personalized career roadmap is ready.');
                } else {
                    // Handle validation errors or failure state (ROLE 5, 10)
                    if (data.errors) {
                        if (analysisStatusCard) analysisStatusCard.style.display = 'none';
                        if (data.errors.file) showFieldError(fileError, data.errors.file);
                        if (data.errors.role) showFieldError(roleError, data.errors.role);
                        if (data.errors.job_description) showFieldError(jdError, data.errors.job_description);
                        if (data.errors.general) showToast('error', data.errors.general);
                    } else {
                        // State 4: Failed
                        if (analysisStatusCard) {
                            if (analysisStateProcessing) analysisStateProcessing.style.display = 'none';
                            if (analysisStateFailed) analysisStateFailed.style.display = 'block';
                            if (analysisErrorDesc && data.message) {
                                analysisErrorDesc.textContent = data.message;
                            }
                            analysisStatusCard.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
                        }
                        showToast('error', data.message || "Analysis couldn't be completed. Please try again.");
                    }
                }
            } catch (err) {
                console.error('Submission request failed:', err);
                // State 4: Failed on network error
                if (analysisStatusCard) {
                    if (analysisStateProcessing) analysisStateProcessing.style.display = 'none';
                    if (analysisStateFailed) analysisStateFailed.style.display = 'block';
                    if (analysisErrorDesc) {
                        analysisErrorDesc.textContent = "A temporary network or server error occurred. Please try again.";
                    }
                    analysisStatusCard.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
                }
                showToast('error', 'Network or server error. Please try again.');
            } finally {
                setSubmitLoading(false);
            }
        });
    }

    // Retry Button Handler (State 4 -> State 1 Ready)
    if (btnRetryAnalysis) {
        btnRetryAnalysis.addEventListener('click', () => {
            if (analysisStatusCard) analysisStatusCard.style.display = 'none';
            if (analysisStateFailed) analysisStateFailed.style.display = 'none';
            if (submitBtn) submitBtn.disabled = false;
            if (targetRoleInput) targetRoleInput.focus();
        });
    }

    function setSubmitLoading(isLoading) {
        if (!submitBtn) return;
        submitBtn.disabled = isLoading;
        if (isLoading) {
            if (btnSpinner) btnSpinner.style.display = 'inline-block';
            if (btnIcon) btnIcon.style.display = 'none';
            if (btnText) btnText.textContent = 'Analyzing your resume…';
        } else {
            if (btnSpinner) btnSpinner.style.display = 'none';
            if (btnIcon) btnIcon.style.display = 'inline-block';
            if (btnText) btnText.innerHTML = '<span class="btn-emoji-rocket">🚀</span> Analyze My Resume';
        }
    }

    /**
     * Safe user-scoped polling controller for background analysis (ROLE 3, 9)
     */
    async function pollAnalysisStatus(submissionId, maxAttempts = 40, intervalMs = 1500) {
        let attempts = 0;
        return new Promise((resolve) => {
            const timer = setInterval(async () => {
                attempts++;
                try {
                    const res = await fetch(`/api/analysis/status/${encodeURIComponent(submissionId)}`, {
                        headers: { 'X-Requested-With': 'XMLHttpRequest' }
                    });
                    if (!res.ok) {
                        if (attempts >= maxAttempts) {
                            clearInterval(timer);
                            resolve({ is_failed: true, message: 'Status check timed out.' });
                        }
                        return;
                    }
                    const statusData = await res.json();
                    if (statusData.is_complete || statusData.is_failed || attempts >= maxAttempts) {
                        clearInterval(timer);
                        resolve(statusData);
                    }
                } catch (err) {
                    if (attempts >= maxAttempts) {
                        clearInterval(timer);
                        resolve({ is_failed: true, message: 'Network issue while checking status.' });
                    }
                }
            }, intervalMs);
        });
    }

    // -------------------------------------------------------------------------
    // Toast Notification System
    // -------------------------------------------------------------------------
    function showToast(type, message) {
        const container = document.getElementById('toastContainer');
        if (!container) return;

        const toast = document.createElement('div');
        toast.className = `toast toast-${type} animate-slide-in`;
        
        let iconSvg = '';
        if (type === 'success') {
            iconSvg = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"></path><polyline points="22 4 12 14.01 9 11.01"></polyline></svg>';
        } else {
            iconSvg = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"></circle><line x1="15" y1="9" x2="9" y2="15"></line><line x1="9" y1="9" x2="15" y2="15"></line></svg>';
        }

        toast.innerHTML = `
            <div class="toast-icon">${iconSvg}</div>
            <div class="toast-content"><p class="toast-message">${escapeHtml(message)}</p></div>
            <button class="toast-close" aria-label="Close notification">&times;</button>
        `;

        toast.querySelector('.toast-close').addEventListener('click', () => {
            toast.remove();
        });

        container.appendChild(toast);

        // Auto remove after 6 seconds
        setTimeout(() => {
            toast.style.opacity = '0';
            toast.style.transform = 'translateX(20px)';
            setTimeout(() => toast.remove(), 250);
        }, 6000);
    }

    function escapeHtml(text) {
        const map = {
            '&': '&amp;',
            '<': '&lt;',
            '>': '&gt;',
            '"': '&quot;',
            "'": '&#039;'
        };
        return text.replace(/[&<>"']/g, m => map[m]);
    }

    // Auto-dismiss initial server-rendered flash messages
    document.querySelectorAll('.toast').forEach(t => {
        setTimeout(() => {
            t.style.opacity = '0';
            setTimeout(() => t.remove(), 250);
        }, 6000);
    });

    // -------------------------------------------------------------------------
    // Universal Modal Handlers (Auth & Feature Preview)
    // -------------------------------------------------------------------------
    const authModal = document.getElementById('authModal');
    const authModalClose = document.getElementById('authModalClose');
    const navProfileBtn = document.getElementById('navProfile');
    const tabLoginBtn = document.getElementById('tabLoginBtn');
    const tabSignupBtn = document.getElementById('tabSignupBtn');

    if (navProfileBtn && authModal) {
        navProfileBtn.addEventListener('click', () => {
            authModal.style.display = 'flex';
        });
    }

    if (authModalClose && authModal) {
        authModalClose.addEventListener('click', () => {
            authModal.style.display = 'none';
        });
    }

    if (tabLoginBtn && tabSignupBtn) {
        const authForm = document.getElementById('realAuthForm');
        const authNameField = document.getElementById('authNameField');
        const submitBtn = document.getElementById('authSubmitBtn');
        const authAlert = document.getElementById('authAlert');

        let isSignupMode = false;

        tabLoginBtn.addEventListener('click', () => {
            isSignupMode = false;
            tabLoginBtn.classList.add('active');
            tabSignupBtn.classList.remove('active');
            if (authNameField) authNameField.style.display = 'none';
            if (submitBtn) submitBtn.textContent = 'Log In to Workspace';
            if (authAlert) authAlert.style.display = 'none';
        });

        tabSignupBtn.addEventListener('click', () => {
            isSignupMode = true;
            tabSignupBtn.classList.add('active');
            tabLoginBtn.classList.remove('active');
            if (authNameField) authNameField.style.display = 'block';
            if (submitBtn) submitBtn.textContent = 'Create Free Account';
            if (authAlert) authAlert.style.display = 'none';
        });

        if (authForm) {
            authForm.addEventListener('submit', function(e) {
                e.preventDefault();
                const email = document.getElementById('authEmailInput')?.value.trim();
                const password = document.getElementById('authPassInput')?.value;
                const name = document.getElementById('authNameInput')?.value.trim();

                const endpoint = isSignupMode ? '/auth/signup' : '/auth/login';
                const payload = { email, password };
                if (isSignupMode && name) payload.name = name;

                if (submitBtn) {
                    submitBtn.disabled = true;
                    submitBtn.textContent = isSignupMode ? 'Creating Account...' : 'Logging in...';
                }

                fetch(endpoint, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'Accept': 'application/json',
                        'X-Requested-With': 'XMLHttpRequest'
                    },
                    body: JSON.stringify(payload)
                })
                .then(async res => {
                    const data = await res.json().catch(() => ({}));
                    return { ok: res.ok, data };
                })
                .then(({ ok, data }) => {
                    if (ok && data.success) {
                        if (authAlert) {
                            authAlert.style.display = 'block';
                            authAlert.style.background = '#DCFCE7';
                            authAlert.style.color = '#15803D';
                            authAlert.style.border = '1px solid #86EFAC';
                            authAlert.textContent = data.message || (isSignupMode ? 'Account created successfully. Welcome to ResumeAI.' : 'Logged in successfully.');
                        }
                        setTimeout(() => {
                            window.location.href = data.redirect_url || '/dashboard';
                        }, 450);
                    } else {
                        if (submitBtn) {
                            submitBtn.disabled = false;
                            submitBtn.textContent = isSignupMode ? 'Create Free Account' : 'Log In to Workspace';
                        }
                        if (authAlert) {
                            authAlert.style.display = 'block';
                            authAlert.style.background = '#FEE2E2';
                            authAlert.style.color = '#B91C1C';
                            authAlert.style.border = '1px solid #FCA5A5';
                            authAlert.textContent = data.message || 'Authentication error. Please check your credentials.';
                        }
                    }
                })
                .catch(() => {
                    if (submitBtn) {
                        submitBtn.disabled = false;
                        submitBtn.textContent = isSignupMode ? 'Create Free Account' : 'Log In to Workspace';
                    }
                    if (authAlert) {
                        authAlert.style.display = 'block';
                        authAlert.style.background = '#FEE2E2';
                        authAlert.style.color = '#B91C1C';
                        authAlert.style.border = '1px solid #FCA5A5';
                        authAlert.textContent = 'Network error. Please try again.';
                    }
                });
            });
        }
    }

    // One-click Demo Login handler (works across landing page, login page, and auth modal)
    document.querySelectorAll('.js-demo-login-form').forEach(form => {
        form.addEventListener('submit', async function(e) {
            e.preventDefault();
            const btn = form.querySelector('button[type="submit"]');
            const origHtml = btn ? btn.innerHTML : '';
            if (btn) {
                btn.disabled = true;
                btn.textContent = 'Launching Demo Workspace...';
            }
            try {
                const res = await fetch(form.action || '/auth/demo', {
                    method: 'POST',
                    headers: {
                        'Accept': 'application/json',
                        'X-Requested-With': 'XMLHttpRequest'
                    }
                });
                const data = await res.json().catch(() => ({}));
                if (res.ok && data.success) {
                    window.location.href = data.redirect_url || '/dashboard';
                    return;
                }
                showToast('error', data.message || 'Could not start demo session.');
            } catch (err) {
                showToast('error', 'Network error while starting demo session.');
            }
            if (btn) {
                btn.disabled = false;
                btn.innerHTML = origHtml;
            }
        });
    });

    // The "Coming Next" feature modal was removed: every feature it gated is
    // live. nav-feature-trigger now only normalises Study/Practice navigation.

    document.querySelectorAll('.nav-feature-trigger').forEach(trigger => {
        trigger.addEventListener('click', (e) => {
            const feature = trigger.getAttribute('data-feature');
            // All gated features are live. Navigate normally; no "Coming Next"
            // modal is shown for functionality that already exists.
            if (feature === 'study' || feature === 'practice') {
                e.preventDefault();
                window.location.href = feature === 'study' ? '/study' : '/practice';
                return;
            }
            // 'improvements' resolves to the analyzer report's improvement pillar.
            // Let the anchor navigate instead of blocking it behind a modal.
        });
    });

    // Close modals on click outside or Escape key
    window.addEventListener('click', (e) => {
        if (authModal && e.target === authModal) {
            authModal.style.display = 'none';
        }
    });

    window.addEventListener('keydown', (e) => {
        if (e.key === 'Escape') {
            if (authModal) authModal.style.display = 'none';
            setSidebarOpen(false);
        }
    });

    // -------------------------------------------------------------------------
    // Personal Dashboard: Interactivity & Controls (Master SaaS Workspace)
    // -------------------------------------------------------------------------
    const dashNotifBtn = document.getElementById('dashNotifBtn');
    const dashNotifDrawer = document.getElementById('dashNotifDrawer');
    const dashProfileBtn = document.getElementById('dashProfileBtn');
    const dashProfileDropdown = document.getElementById('dashProfileDropdown');
    const dashMobileSidebarToggle = document.getElementById('dashMobileSidebarToggle');
    const dashSidebarCloseBtn = document.getElementById('dashSidebarCloseBtn');
    const dashSidebar = document.getElementById('dashSidebar');
    const dashSearchInput = document.getElementById('dashSearchInput');

    // 1. Notification Drawer Toggle
    if (dashNotifBtn && dashNotifDrawer) {
        dashNotifBtn.addEventListener('click', (e) => {
            e.stopPropagation();
            const isHidden = dashNotifDrawer.style.display === 'none' || !dashNotifDrawer.style.display;
            if (isHidden) {
                dashNotifDrawer.style.display = 'flex';
                dashNotifBtn.setAttribute('aria-expanded', 'true');
                if (dashProfileDropdown) {
                    dashProfileDropdown.style.display = 'none';
                    if (dashProfileBtn) dashProfileBtn.setAttribute('aria-expanded', 'false');
                }
            } else {
                dashNotifDrawer.style.display = 'none';
                dashNotifBtn.setAttribute('aria-expanded', 'false');
            }
        });

        dashNotifDrawer.addEventListener('click', (e) => {
            e.stopPropagation();
        });
    }

    // 2. Profile Dropdown Toggle
    if (dashProfileBtn && dashProfileDropdown) {
        dashProfileBtn.addEventListener('click', (e) => {
            e.stopPropagation();
            const isHidden = dashProfileDropdown.style.display === 'none' || !dashProfileDropdown.style.display;
            if (isHidden) {
                dashProfileDropdown.style.display = 'block';
                dashProfileBtn.setAttribute('aria-expanded', 'true');
                if (dashNotifDrawer) {
                    dashNotifDrawer.style.display = 'none';
                    if (dashNotifBtn) dashNotifBtn.setAttribute('aria-expanded', 'false');
                }
            } else {
                dashProfileDropdown.style.display = 'none';
                dashProfileBtn.setAttribute('aria-expanded', 'false');
            }
        });

        dashProfileDropdown.addEventListener('click', (e) => {
            e.stopPropagation();
        });
    }

    // 3. Mobile Sidebar Toggle & Drawer
    if (dashMobileSidebarToggle && dashSidebar) {
        dashMobileSidebarToggle.addEventListener('click', (e) => {
            e.stopPropagation();
            dashSidebar.classList.toggle('open');
        });
    }

    if (dashSidebarCloseBtn && dashSidebar) {
        dashSidebarCloseBtn.addEventListener('click', () => {
            dashSidebar.classList.remove('open');
        });
    }

    // 4. Quick Search & Keyboard Shortcuts (Ctrl+K / Cmd+K)
    if (dashSearchInput) {
        window.addEventListener('keydown', (e) => {
            if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') {
                e.preventDefault();
                dashSearchInput.focus();
                dashSearchInput.select();
            }
        });

        // Live filter for module cards in the Module Hub
        dashSearchInput.addEventListener('input', () => {
            const query = dashSearchInput.value.trim().toLowerCase();
            const moduleCards = document.querySelectorAll('.module-hub-card');
            moduleCards.forEach(card => {
                if (!query) {
                    card.style.display = '';
                    return;
                }
                const title = (card.querySelector('.module-title')?.textContent || '').toLowerCase();
                const desc = (card.querySelector('.module-desc')?.textContent || '').toLowerCase();
                const tag = (card.querySelector('.module-tag')?.textContent || '').toLowerCase();
                if (title.includes(query) || desc.includes(query) || tag.includes(query)) {
                    card.style.display = '';
                } else {
                    card.style.display = 'none';
                }
            });
        });
    }

    // 5. Global click outside listener to dismiss popovers and mobile sidebar
    window.addEventListener('click', (e) => {
        if (dashNotifDrawer && dashNotifDrawer.style.display !== 'none') {
            dashNotifDrawer.style.display = 'none';
            if (dashNotifBtn) dashNotifBtn.setAttribute('aria-expanded', 'false');
        }
        if (dashProfileDropdown && dashProfileDropdown.style.display !== 'none') {
            dashProfileDropdown.style.display = 'none';
            if (dashProfileBtn) dashProfileBtn.setAttribute('aria-expanded', 'false');
        }
        if (dashSidebar && dashSidebar.classList.contains('open') && window.innerWidth <= 860) {
            if (!dashSidebar.contains(e.target) && e.target !== dashMobileSidebarToggle && !dashMobileSidebarToggle?.contains(e.target)) {
                dashSidebar.classList.remove('open');
            }
        }
    });

    // 6. Escape key listener to close popovers/sidebars
    window.addEventListener('keydown', (e) => {
        if (e.key === 'Escape') {
            if (dashNotifDrawer) {
                dashNotifDrawer.style.display = 'none';
                if (dashNotifBtn) dashNotifBtn.setAttribute('aria-expanded', 'false');
            }
            if (dashProfileDropdown) {
                dashProfileDropdown.style.display = 'none';
                if (dashProfileBtn) dashProfileBtn.setAttribute('aria-expanded', 'false');
            }
            if (dashSidebar && dashSidebar.classList.contains('open')) {
                dashSidebar.classList.remove('open');
            }
        }
    });
});

// Notification dismissal helper (works for both career dashboard and master dashboard popover)
window.markNotificationRead = async function(notifId) {
    try {
        const res = await fetch(`/api/career/notifications/${notifId}/read`, {
            method: 'POST',
            headers: { 'Accept': 'application/json' }
        });
        const data = await res.json();
        if (data.success) {
            const card = document.getElementById(`notif-card-${notifId}`);
            if (card) {
                card.classList.add('is-read');
                const btn = card.querySelector('.btn-notif-dismiss');
                if (btn) btn.remove();
            }
            const dashItem = document.getElementById(`dash-notif-${notifId}`);
            if (dashItem) {
                dashItem.classList.add('is-read');
                const btn = dashItem.querySelector('.popover-dismiss-btn');
                if (btn) btn.remove();
            }
            // Update badge count
            const countBadges = document.querySelectorAll('.dash-notif-count-badge, .notif-count-pill, .popover-badge');
            countBadges.forEach(b => {
                const count = parseInt(b.textContent, 10);
                if (!isNaN(count) && count > 1) {
                    b.textContent = (count - 1).toString();
                } else {
                    b.remove();
                }
            });
        }
    } catch (e) {
        console.error('Failed to mark notification read:', e);
    }
};

// Mark all notifications for submission as read
window.markAllNotificationsRead = async function(subId) {
    try {
        const res = await fetch(`/api/career/notifications/${subId}/read`, {
            method: 'POST',
            headers: { 'Accept': 'application/json' }
        });
        const data = await res.json();
        if (data.success) {
            document.querySelectorAll('.notif-item, .popover-item').forEach(card => {
                card.classList.add('is-read');
                const btn = card.querySelector('.btn-notif-dismiss, .popover-dismiss-btn');
                if (btn) btn.remove();
            });
            const markAllBtn = document.getElementById('dashMarkAllNotifsBtn') || document.getElementById('markAllNotifsBtn');
            if (markAllBtn) markAllBtn.disabled = true;
            document.querySelectorAll('.dash-notif-count-badge, .notif-count-pill, .popover-badge').forEach(b => b.remove());
        }
    } catch (e) {
        console.error('Failed to mark all notifications read:', e);
    }
};
