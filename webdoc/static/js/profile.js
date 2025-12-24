document.addEventListener('DOMContentLoaded', function() {
    const deleteModal = document.getElementById('deleteModal');
    const cancelBtn = document.getElementById('cancelDeleteModalBtn');
    const targetInput = document.getElementById('deleteTargetInput');
    const targetLabel = document.getElementById('deleteTargetLabel');

    // ฟังก์ชันเปิด/ปิด Modal
    function toggleModal(show) {
        if (show) {
            deleteModal.style.display = 'flex';
            setTimeout(() => deleteModal.classList.add('active'), 10);
        } else {
            deleteModal.classList.remove('active');
            setTimeout(() => deleteModal.style.display = 'none', 300);
        }
    }

    // ดักจับปุ่มที่มี class 'open-delete-modal-btn' ทั้งหมด
    const deleteButtons = document.querySelectorAll('.open-delete-modal-btn');
    deleteButtons.forEach(btn => {
        btn.addEventListener('click', function() {
            const target = this.getAttribute('data-target');
            const label = this.getAttribute('data-label');

            // อัปเดตข้อมูลใน Modal ก่อนแสดงผล
            targetInput.value = target;
            targetLabel.textContent = label;

            toggleModal(true);
        });
    });

    // ปุ่มยกเลิก
    if (cancelBtn) {
        cancelBtn.addEventListener('click', () => toggleModal(false));
    }

    // คลิกพื้นหลังเพื่อปิด
    window.addEventListener('click', (e) => {
        if (e.target === deleteModal) toggleModal(false);
    });
});