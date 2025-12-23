// project_setup.js

document.addEventListener("DOMContentLoaded", function () {
    // === Elements ===
    const container = document.getElementById('author-container');
    const addBtn = document.getElementById('add-button');
    const depSelector = document.getElementById('dep_selector');
    const depEnInput = document.getElementById('dep_en');
    const depEnDisplay = document.getElementById('dep_en_display');

    // === 1. ฟังก์ชันกรองภาษาอังกฤษ ===
    // อนุญาต: A-Z, a-z, ช่องว่าง, จุด (.), และขีด (-)
    function validateEnglishInput(event) {
        const regex = /[^a-zA-Z\s.\-]/g;
        event.target.value = event.target.value.replace(regex, '');
    }

    // ฟังก์ชันสำหรับผูก Event ให้กับ Element
    function applyEnglishValidation(element) {
        if (element) {
            element.addEventListener('input', validateEnglishInput);
        }
    }

    // === 2. จัดการข้อมูล JSON และการแสดงผลผู้จัดทำ ===
    function getJsonData(id) {
        const element = document.getElementById(id);
        if (!element) return [];
        try {
            return JSON.parse(element.textContent) || [];
        } catch (e) {
            console.error('Error parsing JSON for ' + id, e);
            return [];
        }
    }

    let initialAuthorsTh = getJsonData('authors-th-data');
    let initialAuthorsEn = getJsonData('authors-en-data');
    let authorCount = 0;
    const maxAuthors = 2; 

    function createAuthorInput(index, name_th = '', name_en = '') {
        const authorBlock = document.createElement('div');
        authorBlock.className = 'author-input-block';
        authorBlock.style.marginBottom = '15px';

        // ส่วนภาษาไทย
        const labelTh = document.createElement('label');
        labelTh.textContent = `ชื่อผู้จัดทำคนที่ ${index} (ภาษาไทย):`;
        labelTh.className = 'form-label';

        const inputTh = document.createElement('input');
        inputTh.type = 'text';
        inputTh.name = `name_author_th_${index}`;
        inputTh.className = 'form-control mb-2';
        inputTh.value = name_th || '';

        // ส่วนภาษาอังกฤษ
        const labelEn = document.createElement('label');
        labelEn.textContent = `ชื่อผู้จัดทำคนที่ ${index} (ภาษาอังกฤษ):`;
        labelEn.className = 'form-label';

        const inputEn = document.createElement('input');
        inputEn.type = 'text';
        inputEn.name = `name_author_en_${index}`;
        inputEn.className = 'form-control';
        inputEn.value = name_en || '';

        // *** ใส่ Validation ภาษาอังกฤษให้กับช่องที่สร้างใหม่ ***
        applyEnglishValidation(inputEn);

        authorBlock.appendChild(labelTh);
        authorBlock.appendChild(inputTh);
        authorBlock.appendChild(labelEn);
        authorBlock.appendChild(inputEn);

        if (container) container.appendChild(authorBlock);
    }

    function renderAuthorsFromData() {
        if (!container) return;
        container.innerHTML = '';
        
        if (!initialAuthorsTh.length && !initialAuthorsEn.length) {
            addAuthor();
            return;
        }

        const count = Math.max(initialAuthorsTh.length, initialAuthorsEn.length);
        for (let i = 0; i < count; i++) {
            createAuthorInput(i + 1, initialAuthorsTh[i] || '', initialAuthorsEn[i] || '');
            authorCount = i + 1;
        }
        updateAddButtonState();
    }

    function addAuthor() {
        if (authorCount >= maxAuthors) return;
        authorCount++;
        createAuthorInput(authorCount);
        updateAddButtonState();
    }

    function removeAuthor() {
        if (!container) return;
        if (container.children.length > 0) {
            container.removeChild(container.lastElementChild);
            authorCount--;
            if (authorCount < 0) authorCount = 0; 
            updateAddButtonState();
        }
    }

    function updateAddButtonState() {
        if (addBtn) addBtn.disabled = (authorCount >= maxAuthors);
    }

    // === 3. จัดการข้อมูลคณะ และ Sync ข้ามช่อง ===
    function syncDepartment() {
        if (!depSelector) return;
        const sel = depSelector.options[depSelector.selectedIndex];
        if (!sel) return;
        const en = sel.getAttribute('data-en') || '';
        if (depEnInput) depEnInput.value = en;
        if (depEnDisplay) depEnDisplay.value = en;
    }

    // === 4. ผูก Event Listeners และตั้งค่าเริ่มต้น ===
    
    // ผูก Event กับช่องที่มีอยู่ใน HTML แล้ว (Static Inputs)
    const englishFields = [
        'name_pro_en',
        'advisor_en',
        'coadvisor_en'
    ];
    englishFields.forEach(id => {
        applyEnglishValidation(document.getElementById(id));
    });

    // กรณีปีการศึกษา (AD) ต้องการให้เป็นตัวเลขเท่านั้น
    const schoolYearAD = document.getElementById('school_y_AD');
    if (schoolYearAD) {
        schoolYearAD.addEventListener('input', function(e) {
            e.target.value = e.target.value.replace(/[^0-9]/g, '');
        });
    }

    if (addBtn) addBtn.addEventListener('click', addAuthor);
    
    const deleteBtns = document.querySelectorAll('.btn-danger');
    deleteBtns.forEach(btn => {
        if(btn.textContent.includes('ลบผู้จัดทำ')) {
             btn.addEventListener('click', removeAuthor);
        }
    });

    if (depSelector) depSelector.addEventListener('change', syncDepartment);

    // เริ่มการทำงาน
    renderAuthorsFromData();
    syncDepartment();
});