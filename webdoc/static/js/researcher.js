const container = document.getElementById('researcherContainer');
      const btnAdd = document.getElementById('btnAddResearcher');
      const tplHtml = document.getElementById('researcherTemplate').innerHTML.trim();

      // จัดเลขลำดับ + name ให้ตรง pattern r{index}_{field}, education_{index}[]
      function renumber() {
        const cards = container.querySelectorAll('.researcher-card');
        cards.forEach((card, idx) => {
          const newIndex = idx + 1;
          card.dataset.index = newIndex;

          const headerTitle = card.querySelector('.researcher-header h3');
          if (headerTitle) {
            headerTitle.textContent = `ผู้วิจัยคนที่ ${newIndex}`;
          }

          // ฟิลด์หลัก: name/major/address/phone/email
          card.querySelectorAll('[data-field]').forEach(el => {
            const field = el.dataset.field;
            el.name = `r${newIndex}_${field}`;
          });

          // การศึกษา
          const eduContainer = card.querySelector('.edu-container');
          if (eduContainer) {
            eduContainer.dataset.index = newIndex;
            eduContainer.querySelectorAll('.edu-row input').forEach(input => {
              input.name = `education_${newIndex}[]`;
            });
          }
        });
      }

      function addResearcher() {
        const nextIndex = container.querySelectorAll('.researcher-card').length + 1;
        const html = tplHtml
          .replace(/__INDEX__/g, String(nextIndex))
          .replace(/__NO__/g, String(nextIndex));

        container.insertAdjacentHTML('beforeend', html);
        renumber();
      }

      function removeResearcher(cardEl) {
        cardEl.remove();
        renumber();
      }

      function handleEduButtons(e) {
        if (e.target.classList.contains('btn-add-edu')) {
          const box = e.target.closest('.edu-container');
          const list = box.querySelector('.edu-list');
          const index = box.dataset.index;

          const row = document.createElement('div');
          row.className = 'edu-row';
          row.innerHTML = `
            <input type="text" class="form-input" name="education_${index}[]">
            <button type="button" class="btn-small btn-danger btn-remove-edu">ลบ</button>
          `;
          list.appendChild(row);
        }

        if (e.target.classList.contains('btn-remove-edu')) {
          const row = e.target.closest('.edu-row');
          const list = row.parentNode;
          if (list.children.length > 1) {
            row.remove();
          } else {
            // เหลือแถวเดียว เคลียร์ค่าแทนลบ
            const input = row.querySelector('input');
            if (input) input.value = '';
          }
        }
      }

      // Event: เพิ่มผู้วิจัย
      btnAdd.addEventListener('click', addResearcher);

      // Event delegation: ลบผู้วิจัย + ปุ่มการศึกษา
      container.addEventListener('click', (e) => {
        if (e.target.classList.contains('btn-remove-researcher')) {
          const card = e.target.closest('.researcher-card');
          if (card) {
            removeResearcher(card);
          }
          return;
        }
        handleEduButtons(e);
      });

      // ถ้าไม่มี researcher-card จาก Django เลย ให้สร้าง card แรก
      if (container.querySelectorAll('.researcher-card').length === 0) {
        addResearcher();
      } else {
        // มี initial แล้ว จัดระเบียบ index/name ให้ชัวร์
        renumber();
      }