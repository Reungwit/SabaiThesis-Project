function toggleModal(show) {
    const modal = document.getElementById('deleteModal');
    if (show) {
        modal.classList.add('active');
        document.body.style.overflow = 'hidden'; // ป้องกันการ scroll พื้นหลัง
    } else {
        modal.classList.remove('active');
        document.body.style.overflow = 'auto';
    }
}

// ปิด modal เมื่อคลิกพื้นที่สีดำรอบๆ
window.onclick = function(event) {
    const modal = document.getElementById('deleteModal');
    if (event.target == modal) {
        toggleModal(false);
    }
}

// ปิดด้วยปุ่ม Escape
document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') toggleModal(false);
});