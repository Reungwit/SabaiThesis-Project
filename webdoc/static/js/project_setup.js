
    const initialAuthorsTh = JSON.parse('{{ initial.authors_th_json|default:"[]"|escapejs }}');
    const initialAuthorsEn = JSON.parse('{{ initial.authors_en_json|default:"[]"|escapejs }}');

    let authorCount = 0;
    const maxAuthors = 2;
    const container = document.getElementById('author-container');
    const addBtn = document.getElementById('add-button');

    function createAuthorInput(index, name_th = '', name_en = '') {
        const authorBlock = document.createElement('div');
        authorBlock.className = 'author-input-block'; // ใช้สำหรับลบทีละบล็อก

        const labelTh = document.createElement('label');
        labelTh.setAttribute('for', `name_author_th_${index}`);
        labelTh.textContent = `ชื่อผู้จัดทำคนที่ ${index} (ภาษาไทย):`;

        const inputTh = document.createElement('input');
        inputTh.type = 'text';
        inputTh.id = `name_author_th_${index}`;
        inputTh.name = `name_author_th_${index}`;
        inputTh.value = name_th;

        const labelEn = document.createElement('label');
        labelEn.setAttribute('for', `name_author_en_${index}`);
        labelEn.textContent = `ชื่อผู้จัดทำคนที่ ${index} (ภาษาอังกฤษ):`;

        const inputEn = document.createElement('input');
        inputEn.type = 'text';
        inputEn.id = `name_author_en_${index}`;
        inputEn.name = `name_author_en_${index}`;
        inputEn.value = name_en;

        authorBlock.appendChild(labelTh);
        authorBlock.appendChild(inputTh);
        authorBlock.appendChild(labelEn);
        authorBlock.appendChild(inputEn);

        container.appendChild(authorBlock);
    }

    function renderAuthorsFromData() {
        container.innerHTML = '';
        const count = Math.max(initialAuthorsTh.length, initialAuthorsEn.length);

        if (count === 0) {
            // ถ้าไม่มีข้อมูลเลย ให้สร้างช่องว่าง 1 ช่อง
            addAuthor();
        } else {
            for (let i = 0; i < count; i++) {
                createAuthorInput(i + 1, initialAuthorsTh[i] || '', initialAuthorsEn[i] || '');
            }
            authorCount = count;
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
        if (authorCount > 1) {
            container.removeChild(container.lastElementChild);
            authorCount--;
            updateAddButtonState();
        }
    }

    function updateAddButtonState() {
        if (addBtn) {
            addBtn.disabled = authorCount >= maxAuthors;
        }
    }

    // เริ่มการทำงานเมื่อ DOM โหลดเสร็จ
    document.addEventListener("DOMContentLoaded", renderAuthorsFromData);
