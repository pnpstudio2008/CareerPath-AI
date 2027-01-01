
// --- Safe JSON Fetch Wrapper ---
async function safeJsonFetch(response) {
    const contentType = response.headers.get("content-type");
    if (contentType && contentType.includes("application/json")) {
        return await response.json();
    } else {
        const text = await response.text();
        console.error("Non-JSON response received:", text.substring(0, 200));
        throw new Error("Server returned an invalid or HTML response. (Possible Network/Server Error)");
    }
}

/**
 * AI Career Companion - Admin Control Panel & Student Management
 */

/* ==========================================================================
   GOOGLE APPS SCRIPT WEBHOOK CONFIGURATION
   Set your deployed Google Apps Script Web App URL below to automatically
   sync all ongoing students into your Google Sheet.
   ========================================================================== */
const GOOGLE_SCRIPT_WEBHOOK_URL = "https://script.google.com/macros/s/AKfycbzsMqVXPFwTvGGyZBzLqxrzjgqEQsBfpJL61seZFEG_4u-9FENyWGdKjfGWgNx3lAtv/exec"

/**
 * Sends ongoing student registration data to Google Sheets via Google Apps Script Web App.
 * Matches the exact 17-column format:
 * 1. Student ID | 2. Student Type | 3. Full Name | 4. Contact Phone | 5. Email (Gmail) |
 * 6. Enrollment User ID | 7. Department / Branch | 8. CSE/IT Section | 9. Graduation Batch |
 * 10. Target Company / Career Track | 11. Placed Company | 12. Role / Designation |
 * 13. Offered Package (₹ LPA) | 14. Login Password | 15. 2FA Security Key | 16. Account Status | 17. Created Date
 * 
 * @param {Object} entryData - Structured student record.
 */
async function syncToGoogleSheet(entryData) {
    if (!GOOGLE_SCRIPT_WEBHOOK_URL || GOOGLE_SCRIPT_WEBHOOK_URL.trim() === "") {
        console.log("[Google Sheets Sync] Webhook URL not configured yet. (Add your Apps Script URL to GOOGLE_SCRIPT_WEBHOOK_URL in admin_panel.js to enable auto-sync).");
        return;
    }

    try {
        const payload = {
            student_id: entryData.student_id || "N/A",
            student_type: entryData.student_type || "Ongoing Student",
            full_name: entryData.full_name || entryData.name || "Anonymous",
            contact_phone: entryData.contact_phone || entryData.phone || "N/A",
            email: entryData.email || "N/A",
            enrollment_id: entryData.enrollment_id || entryData.roll_no || "N/A",
            department_branch: entryData.department_branch || entryData.department || entryData.branch || "Computer Science & Engineering",
            section: entryData.section || entryData.cse_it_section || "N/A",
            graduation_batch: entryData.graduation_batch || entryData.batch_year || "2025",
            target_company: entryData.target_company || "General / Tech",
            placed_company: entryData.placed_company || entryData.company || "Not Placed",
            role_designation: entryData.role_designation || entryData.role || "Student / Aspirant",
            offered_package_lpa: entryData.offered_package_lpa !== undefined ? entryData.offered_package_lpa : (entryData.package_lpa || 0),
            login_password: entryData.login_password || entryData.password || "N/A",
            security_key_2fa: entryData.security_key_2fa || entryData.roll_no || "N/A",
            account_status: entryData.account_status || "Active",
            portal_url: window.location.origin + '/student/login',
            created_date: entryData.created_date || new Date().toLocaleString("en-IN", { timeZone: "Asia/Kolkata" })
        };

        // Asynchronous post to Google Apps Script Web App
        await fetch(GOOGLE_SCRIPT_WEBHOOK_URL, {
            method: 'POST',
            mode: 'no-cors',
            headers: { 'Content-Type': 'text/plain;charset=utf-8' },
            body: JSON.stringify(payload)
        });
        console.log("[Google Sheets Sync] Record successfully dispatched to Google Sheets:", payload.full_name);
    } catch (err) {
        console.warn("[Google Sheets Sync Warning]:", err.message);
    }
}

let currentAdminTab = 'students';
let editingStudentId = null;

// Initialize on DOM ready
document.addEventListener('DOMContentLoaded', () => {
    // If admin is active or initialized
    if (window.AppState && window.AppState.currentSection === 'admin') {
        initAdminPanel();
    }
});

function initAdminPanel() {
    fetchAdminStats();
    fetchAdminStudents();
}

function switchAdminTab(tabName) {
    currentAdminTab = 'students';
    const tabStudents = document.getElementById('tab-students');
    const viewStudents = document.getElementById('students-view');
    if (tabStudents && viewStudents) {
        tabStudents.classList.add('active');
        viewStudents.style.display = 'block';
    }
    fetchAdminStudents();
}

/* ==========================================================================
   ADMIN STATS
   ========================================================================== */
async function fetchAdminStats() {
    try {
        const res = await fetch('/api/admin/stats');
        const data = await safeJsonFetch(res);
        if (data.success) {
            const s = data.stats;
            if (document.getElementById('admin-stat-students')) document.getElementById('admin-stat-students').innerText = s.total_students;
            if (document.getElementById('admin-stat-placed')) document.getElementById('admin-stat-placed').innerText = s.placed_students;
            if (document.getElementById('admin-stat-ats')) document.getElementById('admin-stat-ats').innerText = `${s.avg_ats}%`;
        }
    } catch (err) {
        console.error('Failed to load admin stats:', err);
    }
}

/* ==========================================================================
   STUDENT MANAGEMENT (CRUD)
   ========================================================================== */
async function fetchAdminStudents() {
    const search = document.getElementById('admin-student-search')?.value.trim() || '';
    const branch = document.getElementById('admin-branch-filter')?.value || 'all';
    const status = document.getElementById('admin-status-filter')?.value || 'all';
    const readiness = document.getElementById('admin-readiness-filter')?.value || 'all';

    const tbody = document.getElementById('admin-students-tbody');
    if (!tbody) return;

    tbody.innerHTML = '<tr><td colspan="8" class="text-center p-4"><div class="spinner"></div> Loading students...</td></tr>';

    try {
        const queryParams = new URLSearchParams({ search, branch, status, readiness });
        const res = await fetch(`/api/admin/students?${queryParams.toString()}`);
        const data = await safeJsonFetch(res);

        if (!data.success || data.students.length === 0) {
            tbody.innerHTML = '<tr><td colspan="8" class="text-center p-4 text-muted">No student records found matching your filters.</td></tr>';
            return;
        }

        renderAdminStudentsTable(data.students); if(document.getElementById('pagination-count')) { document.getElementById('pagination-count').innerText = data.students.length; }
    } catch (err) {
        tbody.innerHTML = `<tr><td colspan="8" class="text-center p-4 text-danger">Error loading students: ${err.message}</td></tr>`;
    }
}

function renderAdminStudentsTable(students) {
    const tbody = document.getElementById('admin-students-tbody');
    tbody.innerHTML = '';

    students.forEach(s => {
        const tr = document.createElement('tr');

        // Status badges
        const readinessBadge = s.readiness_status === 'Placement Ready' ? 'badge-success' :
                               s.readiness_status === 'In Progress' ? 'badge-warning' : 'badge-danger';

        const placementBadge = s.placement_status === 'Placed' ? 'badge-success' :
                               s.placement_status === 'Interviewing' ? 'badge-primary' : 'badge-outline';

        tr.innerHTML = `
            <td>
                <strong>${s.name}</strong>
                <div style="font-size:0.75rem; color:var(--text-muted);">${s.email}</div>
            </td>
            <td><code>${s.roll_no}</code></td>
            <td>${s.branch} (${s.batch_year})</td>
            <td>
                <span class="score-pill ${s.ats_score >= 80 ? 'score-high' : s.ats_score >= 60 ? 'score-mid' : 'score-low'}">
                    ${s.ats_score}%
                </span>
            </td>
            <td><span class="badge ${readinessBadge}">${s.readiness_status}</span></td>
            <td>${s.quizzes_completed} tests</td>
            <td>
                <span class="badge ${placementBadge}">${s.placement_status}</span>
                ${s.placed_company ? `<div style="font-size:0.75rem; color:var(--primary-soft); font-weight:700;">${s.placed_company} (${s.package_lpa} LPA)</div>` : ''}
            </td>
            <td>
                <div class="table-actions">
                    <a href="/admin/resume-history?student_id=${encodeURIComponent(s.roll_no)}" class="btn btn-outline btn-sm" title="View all resume analysis history for ${s.name}" style="color:#4F46E5; border-color:#C7D2FE; background:#EEF2FF; font-weight:600; padding:0.35rem 0.65rem; border-radius:6px; display:inline-flex; align-items:center; gap:0.35rem; text-decoration:none;">
                        <i class="fa-solid fa-clock-rotate-left" style="color:#4F46E5;"></i> History
                    </a>
                    <button class="btn btn-outline btn-sm" onclick="openStudentReportOptionsModal(${s.id}, '${s.name.replace(/'/g, "\\'")}', '${s.roll_no}')" title="Download Performance Report for ${s.name}" style="color:#2563EB; border-color:#BFDBFE; background:#EFF6FF; font-weight:600; padding:0.35rem 0.65rem; border-radius:6px; display:inline-flex; align-items:center; gap:0.35rem;">
                        <i class="fa-solid fa-file-arrow-down" style="color:#2563EB;"></i> Report
                    </button>
                    <button class="btn btn-outline btn-sm" onclick="openEditStudentModal(${s.id})" title="Edit Student Progress">
                        <i class="fa-solid fa-pen-to-square"></i>
                    </button>
                    <button class="btn btn-danger-outline btn-sm" onclick="confirmDeleteStudent(${s.id}, '${s.name}')" title="Delete Student">
                        <i class="fa-solid fa-trash"></i>
                    </button>
                </div>
            </td>
        `;

        tbody.appendChild(tr);
    });
}


function debounceAdminStudentSearch() {
    clearTimeout(window.adminSearchTimer);
    window.adminSearchTimer = setTimeout(() => {
        fetchAdminStudents();
    }, 300);
}

// Add Student Modal
function openAddStudentModal() {
    const modal = document.getElementById('student-modal-backdrop');
    if (!modal) return;

    document.getElementById('student-modal-title').innerHTML = '<i class="fa-solid fa-user-plus text-primary"></i> Add New Student to Cohort';
    document.getElementById('student-form').reset();
    editingStudentId = null;
    modal.classList.add('active');
}

// Edit Student Modal
async function openEditStudentModal(studentId) {
    try {
        const res = await fetch(`/api/admin/students/${studentId}`);
        const data = await safeJsonFetch(res);
        if (!data.success || !data.student) {
            showToast('Failed to load student details.', 'error');
            return;
        }

        const s = data.student;
        editingStudentId = s.id;

        document.getElementById('student-modal-title').innerHTML = `<i class="fa-solid fa-user-pen text-primary"></i> Edit Student: <strong>${s.name}</strong>`;
        document.getElementById('form-student-name').value = s.name;
        document.getElementById('form-student-roll').value = s.roll_no;
        document.getElementById('form-student-email').value = s.email;
        document.getElementById('form-student-branch').value = s.branch;
        document.getElementById('form-student-batch').value = s.batch_year;
        document.getElementById('form-student-ats').value = s.ats_score;
        document.getElementById('form-student-readiness').value = s.readiness_status;
        document.getElementById('form-student-target').value = s.target_company;
        document.getElementById('form-student-quizzes').value = s.quizzes_completed;
        document.getElementById('form-student-placement').value = s.placement_status;
        document.getElementById('form-student-company').value = s.placed_company || '';
        document.getElementById('form-student-package').value = s.package_lpa || 0;

        document.getElementById('student-modal-backdrop').classList.add('active');
    } catch (err) {
        showToast('Error: ' + err.message, 'error');
    }
}

function closeStudentModal(event) {
    if (event && event.target !== document.getElementById('student-modal-backdrop') && !event.target.classList.contains('modal-close-btn') && !event.target.classList.contains('btn-cancel')) {
        return;
    }
    const modal = document.getElementById('student-modal-backdrop');
    if (modal) modal.classList.remove('active');
}

async function submitStudentForm(event) {
    event.preventDefault();

    const payload = {
        name: document.getElementById('form-student-name').value.trim(),
        roll_no: document.getElementById('form-student-roll').value.trim(),
        email: document.getElementById('form-student-email').value.trim(),
        branch: document.getElementById('form-student-branch').value,
        batch_year: document.getElementById('form-student-batch').value.trim(),
        ats_score: parseFloat(document.getElementById('form-student-ats').value || 0),
        readiness_status: document.getElementById('form-student-readiness').value,
        target_company: document.getElementById('form-student-target').value.trim(),
        quizzes_completed: parseInt(document.getElementById('form-student-quizzes').value || 0),
        placement_status: document.getElementById('form-student-placement').value,
        placed_company: document.getElementById('form-student-company').value.trim(),
        package_lpa: parseFloat(document.getElementById('form-student-package').value || 0)
    };

    const isEdit = (editingStudentId !== null);
    const url = isEdit ? `/api/admin/students/update/${editingStudentId}` : '/api/admin/students/add';
    const method = isEdit ? 'PUT' : 'POST';

    try {
        const res = await fetch(url, {
            method: method,
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });

        const data = await safeJsonFetch(res);
        if (!res.ok || !data.success) {
            showToast(data.error || 'Failed to save student.', 'error');
            return;
        }

        document.getElementById('student-modal-backdrop').classList.remove('active');
        showToast(data.message, 'success');

        // Automatically sync to Google Sheets
        syncToGoogleSheet({
            student_id: data.id || payload.roll_no,
            student_type: 'Ongoing Student',
            full_name: payload.name,
            contact_phone: "N/A",
            email: payload.email,
            enrollment_id: payload.roll_no,
            department_branch: payload.branch,
            section: "Section A",
            graduation_batch: payload.batch_year,
            target_company: payload.target_company,
            placed_company: payload.placed_company || (payload.placement_status === 'Placed' ? payload.target_company : 'Not Placed'),
            role_designation: payload.placement_status === 'Placed' ? 'Software Engineer' : 'Student Candidate',
            offered_package_lpa: payload.package_lpa || 0,
            login_password: "N/A",
            security_key_2fa: payload.roll_no,
            account_status: payload.readiness_status || 'In Progress',
            created_date: new Date().toLocaleString("en-IN", { timeZone: "Asia/Kolkata" })
        });

        fetchAdminStudents();
        fetchAdminStats();
    } catch (err) {
        showToast('Network error: ' + err.message, 'error');
    }
}

async function confirmDeleteStudent(studentId, name) {
    if (!confirm(`Are you sure you want to remove student "${name}" from the database?`)) {
        return;
    }

    try {
        const res = await fetch(`/api/admin/students/delete/${studentId}`, { method: 'DELETE' });
        const data = await safeJsonFetch(res);
        if (data.success) {
            showToast(`Student ${name} deleted successfully.`, 'success');
            fetchAdminStudents();
            fetchAdminStats();
        } else {
            showToast(data.error || 'Failed to delete student.', 'error');
        }
    } catch (err) {
        showToast('Error deleting student: ' + err.message, 'error');
    }
}

// ==========================================
// CREATE STUDENT LOGIN PORTAL HANDLERS
// ==========================================
function openCreateStudentLoginModal() {
    const modal = document.getElementById('create-student-login-backdrop');
    if (!modal) return;
    document.getElementById('create-student-login-form').reset();
    document.getElementById('new-st-password').value = 'student@123';
    document.getElementById('new-st-batch').value = '2025';
    modal.classList.add('active');
}

function closeCreateStudentLoginModal(event) {
    if (event && event.target !== document.getElementById('create-student-login-backdrop') && !event.target.classList.contains('modal-close-btn') && !event.target.classList.contains('btn-cancel')) {
        return;
    }
    const modal = document.getElementById('create-student-login-backdrop');
    if (modal) modal.classList.remove('active');
}

async function submitCreateStudentLoginForm(event) {
    event.preventDefault();

    const payload = {
        name: document.getElementById('new-st-name').value.trim(),
        phone: document.getElementById('new-st-phone').value.trim(),
        email: document.getElementById('new-st-email').value.trim(),
        department: document.getElementById('new-st-department').value,
        branch: document.getElementById('new-st-department').value,
        section: document.getElementById('new-st-section').value,
        roll_no: document.getElementById('new-st-enrollment').value.trim(),
        enrollment_no: document.getElementById('new-st-enrollment').value.trim(),
        password: document.getElementById('new-st-password').value.trim(),
        batch_year: document.getElementById('new-st-batch').value.trim() || '2025',
        target_company: document.getElementById('new-st-target').value.trim() || 'General / Tech',
        ats_score: 75.0,
        readiness_status: 'In Progress',
        placement_status: 'Not Placed'
    };

    try {
        const res = await fetch('/api/admin/students/create-login', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });

        const data = await safeJsonFetch(res);
        if (!res.ok || !data.success) {
            showToast(data.error || 'Failed to create student account.', 'error');
            return;
        }

        document.getElementById('create-student-login-backdrop').classList.remove('active');
        document.getElementById('create-student-login-form').reset();
        showToast(`🎉 Student Account Created! Enrollment: ${payload.roll_no} | Password: ${payload.password}`, 'success');

        // Automatically sync newly created ongoing student to Google Sheets
        syncToGoogleSheet({
            student_id: data.id || payload.roll_no,
            student_type: "Ongoing Student",
            full_name: payload.name,
            contact_phone: payload.phone,
            email: payload.email,
            enrollment_id: payload.roll_no,
            department_branch: payload.branch,
            section: payload.section,
            graduation_batch: payload.batch_year,
            target_company: payload.target_company,
            placed_company: payload.placed_company || "Not Placed",
            role_designation: "Student / Aspirant",
            offered_package_lpa: payload.package_lpa || 0,
            login_password: payload.password,
            security_key_2fa: payload.roll_no,
            account_status: "Active (Ongoing Student)",
            created_date: new Date().toLocaleString("en-IN", { timeZone: "Asia/Kolkata" })
        });

        fetchAdminStudents();
        fetchAdminStats();
    } catch (err) {
        showToast('Network error: ' + err.message, 'error');
    }
}

// ==========================================
// SPECIFIC STUDENT REPORT MODAL & DOWNLOAD
// ==========================================

let allAdminStudentsCache = [];

async function openSpecificStudentReportModal(preSelectedStudentId = null) {
    const modal = document.getElementById('specific-report-modal-backdrop');
    if (!modal) return;

    const select = document.getElementById('report-select-student');
    if (select) {
        select.innerHTML = '<option value="">Loading ongoing students...</option>';
    }

    modal.classList.add('active');

    try {
        const res = await fetch('/api/admin/students');
        const data = await safeJsonFetch(res);
        if (data.success && data.students && data.students.length > 0) {
            allAdminStudentsCache = data.students;
            if (select) {
                select.innerHTML = '';
                data.students.forEach(s => {
                    const opt = document.createElement('option');
                    opt.value = s.id;
                    opt.textContent = `${s.name} (${s.roll_no}) - ${s.branch} [ATS: ${s.ats_score}%]`;
                    if (preSelectedStudentId && String(s.id) === String(preSelectedStudentId)) {
                        opt.selected = true;
                    }
                    select.appendChild(opt);
                });
            }
        } else {
            if (select) select.innerHTML = '<option value="">No ongoing students found</option>';
        }
    } catch (err) {
        if (select) select.innerHTML = `<option value="">Error loading students: ${err.message}</option>`;
    }
}

function openStudentReportOptionsModal(studentId, studentName, rollNo) {
    openSpecificStudentReportModal(studentId);
}

function closeSpecificStudentReportModal(event) {
    if (event && event.target !== document.getElementById('specific-report-modal-backdrop') && 
        !event.target.classList.contains('modal-close-btn') && !event.target.classList.contains('btn-cancel')) {
        return;
    }
    const modal = document.getElementById('specific-report-modal-backdrop');
    if (modal) modal.classList.remove('active');
}

function updateReportFormatUI() {
    const format = document.querySelector('input[name="report-format-type"]:checked')?.value || 'pdf';
    const lblPdf = document.getElementById('label-format-pdf');
    const lblXls = document.getElementById('label-format-excel');

    if (lblPdf && lblXls) {
        if (format === 'pdf') {
            lblPdf.style.borderColor = '#2563EB';
            lblPdf.style.borderWidth = '2px';
            lblXls.style.borderColor = '#CBD5E1';
            lblXls.style.borderWidth = '1px';
        } else {
            lblXls.style.borderColor = '#059669';
            lblXls.style.borderWidth = '2px';
            lblPdf.style.borderColor = '#CBD5E1';
            lblPdf.style.borderWidth = '1px';
        }
    }
}

async function downloadAdminCohortExcelReport(e) {
    if (e && e.preventDefault) e.preventDefault();
    const btn = document.getElementById('btn-export-students-excel');
    const origHtml = btn ? btn.innerHTML : '';
    if (btn) {
        btn.style.pointerEvents = 'none';
        btn.style.opacity = '0.7';
        btn.innerHTML = '<i class="fa-solid fa-spinner fa-spin" style="color:#059669;"></i> <span>Generating Excel...</span>';
    }
    if (typeof showToast === 'function') {
        showToast('Generating ongoing students cohort Excel report. Please wait...', 'info');
    }

    try {
        const response = await fetch('/api/admin/export-students-excel', {
            method: 'GET',
            headers: {
                'Accept': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet, application/octet-stream'
            }
        });

        if (!response.ok) {
            let errorMsg = 'Failed to generate Excel report';
            try {
                const errData = await response.json();
                if (errData && errData.error) errorMsg = errData.error;
            } catch (_) {}
            throw new Error(errorMsg);
        }

        const disposition = response.headers.get('Content-Disposition') || '';
        let filename = 'AI_Career_Companion_Ongoing_Students_Report.xlsx';
        const match = disposition.match(/filename\*?=(?:UTF-8'')?["']?([^"';\n]+)["']?/i);
        if (match && match[1]) {
            filename = decodeURIComponent(match[1].trim());
        }

        const blob = await response.blob();
        const blobUrl = window.URL.createObjectURL(blob);
        const downloadLink = document.createElement('a');
        downloadLink.style.display = 'none';
        downloadLink.href = blobUrl;
        downloadLink.download = filename;
        document.body.appendChild(downloadLink);
        downloadLink.click();

        setTimeout(() => {
            try {
                document.body.removeChild(downloadLink);
                window.URL.revokeObjectURL(blobUrl);
            } catch (_) {}
        }, 300);

        if (typeof showToast === 'function') {
            showToast('Excel report downloaded successfully!', 'success');
        }
    } catch (err) {
        console.error('Cohort Excel download failed:', err);
        if (typeof showToast === 'function') {
            showToast(err.message || 'Error downloading report. Opening direct link...', 'warning');
        }
        try {
            window.open('/api/admin/export-students-excel', '_blank');
        } catch (_) {
            window.location.href = '/api/admin/export-students-excel';
        }
    } finally {
        if (btn) {
            btn.style.pointerEvents = 'auto';
            btn.style.opacity = '1';
            btn.innerHTML = origHtml;
        }
    }
}

async function executeSpecificStudentReportDownload() {
    const select = document.getElementById('report-select-student');
    const studentId = select ? select.value : null;

    if (!studentId) {
        if (typeof showToast === 'function') showToast('Please select a student to download report.', 'warning');
        return;
    }

    const format = document.querySelector('input[name="report-format-type"]:checked')?.value || 'pdf';
    const btn = document.getElementById('btn-execute-report-download');
    const originalText = btn ? btn.innerHTML : '';

    if (btn) {
        btn.disabled = true;
        btn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Preparing...';
    }

    if (typeof showToast === 'function') {
        showToast(`Generating ${format.toUpperCase()} report for student...`, 'info');
    }

    const downloadUrl = format === 'pdf' 
        ? `/api/admin/student/${studentId}/report-pdf`
        : `/api/admin/student/${studentId}/report-excel`;

    try {
        const response = await fetch(downloadUrl);
        if (!response.ok) {
            let errorMsg = `Failed to generate ${format.toUpperCase()} report`;
            try {
                const errData = await response.json();
                if (errData && errData.error) errorMsg = errData.error;
            } catch (_) {}
            throw new Error(errorMsg);
        }

        const disposition = response.headers.get('Content-Disposition') || '';
        let filename = format === 'pdf' ? `Student_${studentId}_Performance_Report.pdf` : `Student_${studentId}_Performance_Report.xlsx`;
        const match = disposition.match(/filename\*?=(?:UTF-8'')?["']?([^"';\n]+)["']?/i);
        if (match && match[1]) {
            filename = decodeURIComponent(match[1].trim());
        }

        const blob = await response.blob();
        const blobUrl = window.URL.createObjectURL(blob);
        const downloadLink = document.createElement('a');
        downloadLink.style.display = 'none';
        downloadLink.href = blobUrl;
        downloadLink.download = filename;
        document.body.appendChild(downloadLink);
        downloadLink.click();

        setTimeout(() => {
            try {
                document.body.removeChild(downloadLink);
                window.URL.revokeObjectURL(blobUrl);
            } catch (_) {}
        }, 300);

        if (typeof closeSpecificStudentReportModal === 'function') {
            closeSpecificStudentReportModal();
        }
        if (typeof showToast === 'function') {
            showToast(`${format.toUpperCase()} report downloaded successfully!`, 'success');
        }
    } catch (err) {
        console.error('Student report download failed:', err);
        if (typeof showToast === 'function') {
            showToast(err.message || 'Error downloading report. Opening direct link...', 'warning');
        }
        try {
            window.open(downloadUrl, '_blank');
        } catch (_) {
            window.location.href = downloadUrl;
        }
    } finally {
        if (btn) {
            btn.disabled = false;
            btn.innerHTML = originalText;
        }
    }
}


