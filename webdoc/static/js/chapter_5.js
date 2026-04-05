/* ---------- helpers ---------- */
    const THAI_LETTERS = ['ก','ข','ค','ง','จ','ฉ','ช','ซ','ฌ','ญ','ฎ','ฏ','ฐ','ฑ','ฒ','ณ','ด','ต','ถ','ท','ธ','น','บ','ป','ผ','ฝ','พ','ฟ','ภ','ม','ย','ร','ล','ว','ศ','ษ','ส','ห','ฬ','อ','ฮ'];

    function indexToThai(idx) {
      return THAI_LETTERS[idx] || '?';
    }

    function qs(id) { return document.getElementById(id); }

    function getJsonScript(id) {
      const el = document.getElementById(id);
      if (!el) return null;
      try { return JSON.parse(el.textContent); } catch (e) { return null; }
    }

    /* ================= บทนำ (introData) ================= */
    let introData = { paragraphs: [], subnodes: [] };

    function introFromTextarea() {
      const ta = qs('intro_body');
      if (!ta) return { paragraphs: [], subnodes: [] };
      const raw = (ta.value || '').trim();
      if (!raw) return { paragraphs: [], subnodes: [] };

      // ถ้ามาเป็น JSON อยู่แล้ว
      try {
        const d = JSON.parse(raw);
        if (d && (Array.isArray(d.paragraphs) || Array.isArray(d.subnodes))) {
          return {
            paragraphs: Array.isArray(d.paragraphs) ? d.paragraphs.slice() : [],
            subnodes: Array.isArray(d.subnodes) ? d.subnodes.slice() : [],
          };
        }
      } catch (e) { }

      // ถ้าเป็นข้อความธรรมดา → แตกเป็นย่อหน้า
      const paras = raw.replace(/\r\n/g, '\n')
        .split(/\n{2,}/)
        .map(s => s.trim())
        .filter(Boolean);
      return { paragraphs: paras, subnodes: [] };
    }

    function syncIntroHidden() {
      const h = qs('intro_body');
      if (h) {
        h.value = JSON.stringify(introData);
      }
    }

    function refreshIntroButtons() {
      const btn = qs('btnAddIntroNode');
      if (btn) {
        const next = ' 5.' + ((introData.subnodes?.length || 0) + 1);
        btn.querySelector('span:last-child').textContent = 'เพิ่มหัวข้อย่อยในบทนำ' + next;
      }
    }

    function renderIntroParas() {
      const mount = qs('intro-paras');
      if (!mount) return;
      mount.innerHTML = '';
      if (!introData.paragraphs || introData.paragraphs.length === 0) {
        mount.className = '';
        refreshIntroButtons();
        return;
      }
      mount.className = 'chapter2-sections-wrapper';

      introData.paragraphs.forEach((p, i) => {
        const row = document.createElement('div');
        row.className = 'para-row';

        const ta = document.createElement('textarea');
        ta.value = p || '';
        ta.placeholder = 'พิมพ์คำอธิบาย...';
        ta.addEventListener('input', e => {
          introData.paragraphs[i] = e.target.value;
          syncIntroHidden();
        });

        const del = document.createElement('button');
        del.type = 'button';
        del.className = 'del-para-btn danger';
        del.textContent = 'ลบ';
        del.addEventListener('click', () => {
          introData.paragraphs.splice(i, 1);
          renderIntroParas();
        });

        row.appendChild(ta);
        row.appendChild(del);
        mount.appendChild(row);
      });
      refreshIntroButtons();
      syncIntroHidden();
    }

    function renderIntroNodes() {
      const wrap = qs('intro-nodes');
      if (!wrap) return;
      wrap.innerHTML = '';
      if (!introData.subnodes || introData.subnodes.length === 0) {
        wrap.className = '';
        refreshIntroButtons();
        return;
      }
      wrap.className = 'chapter2-sections-wrapper';

      introData.subnodes.forEach((n, idx) => {
        const card = document.createElement('div');
        card.className = 'chapter-section-card';

        const head = document.createElement('div');
        head.className = 'chapter-head-row';

        const badge = document.createElement('div');
        badge.className = 'badge-no';
        badge.textContent = '5.' + (idx + 1);

        const title = document.createElement('input');
        title.type = 'text';
        title.className = 'chapter-title-input';
        title.placeholder = 'หัวข้อย่อยของบทนำ';
        title.value = n.title || '';
        title.addEventListener('input', e => {
          n.title = e.target.value;
          syncIntroHidden();
        });

        const del = document.createElement('button');
        del.type = 'button';
        del.className = 'mini-btn danger';
        del.textContent = 'ลบหัวข้อย่อย';
        del.addEventListener('click', () => {
          introData.subnodes.splice(idx, 1);
          renderIntroNodes();
          syncIntroHidden();
        });

        head.appendChild(badge);
        head.appendChild(title);
        head.appendChild(del);
        card.appendChild(head);

        const paras = document.createElement('div');
        (n.paragraphs || []).forEach((txt, i) => {
          const row = document.createElement('div');
          row.className = 'para-row';

          const ta = document.createElement('textarea');
          ta.value = txt || '';
          ta.placeholder = 'ย่อหน้าในหัวข้อย่อย...';
          ta.addEventListener('input', e => {
            n.paragraphs[i] = e.target.value;
            syncIntroHidden();
          });

          const delp = document.createElement('button');
          delp.type = 'button';
          delp.className = 'del-para-btn danger';
          delp.textContent = 'ลบ';
          delp.addEventListener('click', () => {
            n.paragraphs.splice(i, 1);
            renderIntroNodes();
          });

          row.appendChild(ta);
          row.appendChild(delp);
          paras.appendChild(row);
        });

        const addp = document.createElement('button');
        addp.type = 'button';
        addp.className = 'add-para-btn';
        addp.textContent = '➕ เพิ่มย่อหน้าในหัวข้อย่อยนี้';
        addp.addEventListener('click', () => {
          if (!n.paragraphs) n.paragraphs = [];
          n.paragraphs.push('');
          renderIntroNodes();
        });

        paras.appendChild(addp);
        card.appendChild(paras);
        wrap.appendChild(card);
      });

      refreshIntroButtons();
      syncIntroHidden();
    }

    /* ================= หัวข้อหลัก 5.x + หัวข้อย่อย 5 ระดับ ================= */
    function makeNode() {
      return { text: '', paragraphs: [], children: [] };
    }

    function makeSection(no, title) {
      return { title_no: no, title: title || '', body_paragraphs: [], items: [makeNode()] };
    }

    let sectionsState = [];

    function syncSectionsHidden() {
      const h = qs('chapter5_json');
      if (h) h.value = JSON.stringify(sectionsState);
    }

    function buildNodeNumber(no, path) {
      if (!path || path.length === 0) return no;
      return no + '.' + path.map(i => i + 1).join('.');
    }

    // level: 1 = 5.x, 2 = 5.x.x, 3 = 5.x.x.x, 4 = 5.x.x.x.x, 5 = 5.x.x.x.x.x (ใช้ ก,ข,...)
    function getNodeLevel(sectionObj, pathArr) {
      const baseSegs = (sectionObj.title_no || '').split('.').length || 1;
      const depthSegs = baseSegs + (pathArr?.length || 0);
      return depthSegs - 1;
    }

    function getNodeDisplayNo(sectionObj, pathArr) {
      const level = getNodeLevel(sectionObj, pathArr);
      const numeric = buildNodeNumber(sectionObj.title_no, pathArr);
      if (level < 4) return numeric;

      // ตั้งแต่ level 4 ขึ้นไป (ตัวเลข 5 ชุด เช่น 5.1.1.1.1)
      const formatEl = document.querySelector('input[name="deep_format"]:checked');
      const format = formatEl ? formatEl.value : 'numbered';
      const idx = pathArr[pathArr.length - 1] || 0;

      if (format === 'dash') return '-';
      if (format === 'thai_alpha') {
        if (level === 4) return numeric;
        return indexToThai(idx) + ")";
      }
      
      // Numbered: x. หรือ x.y
      const startDeepIndex = 2; // baseSegs=2 -> pathArr[2] คือจุดเริ่มระดับ 5
      const deepSegments = pathArr.slice(startDeepIndex);
      if (deepSegments.length === 1) {
        return (deepSegments[0] + 1) + ".";
      } else if (deepSegments.length === 2) {
        return (deepSegments[0] + 1) + "." + (deepSegments[1] + 1);
      }
      return (idx + 1) + ".";
    }

    function getNextChildLabel(sectionObj, parentPath, parentLevel, childrenCount) {
      const formatEl = document.querySelector('input[name="deep_format"]:checked');
      const format = formatEl ? formatEl.value : 'numbered';

      // ลูกของ level < 3 → ยังเป็นเลขปกติ
      // หรือถ้าแม่เป็น level 3 (ระดับ 4) และใช้ thai_alpha -> ลูก (ระดับ 5) ยังเป็นเลขปกติ
      if (parentLevel < 3 || (parentLevel === 3 && format === 'thai_alpha')) {
        const newPath = [...parentPath, childrenCount];
        return buildNodeNumber(sectionObj.title_no, newPath);
      }
      
      // ลูกจะเป็นระดับ 5 (level 4) ขึ้นไป

      if (format === 'dash') return '-';
      if (format === 'thai_alpha') return indexToThai(childrenCount) + ")";

      // Numbered preview: x. หรือ x.y
      const startDeepIndex = 2;
      const parentPathInDeep = parentPath.slice(startDeepIndex);
      if (parentPathInDeep.length === 0) {
        // แม่ยังไม่ถึงระดับ Deep -> ลูกจะเป็นระดับ 5 (ชั้นแรกของ Deep) -> แสดง "x."
        return (childrenCount + 1) + ".";
      } else if (parentPathInDeep.length === 1) {
        // แม่คือระดับ 5 (ชั้นแรก) -> ลูกจะเป็นระดับ 6 (ชั้นที่สอง) -> แสดง "x.y"
        return (parentPathInDeep[0] + 1) + "." + (childrenCount + 1);
      }
      return (childrenCount + 1) + ".";
    }

    function getNodeByPath(sec, path) {
      if (path.length === 0) return null;
      let cur = sec.items[path[0]];
      for (let i = 1; i < path.length; i++) {
        cur = cur.children[path[i]];
      }
      return cur;
    }

    function getNextSectionNumber() {
      if (sectionsState.length === 0) return '5.1';
      const last = sectionsState[sectionsState.length - 1].title_no || '5.1';
      const idx = parseInt((last.split('.')[1] || '1'), 10) || 1;
      return '5.' + (idx + 1);
    }

    function removeNodeByPath(sectionObj, pathArr) {
      if (!Array.isArray(pathArr) || pathArr.length === 0) return false;
      if (pathArr.length === 1) {
        if (!Array.isArray(sectionObj.items)) return false;
        sectionObj.items.splice(pathArr[0], 1);
        return true;
      }
      const parentPath = pathArr.slice(0, -1);
      const parent = getNodeByPath(sectionObj, parentPath);
      if (!parent || !Array.isArray(parent.children)) return false;
      parent.children.splice(pathArr[pathArr.length - 1], 1);
      return true;
    }

    function renderParagraphs(arr, onChange, onMutate) {
      const wrap = document.createElement('div');
      arr.forEach((txt, idx) => {
        const row = document.createElement('div');
        row.className = 'para-row';

        const ta = document.createElement('textarea');
        ta.value = txt || '';
        ta.placeholder = 'พิมพ์คำอธิบาย...';
        ta.addEventListener('input', e => {
          arr[idx] = e.target.value;
          onChange && onChange();
        });

        const del = document.createElement('button');
        del.type = 'button';
        del.className = 'del-para-btn danger';
        del.textContent = 'ลบ';
        del.addEventListener('click', () => {
          arr.splice(idx, 1);
          onMutate && onMutate();
        });

        row.appendChild(ta);
        row.appendChild(del);
        wrap.appendChild(row);
      });

      const add = document.createElement('button');
      add.type = 'button';
      add.className = 'add-para-btn';
      add.textContent = '➕ เพิ่มย่อหน้า';
      add.addEventListener('click', () => {
        arr.push('');
        onMutate && onMutate();
      });
      wrap.appendChild(add);
      return wrap;
    }

    function renderNode(sectionObj, secIndex, nodeObj, pathArr) {
      const wrap = document.createElement('div');
      wrap.className = 'node-card';

      const level = getNodeLevel(sectionObj, pathArr);
      const nodeNoDisplay = getNodeDisplayNo(sectionObj, pathArr);

      const top = document.createElement('div');
      top.className = 'node-top-row';

      const badge = document.createElement('div');
      badge.className = 'node-no-badge';
      badge.textContent = nodeNoDisplay;

      const title = document.createElement('textarea');
      title.className = 'node-title-textarea';
      title.placeholder = 'พิมพ์ชื่อหัวข้อย่อย…';
      title.value = nodeObj.text || '';
      title.addEventListener('input', e => {
        nodeObj.text = e.target.value;
        syncSectionsHidden();
      });

      const ctr = document.createElement('div');
      ctr.className = 'node-controls';

      const delNode = document.createElement('button');
      delNode.type = 'button';
      delNode.className = 'mini-btn danger';
      delNode.textContent = 'ลบหัวข้อ ' + nodeNoDisplay;
      delNode.addEventListener('click', () => {
        if (!confirm('ยืนยันลบหัวข้อ ' + nodeNoDisplay + ' ?')) return;
        const ok = removeNodeByPath(sectionObj, pathArr);
        if (ok) {
          redrawSections();
        } else {
          alert('ลบหัวข้อไม่สำเร็จ');
        }
      });

      ctr.appendChild(delNode);
      top.appendChild(badge);
      top.appendChild(title);
      top.appendChild(ctr);
      wrap.appendChild(top);

      if (!nodeObj.paragraphs) nodeObj.paragraphs = [];
      if (nodeObj.paragraphs.length) {
        wrap.appendChild(
          renderParagraphs(
            nodeObj.paragraphs,
            () => syncSectionsHidden(),
            () => { redrawSections(); }
          )
        );
      } else {
        const btn = document.createElement('button');
        btn.type = 'button';
        btn.className = 'mini-btn';
        btn.textContent = '➕ เพิ่มย่อหน้า';
        btn.style.marginBottom = '12px';
        btn.addEventListener('click', () => {
          nodeObj.paragraphs.push('');
          redrawSections();
        });
        wrap.appendChild(btn);
      }

      const children = document.createElement('div');
      children.className = 'children-block';
      (nodeObj.children || []).forEach((ch, i) => {
        children.appendChild(
          renderNode(sectionObj, secIndex, ch, [...pathArr, i])
        );
      });
      wrap.appendChild(children);

      if (level < 5) {
        const childrenCount = nodeObj.children?.length || 0;
        const nextChildLabel = getNextChildLabel(sectionObj, pathArr, level, childrenCount);

        const addChild = document.createElement('button');
        addChild.type = 'button';
        addChild.className = 'mini-btn';
        addChild.textContent = nextChildLabel
          ? ('➕ เพิ่มหัวข้อย่อยถัดไป ' + nextChildLabel)
          : '➕ เพิ่มหัวข้อย่อยถัดไป';

        addChild.addEventListener('click', () => {
          if (!nodeObj.children) nodeObj.children = [];
          nodeObj.children.push(makeNode());
          redrawSections();
        });

        wrap.appendChild(addChild);
      }

      return wrap;
    }

    function renderSectionTree(sectionObj, secIndex) {
      const tree = document.createElement('div');
      tree.className = 'tree-wrap';

      (sectionObj.items || []).forEach((node, idx) => {
        tree.appendChild(renderNode(sectionObj, secIndex, node, [idx]));
      });

      const addRoot = document.createElement('button');
      addRoot.type = 'button';
      addRoot.className = 'mini-btn';
      const nextRootNo = sectionObj.title_no + '.' + ((sectionObj.items?.length || 0) + 1);
      addRoot.textContent = '➕ เพิ่มหัวข้อย่อยถัดไป ' + nextRootNo;
      addRoot.addEventListener('click', () => {
        if (!sectionObj.items) sectionObj.items = [];
        sectionObj.items.push(makeNode());
        redrawSections();
      });

      tree.appendChild(addRoot);
      return tree;
    }

    function renderSectionCard(sectionObj, secIndex) {
      const card = document.createElement('div');
      card.className = 'chapter-section-card';

      const head = document.createElement('div');
      head.className = 'chapter-head-row';

      const badge = document.createElement('div');
      badge.className = 'badge-no';
      badge.textContent = sectionObj.title_no;

      const title = document.createElement('input');
      title.type = 'text';
      title.className = 'chapter-title-input';
      title.placeholder = 'ชื่อหัวข้อหลัก เช่น สรุปผลการดำเนินงาน';
      title.value = sectionObj.title || '';
      title.addEventListener('input', e => {
        sectionObj.title = e.target.value;
        syncSectionsHidden();
      });

      const del = document.createElement('button');
      del.type = 'button';
      del.className = 'mini-btn danger';
      del.style.marginLeft = 'auto';
      del.textContent = 'ลบหัวข้อ';
      del.addEventListener('click', () => {
        if (!confirm('ยืนยันลบหัวข้อหลัก ' + sectionObj.title_no + ' ?')) return;
        sectionsState.splice(secIndex, 1);
        redrawSections();
      });

      head.appendChild(badge);
      head.appendChild(title);
      head.appendChild(del);
      card.appendChild(head);

      const overview = document.createElement('div');
      overview.className = 'overview-block';
      const label = document.createElement('div');
      label.className = 'overview-label';
      label.textContent = 'อธิบายหัวข้อนี้ (หากต้องการ)';
      overview.appendChild(label);

      if (!sectionObj.body_paragraphs) sectionObj.body_paragraphs = [];
      overview.appendChild(
        renderParagraphs(
          sectionObj.body_paragraphs,
          () => syncSectionsHidden(),
          () => { redrawSections(); }
        )
      );
      card.appendChild(overview);

      card.appendChild(renderSectionTree(sectionObj, secIndex));
      return card;
    }

    function renumberSections(chapterNo = '5') {
      sectionsState.forEach((sec, i) => {
        sec.title_no = chapterNo + '.' + (i + 1);
      });
    }

    function redrawSections() {
      const cont = qs('sections-container');
      if (!cont) return;
      cont.innerHTML = '';
      if (!sectionsState.length) {
        cont.className = '';
        const btn = qs('btnAddSection');
        if (btn) {
          btn.querySelector('span:last-child').textContent = 'เพิ่มหัวข้อหลัก ' + getNextSectionNumber();
        }
        syncSectionsHidden();
        return;
      }

      renumberSections('5');

      cont.className = 'chapter2-sections-wrapper';
      sectionsState.forEach((s, i) => {
        cont.appendChild(renderSectionCard(s, i));
      });
      syncSectionsHidden();

      const btn = qs('btnAddSection');
      if (btn) {
        btn.querySelector('span:last-child').textContent = 'เพิ่มหัวข้อหลัก ' + getNextSectionNumber();
      }
    }

    /* ================= Init ================= */
    document.addEventListener('DOMContentLoaded', () => {
      // init intro
      introData = introFromTextarea();
      renderIntroParas();
      renderIntroNodes();

      const btnIntroPara = qs('btnAddIntroPara');
      const btnIntroNode = qs('btnAddIntroNode');

      if (btnIntroPara) {
        btnIntroPara.onclick = () => {
          if (!introData.paragraphs) introData.paragraphs = [];
          introData.paragraphs.push('');
          renderIntroParas();
        };
      }
      if (btnIntroNode) {
        btnIntroNode.onclick = () => {
          if (!introData.subnodes) introData.subnodes = [];
          introData.subnodes.push({ title: '', paragraphs: [] });
          renderIntroNodes();
        };
      }

      // init sections จาก DB ถ้ามี
      // init sections จาก DB ถ้ามี
      const pre = getJsonScript('chapter5-data');
      if (pre && Array.isArray(pre) && pre.length) {
        // [แก้ไข] ใช้ข้อมูลจาก DB โดยตรง เพราะโครงสร้าง JSON ถูกต้องแล้วจากการบันทึก
        sectionsState = pre; 
      } else {
        // default 3 หัวข้อใหญ่ (กรณีไม่มีข้อมูลใน DB)
        sectionsState = [
          makeSection('5.1', 'สรุปผลการดำเนินงาน'),
          makeSection('5.2', 'อภิปรายผล'),
          makeSection('5.3', 'ข้อเสนอแนะ'),
        ];
      }
      redrawSections();

      const btnAdd = qs('btnAddSection');
      if (btnAdd) {
        btnAdd.addEventListener('click', () => {
          const no = getNextSectionNumber();
          sectionsState.push(makeSection(no, ''));
          redrawSections();
        });
      }

     const form = qs('chapter5Form');

if (form) {
    form.addEventListener('submit', (event) => {
        // ดึง Textarea ทั้งหมดในฟอร์ม
        const textareas = form.querySelectorAll("textarea");

        textareas.forEach(textarea => {
            // เช็คว่าไม่ใช่ส่วนของเนื้อหา (paras-wrap) และเป็น Class ที่กำหนด
            const isTitleInput = textarea.matches('.node-title-input, .chapter-title-input, .method-title-input');
            const isInsideParas = textarea.closest('.paras-wrap');

            if (isTitleInput && !isInsideParas) {
                const rawText = textarea.value;
                // ทำความสะอาดข้อมูล: ลบ newline -> ยุบช่องว่าง -> ตัดหัวท้าย
                textarea.value = rawText.replace(/\r?\n/g, " ")
                                        .replace(/\s+/g, " ")
                                        .trim();
            }
        });

        // หลังจากจัดการ Text เสร็จค่อย Sync ข้อมูลไปยัง Input ตัวอื่น (ถ้ามี)
        syncIntroHidden();
        syncSectionsHidden();

        // หากเป็นการส่งแบบ AJAX (Fetch/Axios) อย่าลืม event.preventDefault(); ในบรรทัดแรกๆ
    });
}

      // --- เพิ่ม Event Listener ให้กับ Radio Buttons เพื่ออัปเดต UI ทันที ---
      document.querySelectorAll('input[name="deep_format"]').forEach(radio => {
        radio.addEventListener('change', () => {
          redrawSections();
        });
      });
    });