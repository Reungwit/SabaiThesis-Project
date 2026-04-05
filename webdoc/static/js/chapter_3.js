 /* ========================= Utilities ========================= */

    function getCookie(name) { var value = '; ' + document.cookie; var parts = value.split('; ' + name + '='); if (parts.length === 2) return parts.pop().split(';').shift(); return ''; }

    function getCsrfToken() { return getCookie("csrftoken"); }

    const alertBox = (() => {
      const el = () => document.getElementById("alert-box");
      function show(msg, type = "info", timeoutMs = 2200) {
        const box = el();
        if (!box) return;
        box.textContent = msg;
        box.className = "";
        box.classList.add("alert-inline", type, "show");
        if (timeoutMs) {
          setTimeout(() => {
            if (box.textContent === msg) {
              box.textContent = "";
              box.className = "";
            }
          }, timeoutMs);
        }
      }
      return { show };
    })();

    function getJsonScript(id) {
      const el = document.getElementById(id);
      if (!el) return null;
      try { return JSON.parse(el.textContent); } catch (e) { console.error('JSON Script Error:', e); return null; }
    }
    function withPreservedScroll(renderFn) {
      const prevWinX = window.scrollX;
      const prevWinY = window.scrollY;

      renderFn();

      // รอให้ DOM วาดเสร็จก่อนแล้วค่อยเลื่อนกลับ
      requestAnimationFrame(() => {
        window.scrollTo(prevWinX, prevWinY);
      });
    }


    /* === [FIX] ฟังก์ชันสำหรับปรับขนาด textarea อัตโนมัติ === */
    function autoResizeTextarea(el) {
      if (!el) return;
      el.style.height = 'auto'; // รีเซ็ตความสูง
      el.style.height = (el.scrollHeight) + 'px'; // ตั้งค่าความสูงตามเนื้อหา
    }
    // ฟังก์ชันสำหรับเรียกใช้ resize กับทุก textarea ของหัวข้อ
    function resizeAllTitleTextareas() {
      /* === [FIX #1] เพิ่ม .table-caption-input === */
      document.querySelectorAll('.chapter-title-input, .node-title-input, .table-caption-input').forEach(ta => {
        autoResizeTextarea(ta);
      });
    }


const masterFileStore = {}; // [สำคัญ] เก็บ File Object สำหรับอัปโหลดตอน Save เท่านั้น
// const PICTURE_BASE_URL = "/media/"; ใช้เมื่อรูปอยูในโฟลเดอร์ media
// เปลี่ยน PICTURE_BASE_URL ให้ชี้ไปที่ Google Cloud Storage โดยตรง
const PICTURE_BASE_URL = 'https://storage.googleapis.com/myweb_data/';
    /* ========================= Intro Management  ========================= */
    let introData = { paragraphs: [], subnodes: [] };
    
    function getIntroBodyData() {
      const raw = document.getElementById('intro-body-data');
      if (raw) {
        try {
          const d = JSON.parse(raw.textContent || '{}');
          if (d && (Array.isArray(d.paragraphs) || Array.isArray(d.subnodes))) return d;
        } catch (e) {
          console.error("Error parsing intro data:", e);
        }
      }
      return { paragraphs: [], subnodes: [] };
    }

    function syncIntroHidden() {
      const h = document.getElementById('intro_body');
      if (h) h.value = JSON.stringify(introData);
    }

    function refreshIntroButtons() {
      const btn = document.getElementById('btnAddIntroNode');
      if (btn) {
        const next = ' 3.' + ((introData.subnodes?.length || 0) + 1);
        btn.querySelector('span:last-child').textContent = 'หัวข้อย่อยในบทนำ' + next;
      }
    }

    function renderIntroParas() {
      withPreservedScroll(() => {
        const mount = document.getElementById('intro-paras');
        mount.innerHTML = '';

        if (!Array.isArray(introData.paragraphs)) {
          introData.paragraphs = [];
        }

        mount.className = 'paras-wrap';
        mount.appendChild(
          renderParagraphs(
            introData.paragraphs,
            () => syncIntroHidden(),
            () => { renderIntroParas(); }   // refresh เองหลังเพิ่ม/ลบ
          )
        );

        refreshIntroButtons();
        syncIntroHidden();
      });
    }



    function renderIntroNodes() {
      withPreservedScroll(() => {
        const wrap = document.getElementById('intro-nodes');
        wrap.innerHTML = '';

        if (!introData.subnodes || introData.subnodes.length === 0) {
          wrap.className = '';
          refreshIntroButtons();
          return;
        }
        wrap.className = 'chapter-sections-wrapper';

        introData.subnodes.forEach((n, idx) => {
          const card = document.createElement('div');
          card.className = 'chapter-section-card';
          card.style.padding = '12px';

          const head = document.createElement('div');
          head.className = 'chapter-head-row';
          const badge = document.createElement('div');
          badge.className = 'badge-no';
          badge.textContent = '3.' + (idx + 1);

          const title = document.createElement('textarea');
          title.className = 'chapter-title-input';
          title.placeholder = 'หัวข้อย่อยของบทนำ';
          title.value = n.title || '';
          title.rows = 1;
          title.addEventListener('input', e => {
            n.title = e.target.value;
            syncIntroHidden();
          });

          const del = document.createElement('button');
          del.type = 'button';
          del.className = 'mini-btn danger';
          del.textContent = 'ลบ';
          del.addEventListener('click', () => {
            introData.subnodes.splice(idx, 1);
            renderIntroNodes();
            syncIntroHidden();
          });

          head.appendChild(badge);
          head.appendChild(title);
          head.appendChild(del);
          card.appendChild(head);

          if (!n.paragraphs) n.paragraphs = [];
          const paraWrap = document.createElement('div');
          paraWrap.className = "overview-block";
          paraWrap.style.marginTop = '10px';
          paraWrap.appendChild(
            renderParagraphs(
              n.paragraphs,
              () => syncIntroHidden(),
              () => { renderIntroNodes(); syncIntroHidden(); }
            )
          );
          card.appendChild(paraWrap);

          wrap.appendChild(card);
        });

        refreshIntroButtons();
        syncIntroHidden();
        resizeAllTitleTextareas();
      });
    }



    /* ========================= Data Model ========================= */
    function makeNode() {
      return { text: "", paragraphs: [], pictures: [], tables: [], children: [] };
    }
    function makeSection(title_no, title) {
      return { title_no, title, body_paragraphs: [], pictures: [], items: [makeNode()] };
    }
    let sectionsState = [makeSection("3.1", "เนื้อหาหัวข้อหลัก")];

    // เก็บไฟล์รูปสำหรับอัปโหลดต่อ node
    const pendingFiles = {}; // {"secIndex|path.path": File}

    /* === syncHiddenField: (คงเดิม) === */
    function syncHiddenField() {
      const allTables = [];
      function walkNode(node, nodeNo) {
        (node.tables || []).forEach(tb => {
          allTables.push({
            table_no: tb.table_no || "",
            caption: tb.caption || "",
            headers: Array.isArray(tb.headers) ? tb.headers : [],
            rows: Array.isArray(tb.rows) ? tb.rows : [],
            row_types: Array.isArray(tb.row_types) ? tb.row_types : [],
            table_type: tb.table_type || "default",
            notes: Array.isArray(tb.notes) ? tb.notes : [],
            anchor_no: nodeNo,
          });
        });
        (node.children || []).forEach((ch, i) => walkNode(ch, `${nodeNo}.${i + 1}`));
      }
      (sectionsState || []).forEach(sec => {
        (sec.items || []).forEach((node, i) => walkNode(node, `${sec.title_no}.${i + 1}`));
      });

      document.getElementById("sections_json").value = JSON.stringify(sectionsState);
      document.getElementById("tables_json").value = JSON.stringify(allTables);
    }
    function fileKey(secIndex, pathArr) {
      if (!pathArr || pathArr.length === 0) return secIndex + "|";
      return secIndex + "|" + pathArr.join(".");
    }

    /* ========================= Helpers ========================= */
    function getNodeByPath(sectionObj, pathArr) {
      if (pathArr.length === 0) return null;
      let cur = sectionObj.items[pathArr[0]];
      for (let i = 1; i < pathArr.length; i++) cur = cur.children[pathArr[i]];
      return cur;
    }
    function getParentAndIndex(sectionObj, pathArr) {
      if (!pathArr.length) return null;
      if (pathArr.length === 1) return { listRef: sectionObj.items, idx: pathArr[0] };
      let parent = sectionObj.items[pathArr[0]];
      for (let i = 1; i < pathArr.length - 1; i++) parent = parent.children[pathArr[i]];
      return { listRef: parent.children, idx: pathArr[pathArr.length - 1] };
    }
    function buildNodeNumber(sectionNo, pathArr) {
      if (!pathArr || pathArr.length === 0) return sectionNo;
      const suffix = pathArr.map(i => (i + 1)).join(".");
      return sectionNo + "." + suffix;
    }

    // ========================= Map Level + อักษรไทย ก-ฮ =========================
    const THAI_LETTERS = ['ก','ข','ค','ง','จ','ฉ','ช','ซ','ฌ','ญ','ฎ','ฏ','ฐ','ฑ','ฒ','ณ','ด','ต','ถ','ท','ธ','น','บ','ป','ผ','ฝ','พ','ฟ','ภ','ม','ย','ร','ล','ว','ศ','ษ','ส','ห','ฬ','อ','ฮ'];

    function indexToThai(idx) {
      return THAI_LETTERS[idx] || '?';
    }

    // level:
    // 2.x           → level 1 (หัวข้อหลักของบท เช่น 3.1)
    // 2.x.x         → level 2 (หัวข้อย่อยระดับแรก เช่น 3.1.1)
    // 2.x.x.x       → level 3
    // 2.x.x.x.x     → level 4
    // 2.x.x.x.x.x   → level 5 (เริ่มใช้ ก ข ค ... )
    function getNodeLevel(sectionObj, pathArr) {
      const baseSegs = String(sectionObj.title_no || '').split('.').length || 1;
      const depthSegs = baseSegs + (pathArr?.length || 0);
      // 2 segment (3.1) → level 1, 3 segment (3.1.1) → level 2, ...
      return depthSegs - 1;
    }

    // หมายเลขที่ "แสดงผล" บน badge
    function getNodeDisplayNo(sectionObj, pathArr) {
      const level = getNodeLevel(sectionObj, pathArr);
      const numeric = buildNodeNumber(sectionObj.title_no, pathArr);

      if (level < 4) {
        return numeric;
      }

      // ตั้งแต่ level 4 ขึ้นไป (ตัวเลข 5 ชุด เช่น 3.1.1.1.1)
      const formatEl = document.querySelector('input[name="deep_format"]:checked');
      const format = formatEl ? formatEl.value : 'numbered';
      const lastIdx = pathArr[pathArr.length - 1] || 0;

      if (format === 'dash') return '-';
      if (format === 'thai_alpha') {
        if (level === 4) return numeric;
        return indexToThai(lastIdx) + ")";
      }
      
      // Numbered: x. หรือ x.y
      const startDeepIndex = 2; // baseSegs=2 -> pathArr[2] คือจุดเริ่มระดับ 5
      const deepSegments = pathArr.slice(startDeepIndex);
      if (deepSegments.length === 1) {
        return (deepSegments[0] + 1) + ".";
      } else if (deepSegments.length === 2) {
        return (deepSegments[0] + 1) + "." + (deepSegments[1] + 1);
      }
      return (lastIdx + 1) + ".";
    }

    // label ที่ใช้แสดงบนปุ่ม "เพิ่มหัวข้อย่อย"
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


    // 💡 ฟังก์ชันสำหรับรันเลขที่ปุ่มเพิ่มหัวข้อใหญ่
    function refreshAddSectionButton() {
      const btn = document.getElementById('btnAddSection');
      if (btn) {
        const nextNo = getNextSectionNumber();
        btn.querySelector('span:last-child').textContent = 'เพิ่มหัวข้อ (' + nextNo + ')';
      }
    }

    function getNextSectionNumber() {
      if (sectionsState.length === 0) return "3.1";
      const last = sectionsState[sectionsState.length - 1].title_no || "3.1";
      const parts = last.split(".");
      if (parts.length === 2) {
        const chap = parts[0];
        const idx = parseInt(parts[1], 10) || 1;
        return chap + "." + (sectionsState.length + 1);
      }
      return "3." + (sectionsState.length + 1);
    }

    /* ===== Picture numbering  ===== */
    function parseSeqFromPicNo(pic_no) {
      if (!pic_no || typeof pic_no !== "string") return 0;
      const m = String(pic_no).match(/^(\d+)-(\d+)$/);
      return m ? parseInt(m[2], 10) : 0;
    }
    function normalizePicNo(anyPicNo) {
      if (!anyPicNo) return anyPicNo;
      const m = String(anyPicNo).match(/^(\d+)(?:\.\d+)*-(\d+)$/);
      return m ? `${m[1]}-${m[2]}` : anyPicNo;
    }
    function collectChapterPicSeqs(chapterNo) {
      const seqs = new Set();
      function scan(arr) {
        (arr || []).forEach(p => {
          const pn = normalizePicNo(p && p.pic_no);
          if (pn && String(pn).startsWith(chapterNo + "-")) {
            const n = parseSeqFromPicNo(pn);
            if (n > 0) seqs.add(n);
          }
        });
      }
      function walk(node) {
        if (!node) return;
        scan(node.pictures);
        (node.children || []).forEach(walk);
      }
      (sectionsState || []).forEach(sec => {
        scan(sec.pictures);
        (sec.items || []).forEach(walk);
      });
      return seqs;
    }
    function computeFirstFreePicNoForChapter(chapterNo) {
      const seqs = collectChapterPicSeqs(chapterNo);
      let i = 1; while (seqs.has(i)) i += 1;
      return `${chapterNo}-${i}`;
    }

    /* ===== รีเซ็ตลำดับรูปทั้งบทที่ 3 ===== */
function renumberChapter3Pictures(chapterNo = "3") {
  let seq = 1;

  sectionsState.forEach(sec => {
    // รูปที่ผูกกับ "หัวข้อหลัก" (ถ้าคุณเคยใช้ sec.pictures)
    if (Array.isArray(sec.pictures)) {
      sec.pictures.forEach(p => {
        p.pic_no = `${chapterNo}-${seq}`;
        seq += 1;
      });
    }

    // รูปใน node + children ทั้งหมด
    (sec.items || []).forEach(function walk(node) {
      if (Array.isArray(node.pictures)) {
        node.pictures.forEach(p => {
          p.pic_no = `${chapterNo}-${seq}`;
          seq += 1;
        });
      }
      (node.children || []).forEach(walk);
    });
  });

  syncHiddenField();
  redrawSections();
  alertBox.show(`รีเซ็ตลำดับรูปบทที่ ${chapterNo} เรียบร้อยแล้ว`, "success");
}
    /* ===== Table numbering  ===== */
    function parseSeqFromTableNo(table_no) {
      if (!table_no || typeof table_no !== "string") return 0;
      const m = String(table_no).match(/^(\d+)-(\d+)$/);
      return m ? parseInt(m[2], 10) : 0;
    }
    function normalizeTableNo(anyTableNo) {
      if (!anyTableNo) return anyTableNo;
      const m = String(anyTableNo).match(/^(\d+)(?:\.\d+)*-(\d+)$/);
      return m ? `${m[1]}-${m[2]}` : anyTableNo;
    }
    function collectChapterTableSeqs(chapterNo) {
      const seqs = new Set();
      function scanTables(arr) {
        (arr || []).forEach(t => {
          const tn = normalizeTableNo(t && t.table_no);
          if (tn && String(tn).startsWith(chapterNo + "-")) {
            const n = parseSeqFromTableNo(tn);
            if (n > 0) seqs.add(n);
          }
        });
      }
      function walk(node) {
        if (!node) return;
        scanTables(node.tables);
        (node.children || []).forEach(walk);
      }
      (sectionsState || []).forEach(sec => {
        (sec.items || []).forEach(walk);
      });
      return seqs;
    }
    function computeFirstFreeTableNoForChapter(chapterNo) {
      const seqs = collectChapterTableSeqs(chapterNo);
      let i = 1; while (seqs.has(i)) i += 1;
      return `${chapterNo}-${i}`;
    }

    /* ===== รีเซ็ตลำดับตารางทั้งบทที่ 3 ===== */
function renumberChapter3Tables(chapterNo = "3") {
  let seq = 1;

  sectionsState.forEach(sec => {
    (sec.items || []).forEach(function walk(node) {
      if (Array.isArray(node.tables)) {
        node.tables.forEach(tb => {
          tb.table_no = `${chapterNo}-${seq}`;
          seq += 1;
        });
      }
      (node.children || []).forEach(walk);
    });
  });

  syncHiddenField();
  redrawSections();
  alertBox.show(`รีเซ็ตลำดับตารางบทที่ ${chapterNo} เรียบร้อยแล้ว`, "success");
}
    /* ========================= Paragraph Editor (ปรับปรุงให้รองรับปุ่มใหญ่/เล็ก) ========================= */
    // **หมายเหตุ:** ฟังก์ชันนี้จะถูกใช้ทั้งใน Intro และ Body/Node
    function renderParagraphs(arr, onChangeContent, onAddOrRemove, isBody = false) {
      const wrap = document.createElement("div");
      wrap.className = "paras-wrap";

      if (arr.length > 0) {
        arr.forEach((txt, idx) => {
          const row = document.createElement("div");
          row.className = "para-row";
          const ta = document.createElement("textarea");
          ta.classList.add("clean-textarea");
          ta.value = txt || "";
          ta.placeholder = "พิมพ์คำอธิบาย";
          ta.addEventListener("input", (e) => {
            arr[idx] = e.target.value;
            if (onChangeContent) onChangeContent();
          });
          const del = document.createElement("button");
          del.type = "button";
          del.className = "mini-btn danger";
          del.textContent = "ลบย่อหน้า";
          del.addEventListener("click", () => {
            arr.splice(idx, 1);
            if (onAddOrRemove) onAddOrRemove();
          });
          row.appendChild(ta);
          row.appendChild(del);
          wrap.appendChild(row);

        });
        // ปุ่มเพิ่มย่อหน้าเล็กๆ จะถูกเรนเดอร์ผ่านปุ่มใน controls/node-top-row
        // จึงไม่จำเป็นต้องมีปุ่ม 'เพิ่มย่อหน้า' ซ้ำอีกตรงนี้
      }


      const addBtn = document.createElement("button");
      addBtn.type = "button";
      addBtn.className = "mini-btn";
      addBtn.textContent = "➕ เพิ่มย่อหน้า";

      addBtn.style.textAlign = 'center';


      addBtn.addEventListener("click", () => {
        arr.push("");
        if (onAddOrRemove) onAddOrRemove();
      });

      // 💡 ในการแก้ไขนี้ เราจะกำหนดให้ปุ่ม 'เพิ่มย่อหน้า' ขนาดใหญ่อยู่ **เสมอ**
      // เพื่อให้คุณสามารถเพิ่มย่อหน้าใหม่ได้ทันที (ตามลักษณะของปุ่มใหญ่ในบท 2)
      wrap.appendChild(addBtn);

      return wrap;
    }


    function postAction(action, extra = {}, fileToUpload = null) {
      const url = window.location.href;
      const fd = new FormData();
      fd.append("action", action);
      Object.entries(extra).forEach(([k, v]) => fd.append(k, v));
      if (fileToUpload) fd.append("pic_file", fileToUpload);

      return fetch(url, {
        method: "POST",
        headers: { "X-CSRFToken": getCsrfToken() },
        body: fd
      }).then(async (res) => {
        const ct = res.headers.get("Content-Type") || "";
        if (!res.ok) throw new Error(await res.text());
        if (ct.includes("application/json")) return res.json();
        return res.text();
      });
    }

    /* ========================= [CHANGE #1] ฟังก์ชันอธิบายใต้รูป (ยกมาจากบท 2) ========================= */
    function renderImageCaptions(pic, onChange, onMutate) {
      if (!pic.captions) pic.captions = [];
      const box = document.createElement('div');
      const list = document.createElement('div');

      // (แก้จาก ch3) ถ้ามี captions ให้แสดง textarea
      pic.captions.forEach((cap, i) => {
        const row = document.createElement('div'); row.className = 'para-row';
        const ta = document.createElement('textarea');
        ta.value = cap || '';
        ta.placeholder = 'พิมพ์คำอธิบายใต้รูปได้เลย(ไม่ต้องพิมพ์ จากรูปที่)...';
        ta.addEventListener('input', e => { pic.captions[i] = e.target.value; onChange && onChange(); });
        row.appendChild(ta);
        list.appendChild(row);
      });

      const add = document.createElement('button');
      add.type = 'button';
      // (แก้จาก ch3) ใช้คลาส 'add-para-btn' จาก CSS บท 2 (ถ้ามี) หรือใช้ 'mini-btn'
      add.className = 'mini-btn';
      add.textContent = '➕ เพิ่มคำอธิบายรูป';
      add.addEventListener('click', () => { pic.captions.push(''); onMutate && onMutate(); });

      const delLast = document.createElement('button');
      delLast.type = 'button';
      // (แก้จาก ch3) ใช้คลาส 'del-para-btn danger' หรือ 'mini-btn danger'
      delLast.className = 'mini-btn danger';
      delLast.textContent = 'ลบย่อหน้าล่าสุด';
      delLast.addEventListener('click', () => {
        // (แก้จาก ch3) ลบได้จนหมด (เหมือนบท 2)
        if (pic.captions.length > 0) {
          pic.captions.pop();
          onMutate && onMutate();
        }
      });

      box.appendChild(list);
      box.appendChild(add);
      // (แก้จาก ch3) เพิ่มระยะห่างระหว่างปุ่ม
      add.style.marginRight = '6px';
      box.appendChild(delLast);
      return box;
    }



   /* ========================= Picture box (per node) - ระบบ Batch Upload ========================= */
function renderPicturesBox(sectionObj, secIndex, pathArr, externalPreviewBox) {
  const picsBox = document.createElement("div");
  picsBox.className = "pics-box";

  const targetNode = getNodeByPath(sectionObj, pathArr);
  if (!targetNode.pictures) targetNode.pictures = [];

  const nodeNo = buildNodeNumber(sectionObj.title_no, pathArr);
  const keyForThisNode = fileKey(secIndex, pathArr);
  const chapterNo = String(sectionObj.title_no).split(".")[0] || "3";

  // --- [ฟังก์ชันหัวใจสำคัญ] วาดรูปออกไปที่พื้นที่หน้าจอหลัก ---
  function updateExternalPreview() {
    if (!externalPreviewBox) return;
    externalPreviewBox.innerHTML = ""; // ล้างค่าเก่า
    const arr = targetNode.pictures || [];
    
    if (arr.length === 0) {
      externalPreviewBox.style.display = "none";
      return;
    }
    
    externalPreviewBox.style.display = "flex";
    arr.forEach(p => {
      const wrap = document.createElement("div");
      wrap.style.cssText = "width: 120px; text-align: center; font-size: 12px; color: #444; border: 1px solid #ddd; padding: 5px; border-radius: 4px; ";

      const img = document.createElement("img");
      img.style.cssText = "width: 100%; height: 90px; object-fit: cover; border-radius: 2px; margin-bottom: 5px;";
      
      // ตรรกะดึงรูปภาพ (รูปใหม่ใช้ Blob URL / รูปเก่าใช้ Cloud Path)
      if (p.pic_url) {
        img.src = p.pic_url;
      } else if (p.pic_path) {
        img.src = p.pic_path.startsWith('http') ? p.pic_path : PICTURE_BASE_URL + p.pic_path;
      } else {
        img.src = ""; // กรณีไม่มีรูป
      }

      const label = document.createElement("div");
      label.style.fontWeight = "bold";
      label.textContent = `ภาพที่ ${normalizePicNo(p.pic_no)}`;
      
      wrap.appendChild(img);
      wrap.appendChild(label);
      externalPreviewBox.appendChild(wrap);
    });
  }

  // --- ส่วนหัวและส่วนเพิ่มรูป (คงเดิม) ---
  const head = document.createElement("div");
  head.className = "pics-head";
  head.textContent = `จัดการรูปภาพของหัวข้อ ${nodeNo}`;
  picsBox.appendChild(head);

  const addRow = document.createElement("div");
  addRow.className = "pics-add-row";

  const captionInput = document.createElement("input");
  captionInput.type = "text";
  captionInput.className = "pic-caption-input";
  captionInput.placeholder = "ชื่อรูปภาพ เช่น แผนผังแสดงการทำงาน";

  const pendingLabel = document.createElement("div");
  pendingLabel.className = "pending-label";
  pendingLabel.style.fontSize = "12px";
  pendingLabel.style.color = "#6b7280";

  const previewWrapper = document.createElement("div");
  previewWrapper.className = "pic-preview-wrapper";
  previewWrapper.style.marginTop = "8px";

  const previewImg = document.createElement("img");
  previewImg.className = "pic-preview-img";
  previewImg.style.cssText = "display: none; width: 128px; height: 128px; object-fit: cover; border: 1px solid #e5e7eb; border-radius: 4px;";
  previewWrapper.appendChild(previewImg);

  const fileInput = document.createElement("input");
  fileInput.type = "file";
  fileInput.accept = "image/*";
  fileInput.style.display = "none";

  const pickBtn = document.createElement("button");
  pickBtn.type = "button";
  pickBtn.className = "mini-btn";
  pickBtn.textContent = "เลือกรูป…";
  pickBtn.addEventListener("click", () => fileInput.click());

  const addBtn = document.createElement("button");
  addBtn.type = "button";
  addBtn.className = "mini-btn primary";
  addBtn.textContent = "เพิ่มรูป";

  fileInput.addEventListener("change", () => {
    if (fileInput.files && fileInput.files.length > 0) {
      const f = fileInput.files[0];
      pendingFiles[keyForThisNode] = f;
      pendingLabel.textContent = "ไฟล์ที่เลือก: " + f.name;
      const reader = new FileReader();
      reader.onload = (e) => {
        previewImg.src = e.target.result;
        previewImg.style.display = "block";
      };
      reader.readAsDataURL(f);
    }
  });

  addBtn.addEventListener("click", async () => {
    const picName = (captionInput.value || "").trim();
    const f = pendingFiles[keyForThisNode];
    if (!picName || !f) { alertBox.show("กรุณากรอกชื่อและเลือกรูปภาพ", "warning"); return; }

    try {
      alertBox.show("กำลังเตรียมรูปภาพ...", "info", 0);
      const res = await postAction("add_picture", { node_no: nodeNo }, f);
      if (res.status === "ok") {
        const nextPicNo = computeFirstFreePicNoForChapter(chapterNo);
        masterFileStore[f.name] = f; 
        const pushed = {
          pic_no: nextPicNo,
          pic_name: picName,
          temp_filename: f.name,
          pic_url: URL.createObjectURL(f),
          captions: []
        };
        targetNode.pictures.push(pushed);
        
        // ล้างฟอร์ม
        captionInput.value = "";
        previewImg.style.display = "none";
        fileInput.value = "";
        pendingLabel.textContent = "";
        delete pendingFiles[keyForThisNode];

        renderPicturesList(); // วาดรายการในกล่อง และจะเรียก updateExternalPreview อัตโนมัติ
        syncHiddenField();
        alertBox.show("เพิ่มรูปเรียบร้อย (รอการบันทึกใหญ่)", "success");
      }
    } catch (err) {
      alertBox.show("เกิดข้อผิดพลาด: " + err.message, "error");
    }
  });

  addRow.appendChild(captionInput);
  addRow.appendChild(pickBtn);
  addRow.appendChild(addBtn);
  addRow.appendChild(pendingLabel);
  addRow.appendChild(previewWrapper);
  addRow.appendChild(fileInput);
  picsBox.appendChild(addRow);

  const list = document.createElement("div");
  list.className = "pic-list";

  function renderPicturesList() {
    list.innerHTML = "";
    const arr = targetNode.pictures || [];

    // --- [สำคัญมาก] เรียกวาดรูปภาพออกไปด้านนอกทุกครั้งที่มีการเรียกฟังก์ชันนี้ ---
    updateExternalPreview(); 

    if (arr.length === 0) {
      const empty = document.createElement("div");
      empty.style.padding = "10px";
      empty.style.color = "#999";
      empty.textContent = "ยังไม่มีรูปในหัวข้อนี้";
      list.appendChild(empty);
      return;
    }

    arr.sort((a, b) => {
      const an = parseSeqFromPicNo(normalizePicNo(a.pic_no));
      const bn = parseSeqFromPicNo(normalizePicNo(b.pic_no));
      return an - bn;
    });

    arr.forEach((p, idx) => {
      const shownNo = normalizePicNo(p.pic_no);
      const item = document.createElement("div");
      item.className = "pic-item";
      item.style.cssText = "border: 1px solid #eee; padding: 10px; margin-bottom: 8px; border-radius: 8px;";

      const thumb = document.createElement("img");
      thumb.style.cssText = "width: 100px; height: 100px; object-fit: cover; border-radius: 4px; margin-right: 12px;";

      if (p.pic_url) {
        thumb.src = p.pic_url;
      } else if (p.pic_path) {
        thumb.src = p.pic_path.startsWith('http') ? p.pic_path : PICTURE_BASE_URL + p.pic_path;
      }

      const main = document.createElement("div");
      main.innerHTML = `<strong>ภาพที่ ${shownNo}</strong> : ${p.pic_name}`;

      const topRow = document.createElement("div");
      topRow.style.display = "flex";
      topRow.appendChild(thumb);
      topRow.appendChild(main);

      const captionEditor = renderImageCaptions(p, () => syncHiddenField(), () => { renderPicturesList(); syncHiddenField(); });

      // ========================================================
      // 🟢 1. แทรกโค้ดปุ่มควบคุมการเลื่อนขึ้น-ลง ตรงนี้
      // ========================================================
      const moveControls = document.createElement("div");
      moveControls.style.cssText = "display: flex; gap: 8px; margin-top: 10px;";

      const btnUp = document.createElement("button");
      btnUp.type = "button";
      btnUp.className = "mini-btn";
      btnUp.innerHTML = "⬆ เลื่อนรูปขึ้น";
      btnUp.disabled = idx === 0; 
      btnUp.onclick = () => {
          const temp = arr[idx];
          arr[idx] = arr[idx - 1];
          arr[idx - 1] = temp;
          
          const tempNo = arr[idx].pic_no;
          arr[idx].pic_no = arr[idx - 1].pic_no;
          arr[idx - 1].pic_no = tempNo;

          renderPicturesList();
          syncHiddenField();
      };

      const btnDown = document.createElement("button");
      btnDown.type = "button";
      btnDown.className = "mini-btn";
      btnDown.innerHTML = "⬇ เลื่อนรูปลง";
      btnDown.disabled = idx === arr.length - 1; 
      btnDown.onclick = () => {
          const temp = arr[idx];
          arr[idx] = arr[idx + 1];
          arr[idx + 1] = temp;
          
          const tempNo = arr[idx].pic_no;
          arr[idx].pic_no = arr[idx + 1].pic_no;
          arr[idx + 1].pic_no = tempNo;

          renderPicturesList();
          syncHiddenField();
      };

      moveControls.appendChild(btnUp);
      moveControls.appendChild(btnDown);
      // ========================================================

      const del = document.createElement("button");
      del.type = "button";
      del.className = "mini-btn danger";
      del.textContent = "ลบรูป";
      del.style.marginTop = "8px";
      del.addEventListener("click", () => {
        if (!confirm("ยืนยันลบรูปหมายเลข " + shownNo + " ?")) return;
        if (p.temp_filename) delete masterFileStore[p.temp_filename];
        targetNode.pictures.splice(idx, 1);
        renderPicturesList();
        syncHiddenField();
      });

      item.appendChild(topRow);
      item.appendChild(captionEditor);
      item.appendChild(moveControls);
      item.appendChild(del);
      list.appendChild(item);
    });
  }

  // เรียกวาดรายการเริ่มต้นทันทีเมื่อฟังก์ชันถูกสร้าง (ทำให้รูปแสดงตอนโหลดหน้า)
  renderPicturesList(); 
  picsBox.appendChild(list);
  return picsBox;
}



    /* ========================= Table builder & editor (คงเดิม) ========================= */
    /* === createEmptyTable (คงเดิม) === */
    function createEmptyTable(tableNo, caption, rows, cols, type = "default") {
      const presets = {
        default: (c) => Array.from({ length: c }, (_, i) => `หัว ${i + 1}`),
        checklist: () => ["ลำดับ", "ฟังก์ชันการทำงาน", "ผ่าน", "ไม่ผ่าน"],
        evaluation: () => ["ลำดับ", "รายการประเมิน", "ค่าเฉลี่ย", "ส่วนเบี่ยงเบนมาตรฐาน", "ระดับคุณภาพ"],
        accuracy: () => ["ลำดับ", "รายละเอียด", "จำนวนครั้งที่ทดสอบ", "เป็นไปตามเงื่อนไข", "ความแม่นยำ (%)"]
      };
      const headers = (presets[type] || presets.default)(cols);
      const dataRows = Array.from({ length: rows }).map(() => Array.from({ length: headers.length }).map(() => ""));
      const rowTypes = Array.from({ length: rows }).fill("normal");
      return { table_no: tableNo, caption: caption || "", headers, rows: dataRows, row_types: rowTypes, notes: [], table_type: type };
    }

    /* === renderTableBuilder (คงเดิม) === */
    function renderTableBuilder(sectionObj, pathArr, nodeObj) {
      const nodeNo = buildNodeNumber(sectionObj.title_no, pathArr);
      const box = document.createElement("div");
      box.className = "table-builder";

      box.innerHTML = `
    <div class="tb-head">สร้างตารางสำหรับหัวข้อ ${nodeNo}</div>
    <div class="tb-form">
      <div class="tb-row">
        <label>คำอธิบาย/หัวตาราง</label>
        <input type="text" class="tb-input" data-field="caption" placeholder="เช่น ตารางสรุปผลการทดสอบ">
      </div>
      <div class="tb-row">
        <label>รูปแบบตาราง</label>
        <select class="tb-input" data-field="type">
          <option value="default">ทั่วไป</option>
          <option value="checklist">ผ่าน/ไม่ผ่าน</option>
          <option value="evaluation">ประเมินค่าเฉลี่ย</option>
          <option value="accuracy">ทดสอบระบบ (%)</option>
        </select>
      </div>
      <div class="tb-row tb-grid">
        <div>
          <label>จำนวนแถว</label>
          <input type="number" min="1" value="2" class="tb-input" data-field="rows">
        </div>
        <div>
          <label>จำนวนคอลัมน์ (ใช้กับ “ทั่วไป”)</label>
          <input type="number" min="1" value="3" class="tb-input" data-field="cols">
        </div>
      </div>
      <div class="tb-actions">
        <button type="button" class="mini-btn primary" data-act="create">สร้างตาราง</button>
      </div>
    </div>
  `;

      box.addEventListener("click", (e) => {
        const btn = e.target.closest("[data-act=create]");
        if (!btn) return;

        const chapterNo = String(sectionObj.title_no).split(".")[0] || "3";
        const nextTableNo = computeFirstFreeTableNoForChapter(chapterNo);

        const type = box.querySelector('[data-field="type"]').value;
        let rows = parseInt(box.querySelector('[data-field="rows"]').value || "2", 10);
        let cols = parseInt(box.querySelector('[data-field="cols"]').value || "3", 10);
        rows = Math.max(1, rows); cols = Math.max(1, cols);

        if (!Array.isArray(nodeObj.tables)) nodeObj.tables = [];
        nodeObj.tables.push(createEmptyTable(nextTableNo, box.querySelector('[data-field="caption"]').value.trim(), rows, cols, type));
        redrawSections();
        alertBox.show(`สร้างตารางที่ ${nextTableNo} สำเร็จ`, "success");
        syncHiddenField();
      });
      return box;
    }

    /* === (คงเดิม) renderSingleNodeTable === */
    function renderSingleNodeTable(t, nodeObj, reRenderFn, tableIdx) {
      const wrap = document.createElement("div");
      wrap.className = "table-card";

      let sel = { r: 0, c: 0 };

      const head = document.createElement("div");
      head.className = "table-head";

      /* === [FIX #3] เปลี่ยน HTML string ของ .table-title === */
      const tableTitle = document.createElement('div');
      tableTitle.className = 'table-title';

      const badge = document.createElement('span');
      badge.className = 'badge-no';
      badge.textContent = `ตารางที่ ${t.table_no || '?-?'}`;

      const captionTextarea = document.createElement('textarea');
      captionTextarea.className = 'node-title-textarea';
      captionTextarea.placeholder = 'คำอธิบาย/หัวตาราง';
      captionTextarea.rows = 1;
      captionTextarea.textContent = t.caption || ''; // ใช้ textContent สำหรับ textarea

      const typeSelect = document.createElement('select');
      typeSelect.className = 'table-type';
      typeSelect.innerHTML = `
    <option value="default" ${t.table_type === 'default' ? 'selected' : ''}>ทั่วไป</option>
    <option value="checklist" ${t.table_type === 'checklist' ? 'selected' : ''}>ผ่าน/ไม่ผ่าน</option>
    <option value="evaluation" ${t.table_type === 'evaluation' ? 'selected' : ''}>ประเมินค่าเฉลี่ย</option>
    <option value="accuracy" ${t.table_type === 'accuracy' ? 'selected' : ''}>ทดสอบระบบ (%)</option>
  `;

      tableTitle.appendChild(badge);
      tableTitle.appendChild(captionTextarea);
      tableTitle.appendChild(typeSelect);

  const tableActions = document.createElement('div');
  tableActions.className = 'table-actions';
  tableActions.innerHTML = `
    <button type="button" class="mini-btn" data-act="move-up" ${tableIdx === 0 ? 'disabled' : ''}>⬆ เลื่อนตารางขึ้น</button>
    <button type="button" class="mini-btn" data-act="move-down" ${tableIdx === (nodeObj.tables.length - 1) ? 'disabled' : ''}>⬇ เลื่อนตารางลง</button>
    <button type="button" class="mini-btn" data-act="ins-row-above">↑ แถวบน</button>
    <button type="button" class="mini-btn" data-act="ins-row-below">↓ แถวล่าง</button>
    <button type="button" class="mini-btn" data-act="ins-col-left">← คอลัมน์ซ้าย</button>
    <button type="button" class="mini-btn" data-act="ins-col-right">→ คอลัมน์ขวา</button>
    <button type="button" class="mini-btn" data-act="add-section-row">เพิ่มแถวยาว</button>
    <button type="button" class="mini-btn" data-act="del-row">ลบแถว</button>
    <button type="button" class="mini-btn" data-act="del-col">ลบคอลัมน์</button>
    <button type="button" class="mini-btn danger" data-act="del-table">ลบตารางนี้</button>
  `;

      head.appendChild(tableTitle);
      head.appendChild(tableActions);
      /* === [END FIX] === */

      wrap.appendChild(head);

      const tbl = document.createElement("table");
      tbl.className = "ui-table";
      const thead = document.createElement("thead");
      const trh = document.createElement("tr");

      t.headers = Array.isArray(t.headers) ? t.headers : [];
      t.rows = Array.isArray(t.rows) ? t.rows : [];
      t.row_types = Array.isArray(t.row_types) ? t.row_types : t.rows.map(() => "normal");

      t.headers.forEach((h, cidx) => {
        const th = document.createElement("th");
        const inp = document.createElement("input");
        inp.type = "text"; inp.value = h || "";
        inp.addEventListener("input", (e) => { t.headers[cidx] = e.target.value; syncHiddenField(); });
        inp.addEventListener("focus", () => { sel.c = cidx; sel.r = 0; });
        th.appendChild(inp); trh.appendChild(th);
      });
      thead.appendChild(trh); tbl.appendChild(thead);

      const tbody = document.createElement("tbody");
      (t.rows || []).forEach((row, r) => {
        const tr = document.createElement("tr");
        const isSection = t.row_types[r] === "section";

        if (isSection) {
          const td = document.createElement("td");
          td.colSpan = t.headers.length;
          td.className = "section-row";
          const inp = document.createElement("input");
          inp.type = "text"; inp.value = (row && row[0]) || "";
          inp.placeholder = "หัวข้อส่วน / กลุ่มเนื้อหา (เช่น ด้านคุณสมบัติของตัวอุปกรณ์)";
          inp.addEventListener("input", (e) => { t.rows[r] = [e.target.value]; syncHiddenField(); });
          inp.addEventListener("focus", () => { sel.r = r; sel.c = 0; });
          td.appendChild(inp); tr.appendChild(td);
        } else {
          const ensureCols = t.headers.length;
          if (!Array.isArray(row)) row = [];
          while (row.length < ensureCols) row.push("");
          while (row.length > ensureCols) row.pop();
          row.forEach((cell, c) => {
            const td = document.createElement("td");
            const inp = document.createElement("input");
            inp.type = "text"; inp.value = cell || "";
            inp.addEventListener("input", (e) => { t.rows[r][c] = e.target.value; syncHiddenField(); });
            inp.addEventListener("focus", () => { sel.r = r; sel.c = c; });
            td.appendChild(inp); tr.appendChild(td);
          });
        }
        tbody.appendChild(tr);
      });
      tbl.appendChild(tbody);
      wrap.appendChild(tbl);

      // --- "คำอธิบายตาราง" (สร้างเมื่อผู้ใช้กดปุ่มเท่านั้น) ---
      if (!Array.isArray(t.notes)) {
        t.notes = (t.note && typeof t.note === 'string') ? [t.note] : [];
        delete t.note;
      }

      const notesWrap = document.createElement("div");
      notesWrap.className = "table-notes-wrap";

      function renderNotesInner() {
        notesWrap.innerHTML = "";

        // ถ้ายังไม่มี notes เลย → แสดงแค่ปุ่มเพิ่มคำอธิบายตาราง
        if (!t.notes || t.notes.length === 0) {
          const addNoteBtn = document.createElement("button");
          addNoteBtn.type = "button";
          addNoteBtn.className = "mini-btn";
          addNoteBtn.textContent = "➕ เพิ่มคำอธิบายตาราง";
          addNoteBtn.addEventListener("click", () => {
            t.notes = [""];
            reRenderFn();
            syncHiddenField();
          });
          notesWrap.appendChild(addNoteBtn);
          return;
        }

        // ถ้ามี notes แล้วค่อยแสดง label + textarea ย่อหน้า
        const noteLabel = document.createElement("div");
        noteLabel.className = "note-label";
        noteLabel.textContent = "คำอธิบายตาราง(ไม่ต้องพิมพ์จากตารางที่)";
        notesWrap.appendChild(noteLabel);

        notesWrap.appendChild(
          renderParagraphs(
            t.notes,
            () => { syncHiddenField(); },
            () => { reRenderFn(); }
          )
        );
      }

      renderNotesInner();
      wrap.appendChild(notesWrap);
     

      // (คงเดิม) Event Listeners สำหรับ Caption และ Type
      const capInp = head.querySelector(".node-title-textarea");
      capInp.addEventListener("input", (e) => { t.caption = e.target.value; syncHiddenField(); });

      const typeSel = head.querySelector(".table-type");
      typeSel.addEventListener("change", (e) => {
        const newType = e.target.value;
        t.table_type = newType;
        // (คงเดิม) เรียก createEmptyTable ที่ใช้ table_no
        const tmp = createEmptyTable(t.table_no || "3-x", t.caption || "", 1, t.headers.length || 3, newType);
        t.headers = tmp.headers.slice();
        const needCols = t.headers.length;
        (t.rows || []).forEach((row, r) => {
          if (t.row_types[r] === "section") return;
          if (!Array.isArray(row)) t.rows[r] = [];
          while (t.rows[r].length < needCols) t.rows[r].push("");
          while (t.rows[r].length > needCols) t.rows[r].pop();
        });
        reRenderFn(); syncHiddenField();
      });

      // ✅ 6. เพิ่ม: helpers insert/remove
      function insertRowAt(index, isSection = false) {
        const cols = t.headers.length;
        if (isSection) {
          t.rows.splice(index, 0, ["หัวข้อส่วน"]);
          t.row_types.splice(index, 0, "section");
        } else {
          t.rows.splice(index, 0, Array.from({ length: cols }).map(() => ""));
          t.row_types.splice(index, 0, "normal");
        }
      }
      function insertColAt(index) {
        t.headers.splice(index, 0, "");
        (t.rows || []).forEach((row, r) => {
          if (t.row_types[r] === "section") return;
          row.splice(index, 0, "");
        });
      }

      // ✅ 7. แก้ไข: อัปเดต event listener ของปุ่ม
      head.addEventListener("click", (e) => {
        const btn = e.target.closest("[data-act]"); if (!btn) return;
        const act = btn.dataset.act;
        
        // ========================================================
        // 🟢 3. เพิ่มการจัดการ Event การคลิกเลื่อนขึ้น-ลง ตาราง
        // ========================================================
        if (act === "move-up") {
            const arr = nodeObj.tables;
            const temp = arr[tableIdx]; arr[tableIdx] = arr[tableIdx - 1]; arr[tableIdx - 1] = temp;
            const tempNo = arr[tableIdx].table_no; arr[tableIdx].table_no = arr[tableIdx - 1].table_no; arr[tableIdx - 1].table_no = tempNo;
            reRenderFn(); syncHiddenField(); return;
        }
        if (act === "move-down") {
            const arr = nodeObj.tables;
            const temp = arr[tableIdx]; arr[tableIdx] = arr[tableIdx + 1]; arr[tableIdx + 1] = temp;
            const tempNo = arr[tableIdx].table_no; arr[tableIdx].table_no = arr[tableIdx + 1].table_no; arr[tableIdx + 1].table_no = tempNo;
            reRenderFn(); syncHiddenField(); return;
        }
        

        if (act === "del-table") {
          const i = nodeObj.tables.indexOf(t);
          if (i >= 0 && confirm("ลบตารางนี้?")) {
            nodeObj.tables.splice(i, 1);
            reRenderFn(); syncHiddenField();
          }
          return;
        }

        // insert row/col ตามตำแหน่งโฟกัส
        if (act === "ins-row-above") { insertRowAt(Math.max(sel.r, 0), false); reRenderFn(); syncHiddenField(); return; }
        if (act === "ins-row-below") { insertRowAt(Math.max(sel.r + 1, 0), false); reRenderFn(); syncHiddenField(); return; }
        if (act === "ins-col-left") { insertColAt(Math.max(sel.c, 0)); reRenderFn(); syncHiddenField(); return; }
        if (act === "ins-col-right") { insertColAt(Math.max(sel.c + 1, 0)); reRenderFn(); syncHiddenField(); return; }

        if (act === "add-section-row") { // แทรกแถวหัวข้อส่วน ณ ตำแหน่งเคอร์เซอร์
          insertRowAt(Math.max(sel.r + 1, 0), true);
          reRenderFn(); syncHiddenField(); return;
        }
        if (act === "del-row") { // ลบแถว ณ ตำแหน่งเคอร์เซอร์
          if (t.rows.length > 0) {
            const idx = Math.min(sel.r, t.rows.length - 1);
            if (idx >= 0) {
              t.rows.splice(idx, 1); t.row_types.splice(idx, 1);
            }
          }
          reRenderFn(); syncHiddenField(); return;
        }
        if (act === "del-col") { // ลบคอลัมน์ ณ ตำแหน่งเคอร์เซอร์
          if (t.headers.length > 0) {
            const idx = Math.min(sel.c, t.headers.length - 1);
            if (idx >= 0) {
              t.headers.splice(idx, 1);
              (t.rows || []).forEach((row, r) => {
                if (t.row_types[r] === "section") return;
                if (row[idx] !== undefined) row.splice(idx, 1);
              });
            }
          }
          reRenderFn(); syncHiddenField(); return;
        }
      });

      return wrap;
    }

    /* ========================= Render nodes/sections (ปรับตำแหน่งปุ่ม) ========================= */
    // 💡 ฟังก์ชันนี้รับผิดชอบในการตั้งค่าหมายเลขหัวข้อหลัก
    function renumberSections(chapterNo = '3') {
      sectionsState.forEach((sec, i) => { sec.title_no = chapterNo + '.' + (i + 1); });
    }

   function renderNode(sectionObj, secIndex, nodeObj, pathArr) {
  const nodeEl = document.createElement("div");
  nodeEl.className = "node-card";

  const level = getNodeLevel(sectionObj, pathArr);
  const nodeNoDisplay = getNodeDisplayNo(sectionObj, pathArr);

  // 1. ส่วนหัว (Badge + Title) - เต็มความกว้างด้านบนเหมือนเดิม
  const topRow = document.createElement("div");
  topRow.className = "node-top-row";
  
  const badge = document.createElement("div");
  badge.className = "node-no-badge";
  badge.textContent = nodeNoDisplay;

  const titleInput = document.createElement("textarea");
  titleInput.className = "node-title-input";
  titleInput.placeholder = "พิมพ์ชื่อหัวข้อย่อย…";
  titleInput.value = nodeObj.text || "";
  titleInput.rows = 1;
  titleInput.addEventListener("input", (e) => {
    nodeObj.text = e.target.value;
    syncHiddenField();
  });

  const controls = document.createElement("div");
  controls.className = "node-controls";
  const btnDelNode = document.createElement("button");
  btnDelNode.type = "button";
  btnDelNode.className = "mini-btn danger";
  btnDelNode.textContent = "ลบหัวข้อ " + nodeNoDisplay;
  btnDelNode.addEventListener("click", () => {
    const ref = getParentAndIndex(sectionObj, pathArr);
    if (ref && confirm("ยืนยันลบหัวข้อ " + nodeNoDisplay + " ?")) {
      ref.listRef.splice(ref.idx, 1);
      redrawSections();
    }
  });
  controls.appendChild(btnDelNode);

  topRow.appendChild(badge);
  topRow.appendChild(titleInput);
  topRow.appendChild(controls);
  nodeEl.appendChild(topRow);

 // --- [แก้ไขล่าสุด] สร้าง Wrapper ให้เรียง บน-ล่าง (ข้อความอยู่บน รูปภาพอยู่ล่าง) ---
  const mainBodyLayout = document.createElement("div");
  mainBodyLayout.style.cssText = "display: flex; flex-direction: column; gap: 15px; margin-top: 10px; width: 100%;";

  // ส่วนบน: สำหรับย่อหน้าและปุ่มต่างๆ (กางเต็ม 100%)
  const leftContent = document.createElement("div");
  leftContent.style.cssText = "width: 100%; display: flex; flex-direction: column; gap: 8px;";

  // ส่วนล่าง: สำหรับกรอบพรีวิวรูปภาพ (กางเต็ม 100% เริ่มจากชิดซ้าย)
  const externalPreviewBox = document.createElement("div");
  externalPreviewBox.className = "external-preview-container";
  externalPreviewBox.style.cssText = `
    width: 100%; 
    min-height: auto;
    display: flex; 
    flex-wrap: wrap; 
    gap: 15px; 
    padding: 12px; 
    border-radius: 8px; 
    background: #f9fafb; 
    border: 1px #cbd5e1;
    justify-content: flex-start;
    align-items: flex-start;
  `;

  mainBodyLayout.appendChild(leftContent);
  mainBodyLayout.appendChild(externalPreviewBox);
  nodeEl.appendChild(mainBodyLayout);

  // ใส่ย่อหน้าลงในฝั่งซ้าย
  if (!nodeObj.paragraphs) nodeObj.paragraphs = [];
  leftContent.appendChild(
    renderParagraphs(
      nodeObj.paragraphs,
      () => { syncHiddenField(); },
      () => { redrawSections(); }
    )
  );

  // สร้างกล่องจัดการรูปภาพ (ซ่อนไว้)
  const picsBox = renderPicturesBox(sectionObj, secIndex, pathArr, externalPreviewBox); 
  picsBox.style.display = "none"; 

  // แถวปุ่มคำสั่ง (จัดการรูปภาพ / สร้างตาราง) - ใส่ลงในฝั่งซ้าย
  const actionBtnRow = document.createElement("div");
  actionBtnRow.style.cssText = "display: flex; gap: 8px; flex-wrap: wrap; margin-top: 5px;";

  const btnShowPics = document.createElement("button");
  btnShowPics.type = "button";
  btnShowPics.className = "mini-btn";
  btnShowPics.innerHTML = "🖼️ จัดการรูปภาพ";
  btnShowPics.addEventListener("click", () => {
    const isHidden = picsBox.style.display === "none";
    picsBox.style.display = isHidden ? "block" : "none";
    btnShowPics.textContent = isHidden ? "ซ่อนตัวจัดการรูป" : "🖼️ จัดการรูปภาพ";
  });

  const btnShowTableBuilder = document.createElement("button");
  btnShowTableBuilder.type = "button";
  btnShowTableBuilder.className = "mini-btn";
  btnShowTableBuilder.innerHTML = "🧮 สร้างตาราง";

  actionBtnRow.appendChild(btnShowPics);
  actionBtnRow.appendChild(btnShowTableBuilder);
  leftContent.appendChild(actionBtnRow);

  // ส่วนอื่นๆ (กล่องจัดการรูป, ตาราง, หัวข้อย่อย) ให้ต่อท้ายลงมาเต็มความกว้าง
  nodeEl.appendChild(picsBox);

  const tableBuilderWrapper = document.createElement("div");
  tableBuilderWrapper.style.display = "none";   
  const tableBuilder = renderTableBuilder(sectionObj, pathArr, nodeObj);
  tableBuilderWrapper.appendChild(tableBuilder);
  btnShowTableBuilder.addEventListener("click", () => {
    const isHidden = tableBuilderWrapper.style.display === "none";
    tableBuilderWrapper.style.display = isHidden ? "block" : "none";
    btnShowTableBuilder.textContent = isHidden ? "ซ่อนตัวสร้างตาราง" : "🧮 สร้างตาราง";
  });
  nodeEl.appendChild(tableBuilderWrapper);

  const tablesWrap = document.createElement("div");
  tablesWrap.className = "node-tables-wrap";
  function renderTablesOfNode() {
    tablesWrap.innerHTML = "";
    (nodeObj.tables || []).forEach((tb, idx) => { 
      tablesWrap.appendChild(renderSingleNodeTable(tb, nodeObj, renderTablesOfNode, idx)); 
    });
  }
  renderTablesOfNode();
  nodeEl.appendChild(tablesWrap);

  const childrenWrap = document.createElement("div");
  childrenWrap.className = "children-block";
  (nodeObj.children || []).forEach((childNode, childIdx) => {
    childrenWrap.appendChild(renderNode(sectionObj, secIndex, childNode, [...pathArr, childIdx]));
  });
  nodeEl.appendChild(childrenWrap);

  if (level < 5) {
    const btnAddChildBottom = document.createElement("button");
    btnAddChildBottom.type = "button";
    btnAddChildBottom.className = "mini-btn";
    const nextLabel = getNextChildLabel(sectionObj, pathArr, level, nodeObj.children?.length || 0);
    btnAddChildBottom.textContent = "➕ หัวข้อย่อย (" + nextLabel + ")";
    btnAddChildBottom.style.marginTop = '10px';
    btnAddChildBottom.addEventListener("click", () => {
      if (!nodeObj.children) nodeObj.children = [];
      nodeObj.children.push(makeNode());
      redrawSections();
    });
    nodeEl.appendChild(btnAddChildBottom);
  }

  return nodeEl;
}
    
  function renderPicturesBox(sectionObj, secIndex, pathArr, externalPreviewBox) {
  const picsBox = document.createElement("div");
  picsBox.className = "pics-box";

  const targetNode = getNodeByPath(sectionObj, pathArr);
  if (!targetNode.pictures) targetNode.pictures = [];

  const nodeNo = buildNodeNumber(sectionObj.title_no, pathArr);
  const keyForThisNode = fileKey(secIndex, pathArr);
  const chapterNo = String(sectionObj.title_no).split(".")[0] || "3";

  // --- [ส่วนที่เพิ่มใหม่] ฟังก์ชันสำหรับวาดรูปออกไปด้านนอกหน้าจอหลัก ---
  function updateExternalPreview() {
    if (!externalPreviewBox) return;
    externalPreviewBox.innerHTML = "";
    const arr = targetNode.pictures || [];
    
    if (arr.length === 0) {
      externalPreviewBox.style.display = "none";
      return;
    }
    
    externalPreviewBox.style.display = "flex";
    arr.forEach(p => {
      const wrap = document.createElement("div");
      wrap.style.cssText = "width: 100px; text-align: center; font-size: 12px; color: #555;";

      const img = document.createElement("img");
      img.style.cssText = "width: 100px; height: 80px; object-fit: cover; border-radius: 4px; border: 1px solid #ddd; display: block; margin-bottom: 4px;";
      
      if (p.pic_url) {
        img.src = p.pic_url;
      } else if (p.pic_path) {
        img.src = p.pic_path.startsWith('http') ? p.pic_path : PICTURE_BASE_URL + p.pic_path;
      }

      const label = document.createElement("div");
      label.textContent = `ภาพที่ ${normalizePicNo(p.pic_no)}`;
      
      wrap.appendChild(img);
      wrap.appendChild(label);
      externalPreviewBox.appendChild(wrap);
    });
  }

  const head = document.createElement("div");
  head.className = "pics-head";
  head.textContent = `จัดการรูปภาพของหัวข้อ ${nodeNo}`;
  picsBox.appendChild(head);

  const addRow = document.createElement("div");
  addRow.className = "pics-add-row";

  const captionInput = document.createElement("input");
  captionInput.type = "text";
  captionInput.className = "pic-caption-input";
  captionInput.placeholder = "ชื่อรูปภาพ เช่น แผนผังแสดงการทำงาน";

  const pendingLabel = document.createElement("div");
  pendingLabel.className = "pending-label";
  pendingLabel.style.fontSize = "12px";
  pendingLabel.style.color = "#6b7280";

  const previewWrapper = document.createElement("div");
  previewWrapper.className = "pic-preview-wrapper";
  previewWrapper.style.marginTop = "8px";

  const previewImg = document.createElement("img");
  previewImg.className = "pic-preview-img";
  previewImg.style.cssText = "display: none; width: 128px; height: 128px; object-fit: cover; border: 1px solid #e5e7eb; border-radius: 4px;";
  previewWrapper.appendChild(previewImg);

  const fileInput = document.createElement("input");
  fileInput.type = "file";
  fileInput.accept = "image/*";
  fileInput.style.display = "none";

  const pickBtn = document.createElement("button");
  pickBtn.type = "button";
  pickBtn.className = "mini-btn";
  pickBtn.textContent = "เลือกรูป…";
  pickBtn.addEventListener("click", () => fileInput.click());

  const addBtn = document.createElement("button");
  addBtn.type = "button";
  addBtn.className = "mini-btn primary";
  addBtn.textContent = "เพิ่มรูป";

  fileInput.addEventListener("change", () => {
    if (fileInput.files && fileInput.files.length > 0) {
      const f = fileInput.files[0];
      pendingFiles[keyForThisNode] = f;
      pendingLabel.textContent = "ไฟล์ที่เลือก: " + f.name;
      const reader = new FileReader();
      reader.onload = (e) => { previewImg.src = e.target.result; previewImg.style.display = "block"; };
      reader.readAsDataURL(f);
    } else {
      delete pendingFiles[keyForThisNode];
      pendingLabel.textContent = "";
      previewImg.style.display = "none";
    }
  });

  addBtn.addEventListener("click", async () => {
    const picName = (captionInput.value || "").trim();
    const f = pendingFiles[keyForThisNode];
    if (!picName) { alertBox.show("กรุณากรอกชื่อรูปภาพ", "warning"); return; }
    if (!f) { alertBox.show("ยังไม่ได้เลือกรูปภาพ", "warning"); return; }
    try {
      alertBox.show("กำลังตรวจสอบไฟล์...", "info", 0);
      const res = await postAction("add_picture", { node_no: nodeNo }, f);
      if (res.status === "ok") {
        const nextPicNo = computeFirstFreePicNoForChapter(chapterNo);
        masterFileStore[f.name] = f; 
        const pushed = {
          pic_no: nextPicNo,
          pic_name: picName,
          temp_filename: f.name,
          pic_url: URL.createObjectURL(f),
          captions: []
        };
        targetNode.pictures.push(pushed);
        captionInput.value = "";
        pendingLabel.textContent = "";
        previewImg.style.display = "none";
        fileInput.value = "";
        delete pendingFiles[keyForThisNode];
        renderPicturesList();
        syncHiddenField();
        alertBox.show("เพิ่มรูปเข้ารายการรอการบันทึกสำเร็จ", "success");
      }
    } catch (err) {
      alertBox.show("เกิดข้อผิดพลาด: " + err.message, "error");
    }
  });

  addRow.appendChild(captionInput);
  addRow.appendChild(pickBtn);
  addRow.appendChild(addBtn);
  addRow.appendChild(pendingLabel);
  addRow.appendChild(previewWrapper);
  addRow.appendChild(fileInput);
  picsBox.appendChild(addRow);

  const list = document.createElement("div");
  list.className = "pic-list";

  function renderPicturesList() {
    list.innerHTML = "";
    const arr = targetNode.pictures || [];
    
    // --- [สำคัญ] เรียกอัปเดตการแสดงผลข้างนอกทุกครั้งที่ List เปลี่ยนแปลง ---
    updateExternalPreview(); 

    if (arr.length === 0) {
      const empty = document.createElement("div");
      empty.className = "pic-item empty";
      empty.style.cssText = "color: #999; text-align: left; padding: 10px;";
      empty.textContent = "ยังไม่มีรูปในหัวข้อนี้";
      list.appendChild(empty);
      return;
    }

    arr.sort((a, b) => {
      const an = parseSeqFromPicNo(normalizePicNo(a.pic_no));
      const bn = parseSeqFromPicNo(normalizePicNo(b.pic_no));
      return an - bn;
    });

    arr.forEach((p, idx) => {
      const shownNo = normalizePicNo(p.pic_no);
      const item = document.createElement("div");
      item.className = "pic-item";
      item.style.cssText = "border: 1px solid #eee; padding: 10px; margin-bottom: 8px; border-radius: 8px;";

      const thumb = document.createElement("img");
      thumb.className = "pic-thumb";
      thumb.style.cssText = "width: 128px; height: 128px; object-fit: cover; border-radius: 4px; margin-right: 12px;";

      if (p.pic_url) {
        thumb.src = p.pic_url;
      } else if (p.pic_path) {
        thumb.src = p.pic_path.startsWith('http') ? p.pic_path : PICTURE_BASE_URL + p.pic_path;
      }

      const main = document.createElement("div");
      main.className = "pic-main";
      const statusInfo = p.temp_filename
        ? `<div class="pic-path" style="color:#2563eb; font-weight:bold; font-size:1.0em;">(กดปุ่มบันทึกด้านล่างเพื่ออัปโหลด)</div>`
        : `<div class="pic-path" style="font-size:1.0em; color:#666;">${p.pic_path || ""}</div>`;

      main.innerHTML = `
        <div style="margin-bottom: 5px;">
          <strong>ภาพที่ ${shownNo || "-"}</strong> : ${p.pic_name || ""}
        </div>
        ${statusInfo}
      `;

      const topRow = document.createElement("div");
      topRow.style.display = "flex";
      topRow.style.alignItems = "flex-start";
      topRow.appendChild(thumb);
      topRow.appendChild(main);

      const captionEditor = renderImageCaptions(
        p, 
        () => syncHiddenField(), 
        () => { renderPicturesList(); syncHiddenField(); }
      );
      captionEditor.style.marginTop = "8px";
      
      // ========================================================
      // 🟢 นำโค้ดนี้มาวางแทรกตรงนี้ครับ (ปุ่มเลื่อนรูปภาพ)
      // ========================================================
      const moveControls = document.createElement("div");
      moveControls.style.cssText = "display: flex; gap: 8px; margin-top: 10px;";

      const btnUp = document.createElement("button");
      btnUp.type = "button";
      btnUp.className = "mini-btn";
      btnUp.innerHTML = "⬆ เลื่อนรูปขึ้น";
      btnUp.disabled = idx === 0; 
      btnUp.onclick = () => {
          const temp = arr[idx];
          arr[idx] = arr[idx - 1];
          arr[idx - 1] = temp;
          
          const tempNo = arr[idx].pic_no;
          arr[idx].pic_no = arr[idx - 1].pic_no;
          arr[idx - 1].pic_no = tempNo;

          renderPicturesList();
          syncHiddenField();
      };

      const btnDown = document.createElement("button");
      btnDown.type = "button";
      btnDown.className = "mini-btn";
      btnDown.innerHTML = "⬇ เลื่อนรูปลง";
      btnDown.disabled = idx === arr.length - 1; 
      btnDown.onclick = () => {
          const temp = arr[idx];
          arr[idx] = arr[idx + 1];
          arr[idx + 1] = temp;
          
          const tempNo = arr[idx].pic_no;
          arr[idx].pic_no = arr[idx + 1].pic_no;
          arr[idx + 1].pic_no = tempNo;

          renderPicturesList();
          syncHiddenField();
      };

      moveControls.appendChild(btnUp);
      moveControls.appendChild(btnDown);
      // ========================================================

      const del = document.createElement("button");
      del.type = "button";
      del.className = "mini-btn danger";
      del.textContent = "ลบรูป";
      del.style.marginTop = "10px";
      del.addEventListener("click", () => {
        if (!confirm(`ยืนยันลบรูปหมายเลข ${shownNo} ?`)) return;
        if (p.temp_filename) delete masterFileStore[p.temp_filename];
        targetNode.pictures.splice(idx, 1);
        renderPicturesList();
        syncHiddenField();
      });

      item.appendChild(topRow);
      item.appendChild(captionEditor);
      item.appendChild(moveControls);
      item.appendChild(del);
      list.appendChild(item);
    });
  }

  renderPicturesList();
  picsBox.appendChild(list);
  return picsBox;
}

    function renderSectionTree(sectionObj, secIndex) {
      const treeWrap = document.createElement("div");
      treeWrap.className = "tree-wrap";
      (sectionObj.items || []).forEach((node, idx) => {
        const pathArr = [idx];
        treeWrap.appendChild(renderNode(sectionObj, secIndex, node, pathArr));
      });

      const addRootBtn = document.createElement("button");
      addRootBtn.type = "button";
      addRootBtn.className = "mini-btn";
      const nextRootNo = sectionObj.title_no + '.' + ((sectionObj.items?.length || 0) + 1);
      addRootBtn.textContent = "➕ หัวข้อย่อย (" + nextRootNo + ")";
      addRootBtn.addEventListener("click", () => {
        if (!sectionObj.items) sectionObj.items = [];
        sectionObj.items.push(makeNode());
        redrawSections();
      });

      const wrapper = document.createElement("div");
      wrapper.style.marginTop = '10px';
      wrapper.appendChild(addRootBtn);
      treeWrap.appendChild(wrapper);

      return treeWrap;
    }

    function renderSectionCard(sectionObj, secIndex) {
      const wrap = document.createElement("div");
      wrap.className = "chapter-section-card";

      const headRow = document.createElement("div");
      headRow.className = "chapter-head-row";

      const badge = document.createElement("div");
      badge.className = "badge-no";
      badge.textContent = sectionObj.title_no;

      /* === เปลี่ยนจาก input เป็น textarea === */
      const titleInput = document.createElement('textarea');
      titleInput.className = 'chapter-title-input';
      titleInput.placeholder = "ชื่อหัวข้อหลัก เช่น ขั้นตอนการพัฒนา";
      titleInput.value = sectionObj.title || "";
      titleInput.rows = 1; // เริ่มต้นที่ 1 แถว
      /* === [END] === */

      titleInput.addEventListener("input", (e) => {
        sectionObj.title = e.target.value;
        syncHiddenField();
        // (JS สำหรับ auto-resize จะทำงานผ่าน global listener)
      });

      const delSectionBtn = document.createElement("button");
      delSectionBtn.type = "button";
      delSectionBtn.className = "mini-btn danger";
      delSectionBtn.style.marginLeft = "auto";
      delSectionBtn.textContent = "ลบหัวข้อ";
      delSectionBtn.addEventListener("click", () => {
        if (confirm("ยืนยันลบหัวข้อหลัก " + sectionObj.title_no + " ?")) {
          sectionsState.splice(secIndex, 1);
          redrawSections();
        }
      });

      headRow.appendChild(badge);
      headRow.appendChild(titleInput);
      headRow.appendChild(delSectionBtn);
      wrap.appendChild(headRow);

      const overBlock = document.createElement("div");
      overBlock.className = "overview-block";
      const overLabel = document.createElement("div");
      overLabel.className = "overview-label";
      overLabel.textContent = "อธิบายหัวข้อนี้ (หากต้องการ)";
      overBlock.appendChild(overLabel);
      if (!sectionObj.body_paragraphs) sectionObj.body_paragraphs = [];

      // 💡 ใช้ renderParagraphs ที่มีปุ่ม เพิ่มย่อหน้าขนาดใหญ่อยู่ข้างใน
      overBlock.appendChild(
        renderParagraphs(
          sectionObj.body_paragraphs,
          () => { syncHiddenField(); },
          () => { redrawSections(); }
        )
      );
      wrap.appendChild(overBlock);
      wrap.appendChild(renderSectionTree(sectionObj, secIndex));
      return wrap;
    }

    function redrawSections() {
      const container = document.getElementById("sections-container");
      if (!container) return;

      withPreservedScroll(() => {
        container.innerHTML = "";

        renumberSections('3');

        sectionsState.forEach((secObj, secIndex) => {
          container.appendChild(renderSectionCard(secObj, secIndex));
        });

        syncHiddenField();
        refreshAddSectionButton();
        resizeAllTitleTextareas();
      });
    }


    /* === โหลดข้อมูลตาราง: รองรับ 'notes' (array) และ 'note' (string เก่า) === */
    function attachTablesToNodesFromInitial(tables) {
      if (!tables || !Array.isArray(tables)) return;
      function walk(sectionObj, pathArr, nodeObj) {
        const nodeNo = buildNodeNumber(sectionObj.title_no, pathArr);
        const matchTables = [];
        tables.forEach(t => {
          const anchor = t.anchor_no || "";
          if (anchor ? (anchor === nodeNo) : (String(t.title_no || "").startsWith(nodeNo) || String(t.table_no || "").startsWith(nodeNo))) {
            matchTables.push(t);
          }
        });
        if (matchTables.length) {
          if (!Array.isArray(nodeObj.tables)) nodeObj.tables = [];
          matchTables.forEach(t => {
            nodeObj.tables.push({
              table_no: normalizeTableNo(t.table_no || t.title_no || ""),
              caption: t.caption || "",
              headers: Array.isArray(t.headers) ? t.headers.slice() : [],
              rows: Array.isArray(t.rows) ? t.rows.map(r => Array.isArray(r) ? r.slice() : []) : [],
              row_types: Array.isArray(t.row_types) ? t.row_types.slice() : (Array.isArray(t.rows) ? t.rows.map(() => "normal") : []),
              table_type: t.table_type || "default",
              notes: (Array.isArray(t.notes) && t.notes.length > 0)
                ? t.notes.slice()
                : ((t.note && typeof t.note === 'string') ? [t.note] : [])
            });
          });
        }
        (nodeObj.children || []).forEach((ch, i) => walk(sectionObj, [...pathArr, i], ch));
      }
      (sectionsState || []).forEach(sec => {
        (sec.items || []).forEach((n, i) => walk(sec, [i], n));
      });
    }


    document.addEventListener('DOMContentLoaded', function() {
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(alert => {
        // ให้แสดงค้างไว้ 4 วินาทีแล้วค่อยๆ จางออก
        setTimeout(() => {
            alert.style.opacity = '0';
            alert.style.transform = 'translateY(-10px)';
            setTimeout(() => alert.remove(), 500);
        }, 4000);
    });
});
    /* ========================= Wiring & init (คงเดิม) ========================= */
    document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("chapter3Form");
  const btnAddSection = document.getElementById("btnAddSection");

  // ปุ่มเพิ่มหัวข้อใหญ่ (ของเดิม)
  if (btnAddSection) {
    btnAddSection.addEventListener("click", () => {
      const nextNo = getNextSectionNumber();
      sectionsState.push(makeSection(nextNo, ""));
      redrawSections();
    });
  }

  //  ปุ่มรีเซ็ต "รูป" บทที่ 3
  const btnResetPic = document.getElementById("btnResetPicSeq");
  if (btnResetPic) {
    btnResetPic.addEventListener("click", () => {
      if (!sectionsState.length) {
        alertBox.show("ยังไม่มีหัวข้อในบทที่ 3", "warning");
        return;
      }
      if (!confirm("ต้องการรีเซ็ตลำดับรูปทั้งหมดในบทที่ 3 ใช่หรือไม่?")) return;
      renumberChapter3Pictures("3");
    });
  }

  //  ปุ่มรีเซ็ต "ตาราง" บทที่ 3
  const btnResetTable = document.getElementById("btnResetTableSeq");
  if (btnResetTable) {
    btnResetTable.addEventListener("click", () => {
      if (!sectionsState.length) {
        alertBox.show("ยังไม่มีหัวข้อในบทที่ 3", "warning");
        return;
      }
      if (!confirm("ต้องการรีเซ็ตลำดับตารางทั้งหมดในบทที่ 3 ใช่หรือไม่?")) return;
      renumberChapter3Tables("3");
    });
  }


      /* --- Init Intro Data และ Event Listeners --- */
      introData = getIntroBodyData();
      renderIntroParas();
      renderIntroNodes();



      const btnAddIntroNode = document.getElementById('btnAddIntroNode');
      if (btnAddIntroNode) {
        btnAddIntroNode.onclick = () => {
          if (!introData.subnodes) introData.subnodes = [];
          introData.subnodes.push({ title: '', paragraphs: [] });
          renderIntroNodes();
        };
      }
      /* --- สิ้นสุดการเพิ่ม Intro --- */

      // เติมข้อมูลจาก server
      const preSecs = getJsonScript('chapter3-sections');
      if (preSecs && Array.isArray(preSecs) && preSecs.length > 0) {
        const remapPicture = (p) => ({ ...p, pic_no: normalizePicNo(p.pic_no || p.server_pic_no || "") });
        const remapNode = (rawNode) => ({
          text: rawNode.text || "",
          paragraphs: Array.isArray(rawNode.paragraphs) ? rawNode.paragraphs.slice() : [],
          pictures: Array.isArray(rawNode.pictures) ? rawNode.pictures.map(remapPicture) : [],
          tables: [], // tables จะถูกเติมทีหลังโดย attachTablesToNodesFromInitial
          children: Array.isArray(rawNode.children) ? rawNode.children.map(remapNode) : []
        });
        sectionsState = preSecs.map(sec => ({
          title_no: sec.title_no || "",
          title: sec.title || "",
          body_paragraphs: Array.isArray(sec.body_paragraphs) ? sec.body_paragraphs.slice() : [],
          pictures: Array.isArray(sec.pictures) ? sec.pictures.map(remapPicture) : [],
          items: Array.isArray(sec.items) ? sec.items.map(remapNode) : [makeNode()]
        }));
      } else {
        sectionsState = [];
      }

      const preTables = getJsonScript('chapter3-tables');
      if (preTables && Array.isArray(preTables) && preTables.length > 0) {
        attachTablesToNodesFromInitial(preTables);
      }

      redrawSections();

  if (form) {
    let lastAction = '';
    
    // 1. ดักจับว่ากดปุ่มไหน (บันทึก หรือ สร้างเอกสาร)
    form.querySelectorAll('button[type="submit"]').forEach(b => {
        b.addEventListener('click', () => {
            const actField = form.querySelector('input[name="action"]');
            if (actField) lastAction = actField.value;
            if (b.value) lastAction = b.value;
            if (b.textContent.includes('สร้างเอกสาร')) lastAction = 'generate_doc';
        });
    });

    form.addEventListener("submit", async (e) => {
    if (lastAction === 'generate_doc') return;
    e.preventDefault();

    // 1. Clean ข้อมูลใน Textarea ก่อน
    const textareas = form.querySelectorAll("textarea");
    textareas.forEach(textarea => {
        if (!textarea.closest('.paras-wrap')) {
            if (textarea.matches('.node-title-input, .chapter-title-input, .method-title-input')) {
                const cleanedText = textarea.value.replace(/\r?\n/g, " ").replace(/\s+/g, " ").trim();
                textarea.value = cleanedText; // เปลี่ยนที่หน้าจอ
            }
        }
    });

    // 2. [สำคัญ] ต้องมั่นใจว่า sync... อ่านค่าที่ Clean แล้วเข้า Hidden Input
    if (typeof syncIntroHidden === 'function') syncIntroHidden();
    if (typeof syncMethodsHidden === 'function') syncMethodsHidden(); 

    // 3. สร้าง FormData
    const fd = new FormData(form);
    
    // --- จุดเช็คข้อมูล (Debug) ---
    // ลองเปิดดูใน Console ว่า 'node-title' (หรือชื่อฟิลด์ของคุณ) มันสะอาดหรือยัง
    // for (let [key, value] of fd.entries()) { console.log(key, value); }
    // --------------------------

    fd.set('action', 'save');
        
        // 5. ดึงไฟล์รูปภาพเครื่องมือวิจัย/ขั้นตอนจาก masterFileStore ใส่ลงใน FormData
        if (typeof masterFileStore !== 'undefined') {
            Object.values(masterFileStore).forEach(f => {
                fd.append('pic_files', f); // 'pic_files' ต้องตรงกับ request.FILES.getlist ใน views
            });
        }

        try {
            // ใช้ alertBox แจ้งสถานะ (ถ้ามี)
            if (typeof alertBox !== 'undefined') {
                alertBox.show('กำลังบันทึกข้อมูลบทที่ 3 และอัปโหลดรูปภาพ...', 'info', 0);
            }
            
            const res = await fetch(window.location.href, {
                method: 'POST',
                headers: { 
                    'X-CSRFToken': getCsrfToken(),
                    'X-Requested-With': 'XMLHttpRequest' // [สำคัญ] เพื่อให้ Backend ส่ง JsonResponse
                },
                body: fd
            });

            if (res.ok) {
                // บันทึกสำเร็จ: โหลดหน้าใหม่เพื่อให้ Django Messages แสดงผล
                window.location.reload(); 
            } else {
                const errData = await res.json().catch(() => ({}));
                const errMsg = errData.message || 'เกิดข้อผิดพลาดในการบันทึก';
                if (typeof alertBox !== 'undefined') alertBox.show(errMsg, 'error');
            }
        } catch(err) {
            console.error(err);
            if (typeof alertBox !== 'undefined') alertBox.show('ไม่สามารถเชื่อมต่อกับเซิร์ฟเวอร์ได้', 'error');
        }
    });
}

      /* === [FIX #2] เพิ่ม Global Listener สำหรับ auto-resize === */
      document.body.addEventListener('input', function (event) {
        /* === [FIX #2] เพิ่ม .table-caption-input === */
        if (event.target.matches('.chapter-title-input, .node-title-input, .node-title-textarea')) {
          autoResizeTextarea(event.target);
        }
      });

      /* === [FIX #3] เรียก resize ตอนโหลดหน้าครั้งแรก === */
      resizeAllTitleTextareas();

      /* === [FIX #4] เพิ่ม Event Listener ให้กับ Radio Buttons เพื่ออัปเดต UI ทันที === */
      document.querySelectorAll('input[name="deep_format"]').forEach(radio => {
        radio.addEventListener('change', () => {
          redrawSections();
        });
      });

    });