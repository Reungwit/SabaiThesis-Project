# Changelog

All notable changes to this project will be documented in this file.

## [Unreleased]

### Added
- **Master Data & RBAC implementation:** (2026-04-04)
  - Created `Advisor` model in `models.py` (SQL mappings bypassed intentionally).
  - Registered `Advisor` into Django Admin for backend management.
  - Replaced text inputs in `project_setup.html` and `certificate.html` with select dropdowns mapping to master data.
  - Implemented JS auto-fill logic to instantly supply translation values.
  - Added `dept_th` (Department) field to `Advisor` model and Admin module. (2026-04-04)
  - Implemented "Others" (อื่นๆ) option for advisor selection in Project Setup. (2026-04-04)
    - Added manual input containers for Thai names.
    - Unlocked English name inputs when "Others" is selected.
    - Updated backend and JS for robust auto-fill and toggle behavior. (Fixed regressions)

- Initiated Email Verification feature planning. (2026-04-04)
- Fully implemented Email Verification System (100% complete):
  - Token generation (`default_token_generator`) and user activation (`is_active` flow).
  - Setup email sending with `send_mail`.
  - Added URL routes and views (`verify_email_view`).
  - Fixed context missing error for Cloudflare Turnstile during login.
  - Redesigned and rebranded `verification_sent.html`, `verification_invalid.html`, and `registration_error.html` to **SabaiThesis**. (2026-04-04)
  - Restored missing `{{ email }}` variable in verification templates. (2026-04-04)
  - Increased `PASSWORD_RESET_TIMEOUT` to 24 hours to resolve "Link Expired" issue. (2026-04-04)
  - Fixed `Advisor` model `NameError` in `views.py` by explicit import (2026-04-04).
- Implemented backend auto-lookup for advisor/coadvisor English names from Master Data (2026-04-04).
  - Automatically populates `advisor_en` when a matching `advisor_th` is selected.
  - Added inline logging for traceability.
- Enhanced `certificate.html` UI (2026-04-04):
  - Styled `select` and `input` elements in `certificate.css` with modern, premium aesthetics.
  - Added custom SVG dropdown arrow and improved focus/hover states.
  - Ensured consistent border-radius (12px) and shadow effects.
- Improved `project_setup.html` usability (2026-04-04):
  - Added red asterisk `*` to required fields (Project Name TH/EN, Author 1 TH/EN).
  - Added a global notice: "* ข้อมูลที่ต้องกรอกอย่างน้อยเพื่อดำเนินการต่อ".
  - Updated `pro_setup.css` and `project_setup.js` to support dynamic required indicators.
- Support Manual Advisor Entry in Certificate Page (2026-04-04):
  - Added "Others" (อื่นๆ) option to all committee selection dropdowns.
  - Implemented hidden manual input fields that toggle via JavaScript.
  - Updated backend `certificate_view` to support storing manual entries in the database.
  - Synced UI styling with the Project Setup page for consistency.
- **Dynamic Chapter Titles** (2026-04-04):
  - Replaced hardcoded chapter sub-headings (e.g., "บทนำ", "เอกสารและงานวิจัยที่เกี่ยวข้อง") with editable `<input>` fields in all chapter templates (1–5).
  - Added `.chapter-title-input` CSS class to `chapter_1.css`, `chapter_2.css`, `chapter_3.css` (shared by chapters 4 & 5).
  - Updated `views_chapter_1.py` through `views_chapter_5.py` to extract, persist, and restore `chapter_title` from database JSON fields.
  - Updated `doc_chapter1.py` through `doc_chapter5.py` to accept `chapter_title` parameter and use it in `add_center_paragraph()` instead of hardcoded strings.
  - No database migrations required — titles are stored inside existing JSON columns (`intro_body` / `intro_th`).
- **Global Floating Action Button (FAB) System** (2026-04-04):
  - Moved the "Save" (บันทึกข้อมูล) functionality from per-chapter buttons to a global FAB in the parent window (`index.html`).
  - Implemented a vertical stack of FABs at the bottom-right for a modern app feel.
  - Added a new **Save FAB** (Green Gradient) with a disk icon (`fas fa-save`) that triggers an immediate submit/save action in the active iframe.
  - Integrated `saveIframeForm()` in `index.js` to automatically find and click the submit button inside the chapter iframes.
  - Maintained the **Scroll FAB** (Blue Gradient) with a down arrow (`fas fa-arrow-down`) for easy navigation.
  - Cleaned up all previous chapter-level FAB implementations (HTML/CSS) for a cleaner per-page experience.
  - Restored the original blue color (`main-btn-success`) to the standard "Save" buttons within the chapter forms.
  - Added visual feedback (scale animation) on the global buttons when clicked.
- **Asynchronous State Management (Loading UI)** (2026-04-04):
  - Implemented a full-screen **Loading Overlay** with a spinning disk/hourglass icon (`fas fa-hourglass-half`) and blur background.
  - Added **Context-aware messaging**: Displays "กำลังบันทึกข้อมูล..." during saves and "กำลังสร้างเอกสาร..." during document generation.
  - Integrated a **30-second Timeout system** to automatically hide the loader if the backend hangs, preventing page lock-up.
  - Developed a **Promise-based Download system** using Fetch/Blob to precisely detect when a generated document is ready, allowing the loader to close automatically.
  - Implemented **Error Handling**: Captures server errors (e.g., 500) and displays an alert to the user without leaving the current page.
  - Centralized the loader control in `index.js` via `showLoader()` and `hideLoader()` functions.
- **Advisor Department Filter Implementation** (2026-04-05):
  - Added a **Department (ภาควิชา)** dropdown to narrow down advisor selection in `project_setup.html` and `certificate.html`.
  - Updated `backend/views.py` to extract unique department names from the `Advisor` master data.
  - Implemented dynamic JavaScript filtering to instantly update the advisor list when a department is selected.
  - Redesigned the UI layout with a side-by-side (Flexbox) approach for better usability on desktop and mobile.
  - Maintained compatibility with "Others" (อื่นๆ) manual entry across all filtered views.
  - Added `data-dept` attributes to advisor options for client-side filtering without extra server requests.
- **Subheading Numbering & Formatting Refactor** (2026-04-05):
  - Centralized logic in `doc_function.py` for advanced subheading numbering:
    - Added `deep_format` support (numbered, dash, or Thai alphabet) for level 5+.
    - Enforced a 4-level limit (x.x.x.x) for numeric depth.
    - Implemented **Thai Distributed** alignment for subheadings at level 2 and deeper.
  - Updated Chapter Generators (`doc_chapter1.py` through `doc_chapter5.py`) to accept and pass the `deep_format` parameter.
  - Refactored Views (`views_chapter_1.py` through `views_chapter_5.py`) to extract `deep_format` from `POST` requests and persist it within JSON data fields.
  - Enhanced UI across all chapters (`chapter_1.html` – `chapter_5.html`):
    - Added modern, styled radio buttons for `deep_format` selection.
    - Used a premium "pink-yellow" gradient theme for active states.
    - Centralized CSS for radio buttons in `chapter_1.css`, `chapter_2.css`, and `chapter_3.css`.
- **Chapter Title UI Enhancement** (2026-04-05):
  - Modified `.chapter-title-input` in `chapter_1.css`, `chapter_2.css`, and `chapter_3.css` to be always visible.
  - Added a visible dashed bottom border and a subtle background color (`#f3f4f6`) to signify an editable box at all times.
  - Enhanced hover and focus states with a darker border and background for better interactivity.

- **Word Document Generation Fixes (TOC & Researcher):** (2026-04-07)
  - Fixed "Corrupted File" issue for Table of Contents (สารบัญ) and Researcher Biography (ประวัติผู้วิจัย).
  - Fully refactored `doc_contents.py` to use `io.BytesIO` for in-memory document generation, resolving the corrupted file issue.
  - Refined `index.js` to use an inclusion-based approach for download interception, targeting only "Chapter" pages (chapter_1-5).
  - This ensures all other pages (Table of Contents, Researcher Biography, Abstract, etc.) use standard browser downloads by default, resolving the persistent interception issue.
  - Fixed "document.docx" naming issue in `index.js` by improving `Content-Disposition` header parsing and adding smart fallbacks based on the active page/action.
  - Bypassed `handleFetchDownload` logic for Table of Contents and Researcher Biography pages, allowing them to use standard browser form submission for better download reliability.
  - Enhanced all basic paragraph helpers in `doc_function.py` (`add_center_paragraph`, etc.) to automatically apply Thai font constraints.

### Fixed (2026-04-05)
- **Subheading Level 5 Bug**:
  - Adjusted logic in `doc_function.py` to trigger `deep_format` starting from level 5 (5-digit numbers like 5.1.1.1.1) by changing condition from `lv > 4` to `lv >= 4`.
  - Removed outdated `alpha_level` override to ensure user-selected format is strictly followed.
- **UI Persistence**:
  - Fixed an issue where `deep_format` radio buttons would reset to default on page refresh.
  - Updated all chapter views to include `deep_format` in the `initial` template context for GET requests.

