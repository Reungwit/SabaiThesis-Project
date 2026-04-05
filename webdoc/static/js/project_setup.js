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
        labelTh.className = 'form-label';
        labelTh.textContent = `ชื่อผู้จัดทำคนที่ ${index} (ภาษาไทย):`;
        if (index === 1) {
            const asterisk = document.createElement('span');
            asterisk.className = 'required-asterisk';
            asterisk.textContent = ' *';
            labelTh.appendChild(asterisk);
        }

        const inputTh = document.createElement('input');
        inputTh.type = 'text';
        inputTh.name = `name_author_th_${index}`;
        inputTh.className = 'form-control mb-2';
        inputTh.value = name_th || '';

        // ส่วนภาษาอังกฤษ
        const labelEn = document.createElement('label');
        labelEn.className = 'form-label';
        labelEn.textContent = `ชื่อผู้จัดทำคนที่ ${index} (ภาษาอังกฤษ):`;
        if (index === 1) {
            const asterisk = document.createElement('span');
            asterisk.className = 'required-asterisk';
            asterisk.textContent = ' *';
            labelEn.appendChild(asterisk);
        }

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

    // === 5. จัดการระบบอาจารย์ (เลือก/อื่นๆ) ===
    const advisorSelect = document.getElementById('advisor_th');
    const coadvisorSelect = document.getElementById('coadvisor_th');

    function handleAdvisorChange(selectId, manualContainerId, enId) {
        const select = document.getElementById(selectId);
        const container = document.getElementById(manualContainerId);
        const enInput = document.getElementById(enId);
        
        if (!select || !container || !enInput) return;

        const val = select.value;
        console.log(`[Advisor Debug] ${selectId} changed to: "${val}"`);

        if (val === 'others') {
            // โหมดกรอกเอง
            container.style.display = 'block';
            container.classList.remove('hidden');
            enInput.readOnly = false;
            enInput.style.backgroundColor = '#ffffff';
            enInput.style.cursor = 'text';
            console.log(`[Advisor Debug] Showing manual input for ${selectId}`);
        } else {
            // โหมดเลือกจากรายการ หรือ ไม่เลือก
            container.style.display = 'none';
            container.classList.add('hidden');
            enInput.readOnly = true;
            enInput.style.backgroundColor = '#f1f5f9';
            enInput.style.cursor = 'not-allowed';
            
            const selectedOption = select.options[select.selectedIndex];
            if (selectedOption && val !== '') {
                // มีการเลือกอาจารย์จาก Master Data
                const enName = selectedOption.getAttribute('data-en') || '';
                enInput.value = enName;
                console.log(`[Advisor Debug] Auto-filled EN Name: "${enName}"`);
            } else {
                // เลือก "-- เลือกอาจารย์ --" หรือค่าว่าง
                enInput.value = '';
                console.log(`[Advisor Debug] Cleared EN Name`);
            }
        }
    }

    if (advisorSelect) {
        advisorSelect.addEventListener('change', () => handleAdvisorChange('advisor_th', 'advisor_th_manual_container', 'advisor_en'));
        // เรียกใช้ครั้งแรกเพื่อตั้งค่าหินเริ่มต้น
        setTimeout(() => handleAdvisorChange('advisor_th', 'advisor_th_manual_container', 'advisor_en'), 50);
    }

    if (coadvisorSelect) {
        coadvisorSelect.addEventListener('change', () => handleAdvisorChange('coadvisor_th', 'coadvisor_th_manual_container', 'coadvisor_en'));
        setTimeout(() => handleAdvisorChange('coadvisor_th', 'coadvisor_th_manual_container', 'coadvisor_en'), 50);
    }

    // === 6. ระบบกรองสาขาวิชา (Department Filter) ===
    const deptFilters = document.querySelectorAll('.dept-filter');
    deptFilters.forEach(filter => {
        filter.addEventListener('change', function() {
            const targetId = this.getAttribute('data-target');
            const targetSelect = document.getElementById(targetId);
            if (!targetSelect) return;

            const selectedDept = this.value;
            console.log(`[Dept Filter] ${targetId} filtering by: "${selectedDept}"`);

            Array.from(targetSelect.options).forEach(option => {
                // เก็บ "ว่าง" และ "อื่นๆ" ไว้เสมอ
                if (option.value === "" || option.value === "others") {
                    option.hidden = false;
                    option.style.display = "";
                    return;
                }
                
                const dept = option.getAttribute('data-dept');
                if (selectedDept === "" || dept === selectedDept) {
                    option.hidden = false;
                    option.style.display = "";
                } else {
                    option.hidden = true;
                    option.style.display = "none";
                }
            });

            // เช็คว่าค่าปัจจุบันยังแสดงอยู่ไหม ถ้าไม่ให้ Reset เป็นค่าว่าง
            const currentOption = targetSelect.options[targetSelect.selectedIndex];
            if (currentOption && currentOption.hidden && currentOption.value !== "others") {
                targetSelect.value = "";
                // ยิง event change เพื่อให้ handleAdvisorChange ทำงาน (ล้างค่า EN)
                targetSelect.dispatchEvent(new Event('change'));
            }
        });
    });

    // เริ่มการทำงาน
    renderAuthorsFromData();
    syncDepartment();
});