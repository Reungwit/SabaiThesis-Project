// certificate.js

document.addEventListener("DOMContentLoaded", function () {
    const committeeFields = [
        { selectId: 'comm_dean', manualId: 'comm_dean_manual_container' },
        { selectId: 'comm_prathan', manualId: 'comm_prathan_manual_container' },
        { selectId: 'comm_first', manualId: 'comm_first_manual_container' },
        { selectId: 'comm_sec', manualId: 'comm_sec_manual_container' }
    ];

    function handleToggle(selectId, manualContainerId) {
        const select = document.getElementById(selectId);
        const container = document.getElementById(manualContainerId);
        
        if (!select || !container) return;

        select.addEventListener('change', function () {
            if (this.value === 'others') {
                container.style.display = 'block';
                container.classList.remove('hidden');
            } else {
                container.style.display = 'none';
                container.classList.add('hidden');
            }
        });
    }

    committeeFields.forEach(field => {
        handleToggle(field.selectId, field.manualId);
    });

    // === Advisor Department Filter ===
    const deptFilters = document.querySelectorAll('.dept-filter');
    deptFilters.forEach(filter => {
        filter.addEventListener('change', function() {
            const targetId = this.getAttribute('data-target');
            const targetSelect = document.getElementById(targetId);
            if (!targetSelect) return;

            const selectedDept = this.value;
            console.log(`[Dept Filter] ${targetId} filtering by: "${selectedDept}"`);

            Array.from(targetSelect.options).forEach(option => {
                // เก็บค่าว่าง, ตัวเลือกเริ่มต้นของคณบดี, และ "อื่นๆ" ไว้เสมอ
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

            // Reset if currently selected is hidden
            const currentOption = targetSelect.options[targetSelect.selectedIndex];
            if (currentOption && currentOption.hidden && currentOption.value !== "others") {
                targetSelect.value = "";
                targetSelect.dispatchEvent(new Event('change'));
            }
        });
    });
});
