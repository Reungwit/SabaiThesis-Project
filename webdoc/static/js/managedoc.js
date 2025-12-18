// Turnstile callback เมื่อยืนยันตัวตนสำเร็จ
function onTurnstileSuccess(token) {
    // เปิดใช้งานปุ่มทั้งหมด
    document.getElementById('btnCoverTh').disabled = false;
    document.getElementById('btnCoverSec').disabled = false;
    document.getElementById('btnCoverEn').disabled = false;
}

// ตั้งค่า Turnstile callback
window.onload = function () {
    if (window.turnstile) {
        // หา Turnstile widget ทั้งหมดและตั้งค่า callback
        const widgets = document.querySelectorAll('.cf-turnstile');
        widgets.forEach(function (widget) {
            widget.setAttribute('data-callback', 'onTurnstileSuccess');
        });
    }
};