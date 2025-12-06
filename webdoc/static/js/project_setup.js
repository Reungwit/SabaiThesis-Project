// project_setup.js

document.addEventListener("DOMContentLoaded", function () {
    // Elements
    const container = document.getElementById('author-container');
    const addBtn = document.getElementById('add-button');
    const removeBtn = document.getElementById('remove-button'); // เช็คว่าใน HTML มีปุ่ม ID นี้หรือไม่ (ในโค้ดเก่าคุณใช้ class="btn-danger" ไม่มี ID)
    const depSelector = document.getElementById('dep_selector');
    const depEnInput = document.getElementById('dep_en');
    const depEnDisplay = document.getElementById('dep_en_display');

   // ฟังก์ชันอ่านข้อมูล JSON จาก Script Tag อย่างปลอดภัย
    function getJsonData(id) {
        const element = document.getElementById(id);
        if (!element) return [];
        try {
            // .textContent จะได้ JSON array แท้ๆ เช่น ["สมชาย", "สมหญิง"]
            return JSON.parse(element.textContent) || [];
        } catch (e) {
            console.error('Error parsing JSON for ' + id, e);
            return [];
        }
    }

    // เรียกใช้ฟังก์ชัน ดึงข้อมูลมาเป็น Array จริงๆ (ไม่ใช่ String)
    let initialAuthorsTh = getJsonData('authors-th-data');
    let initialAuthorsEn = getJsonData('authors-en-data');


    let authorCount = 0;
    const maxAuthors = 2; 

    function createAuthorInput(index, name_th = '', name_en = '') {
        
        const authorBlock = document.createElement('div');
        authorBlock.className = 'author-input-block';
        authorBlock.style.marginBottom = '15px'; // เพิ่มระยะห่างหน่อย

        const labelTh = document.createElement('label');
        labelTh.textContent = `ชื่อผู้จัดทำคนที่ ${index} (ภาษาไทย):`;
        labelTh.className = 'form-label';

        const inputTh = document.createElement('input');
        inputTh.type = 'text';
        inputTh.name = `name_author_th_${index}`;
        inputTh.className = 'form-control mb-2';
        inputTh.value = name_th || '';

        const labelEn = document.createElement('label');
        labelEn.textContent = `ชื่อผู้จัดทำคนที่ ${index} (ภาษาอังกฤษ):`;
        labelEn.className = 'form-label';

        const inputEn = document.createElement('input');
        inputEn.type = 'text';
        inputEn.name = `name_author_en_${index}`;
        inputEn.className = 'form-control';
        inputEn.value = name_en || '';

        authorBlock.appendChild(labelTh);
        authorBlock.appendChild(inputTh);
        authorBlock.appendChild(labelEn);
        authorBlock.appendChild(inputEn);

        if (container) container.appendChild(authorBlock);
    }

    function renderAuthorsFromData() {
        if (!container) return;
        container.innerHTML = '';
        
        // ถ้าไม่มีข้อมูลเลย ให้แสดงอย่างน้อย 1 คน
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

    // หมายเหตุ: ใน HTML คุณไม่ได้ใส่ id="remove-button" ให้ปุ่มลบ (เห็นใส่แค่ class)
    // คุณควรไปแก้ HTML ปุ่มลบเป็น: <button type="button" id="remove-button" class="btn btn-danger">ลบผู้จัดทำ</button>
    function removeAuthor() {
        if (!container) return;
        // เช็คว่ามีลูกให้ลบไหม
        if (container.children.length > 0) {
            container.removeChild(container.lastElementChild);
            authorCount--;
            // ถ้าลบหมดเกลี้ยงเหลือ 0 อาจจะรีเซ็ตให้เหลือ 1 หรือไม่แล้วแต่ logic ครับ
            if (authorCount < 0) authorCount = 0; 
            updateAddButtonState();
        }
    }

    function updateAddButtonState() {
        if (addBtn) addBtn.disabled = (authorCount >= maxAuthors);
    }

    function syncDepartment() {
        if (!depSelector) return;
        const sel = depSelector.options[depSelector.selectedIndex];
        if (!sel) return;
        const en = sel.getAttribute('data-en') || '';
        if (depEnInput) depEnInput.value = en;
        if (depEnDisplay) depEnDisplay.value = en;
    }

    // Attach listeners
    if (addBtn) addBtn.addEventListener('click', addAuthor);
    
    // แก้ไข: หาปุ่มลบจาก class ถ้า id ไม่มี
    const deleteBtns = document.querySelectorAll('.btn-danger');
    deleteBtns.forEach(btn => {
        if(btn.textContent.includes('ลบผู้จัดทำ')) {
             btn.addEventListener('click', removeAuthor);
        }
    });

    if (depSelector) depSelector.addEventListener('change', syncDepartment);

    // Initial render
    renderAuthorsFromData();
    syncDepartment();
});