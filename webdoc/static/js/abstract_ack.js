document.addEventListener('DOMContentLoaded', function () {
    window.getJsonData = function (id) {
        try {
            const element = document.getElementById(id);
            if (!element) return [];
            return JSON.parse(element.textContent) || [];
        } catch (e) {
            console.error("Error parsing JSON for " + id, e);
            return [];
        }
    };

    // -------------------------------
    // ดึงข้อมูล JSON ที่ฝังใน template
    // -------------------------------
    const abstractThData = getJsonData('data-abstract-th');
    const abstractEnData = getJsonData('data-abstract-en');
    const acknowData     = getJsonData('data-acknow');

    // -------------------------------
    // เรียกใช้งาน setupParagraphManager
    // -------------------------------
    if (typeof setupParagraphManager === "function") {

        setupParagraphManager(
            'abstract-th-container',
            'add-abstract-th',
            'remove-abstract-th',
            'บทคัดย่อ (ย่อหน้าที่',
            abstractThData
        );

        setupParagraphManager(
            'abstract-en-container',
            'add-abstract-en',
            'remove-abstract-en',
            'บทคัดย่อ (ย่อหน้าที่',
            abstractEnData
        );

        setupParagraphManager(
            'acknowledgement-container',
            'add-acknowledgement',
            'remove-acknowledgement',
            'กิตติกรรมประกาศ (ย่อหน้าที่',
            acknowData
        );
    } else {
        console.warn("setupParagraphManager() is not defined");
    }

});

/**
 * ฟังก์ชันสำหรับจัดการการเพิ่ม/ลบย่อหน้า
 * ประกาศเป็น Global scope (เอาไว้นอก DOMContentLoaded หรือ window.x) เพื่อให้ HTML เรียกใช้ได้
 */
function setupParagraphManager(containerId, addBtnId, removeBtnId, labelPrefix, initialDataJson) {
    const container = document.getElementById(containerId);
    const addBtn = document.getElementById(addBtnId);
    const removeBtn = document.getElementById(removeBtnId);

    if (!container || !addBtn || !removeBtn) return; // ป้องกัน error ถ้าไม่เจอ element

    // ฟังก์ชันสำหรับเพิ่มย่อหน้าใหม่
    const addParagraph = (text = '') => {
        const paragraphCount = container.children.length;
        const newIndex = paragraphCount + 1;

        const wrapper = document.createElement('div');
        wrapper.className = 'mb-2';
        
        const label = document.createElement('label');
        label.className = 'form-label';
        label.textContent = `${labelPrefix} ${newIndex})`;
        
        const textarea = document.createElement('textarea');
        textarea.className = 'form-control';
        textarea.rows = 6;
        textarea.value = text;
        
        wrapper.appendChild(label);
        wrapper.appendChild(textarea);
        container.appendChild(wrapper);
    };

    // ฟังก์ชันสำหรับลบย่อหน้าล่าสุด
    const removeParagraph = () => {
        if (container.children.length > 0) { // แก้จาก > 1 เป็น > 0 ถ้าต้องการลบได้หมด หรือ > 1 เพื่อเหลือไว้ 1
            container.removeChild(container.lastChild);
        }
    };

    // ล้าง event listener เก่า (ถ้ามี) เพื่อป้องกันการกดเบิ้ล (Optional)
    const newAddBtn = addBtn.cloneNode(true);
    const newRemoveBtn = removeBtn.cloneNode(true);
    addBtn.parentNode.replaceChild(newAddBtn, addBtn);
    removeBtn.parentNode.replaceChild(newRemoveBtn, removeBtn);

    newAddBtn.addEventListener('click', () => addParagraph());
    newRemoveBtn.addEventListener('click', removeParagraph);
    
    // โหลดข้อมูลเริ่มต้น (ถ้ามี)
    try {
        // เช็คว่า initialDataJson เป็น object อยู่แล้ว หรือเป็น string
        let initialData = initialDataJson;
        if (typeof initialDataJson === 'string') {
             // ถ้าเป็น string ว่าง หรือ '[]'
             if (!initialDataJson || initialDataJson === 'None') initialDataJson = '[]';
             initialData = JSON.parse(initialDataJson);
        }
        
        // Clear existing content before adding initial data (ถ้าต้องการ)
        container.innerHTML = ''; 

        if (Array.isArray(initialData) && initialData.length > 0) {
            initialData.forEach(text => addParagraph(text));
        } else {
            addParagraph(); // เพิ่มอย่างน้อย 1 ย่อหน้าถ้าไม่มีข้อมูล
        }
    } catch (e) {
        console.error('Invalid initial JSON data:', e);
        addParagraph(); // เพิ่มย่อหน้าเริ่มต้นถ้าข้อมูลผิดพลาด
    }
}

// ส่วนจัดการ Form Submit ให้ทำงานเมื่อโหลดหน้าเสร็จ
document.addEventListener('DOMContentLoaded', function () {
    const myForm = document.getElementById('myForm');
    if (myForm) {
        myForm.addEventListener('submit', function () {
            const gatherData = (containerId) => {
                const container = document.getElementById(containerId);
                const textareas = container.querySelectorAll('textarea');
                // แปลงเป็น array ของ string
                const data = Array.from(textareas).map(ta => ta.value.replace(/\r?\n/g, " ").replace(/\s+/g, " ").trim());
                return JSON.stringify(data);
            };

            document.getElementById('abstract_th_json_input').value = gatherData('abstract-th-container');
            document.getElementById('abstract_en_json_input').value = gatherData('abstract-en-container');
            document.getElementById('acknowledgement_json_input').value = gatherData('acknowledgement-container');
        });
    }
});