document.addEventListener('DOMContentLoaded', function () {
    
    /**
     * ฟังก์ชันสำหรับจัดการการเพิ่ม/ลบย่อหน้า
     * @param {string} containerId - ID ของ div ที่จะใส่ textarea
     * @param {string} addBtnId - ID ของปุ่มเพิ่ม
     * @param {string} removeBtnId - ID ของปุ่มลบ
     * @param {string} labelPrefix - ข้อความนำหน้า label (เช่น 'บทคัดย่อ (ย่อหน้าที่')
     * @param {string} initialDataJson - ข้อมูล JSON เริ่มต้น (ถ้ามี)
     */
    function setupParagraphManager(containerId, addBtnId, removeBtnId, labelPrefix, initialDataJson) {
        const container = document.getElementById(containerId);
        const addBtn = document.getElementById(addBtnId);
        const removeBtn = document.getElementById(removeBtnId);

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
            if (container.children.length > 1) {
                container.removeChild(container.lastChild);
            }
        };

        addBtn.addEventListener('click', () => addParagraph());
        removeBtn.addEventListener('click', removeParagraph);
        
        // โหลดข้อมูลเริ่มต้น (ถ้ามี)
        try {
            const initialData = JSON.parse(initialDataJson || '[]');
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

    // ตั้งค่าสำหรับแต่ละส่วน
    setupParagraphManager(
        'abstract-th-container', 
        'add-abstract-th', 
        'remove-abstract-th', 
        'บทคัดย่อ (ย่อหน้าที่', 
        '{{ initial.abstract_th_json|escapejs|default:"[]" }}'
    );

    setupParagraphManager(
        'abstract-en-container', 
        'add-abstract-en', 
        'remove-abstract-en', 
        'บทคัดย่อ (ย่อหน้าที่', 
        '{{ initial.abstract_en_json|escapejs|default:"[]" }}'
    );
    
    setupParagraphManager(
        'acknowledgement-container', 
        'add-acknowledgement', 
        'remove-acknowledgement', 
        'กิตติกรรมประกาศ (ย่อหน้าที่', 
        '{{ initial.acknowledgement_json|escapejs|default:"[]" }}'
    );

    // ฟังก์ชันสำหรับรวบรวมข้อมูลจาก textarea ให้เป็น JSON ก่อน submit
    document.getElementById('myForm').addEventListener('submit', function () {
        const gatherData = (containerId) => {
            const container = document.getElementById(containerId);
            const textareas = container.querySelectorAll('textarea');
            const data = Array.from(textareas).map(ta => ta.value.replace(/\r?\n/g, " ").replace(/\s+/g, " ").trim());
            return JSON.stringify(data);
        };

        document.getElementById('abstract_th_json_input').value = gatherData('abstract-th-container');
        document.getElementById('abstract_en_json_input').value = gatherData('abstract-en-container');
        document.getElementById('acknowledgement_json_input').value = gatherData('acknowledgement-container');
    });
});