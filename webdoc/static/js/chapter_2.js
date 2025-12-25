
//     /* ---------- CSRF / alerts ---------- */
//     function getCookie(name) {
//     let cookieValue = null;
//     if (document.cookie && document.cookie !== '') {
//         const cookies = document.cookie.split(';');
//         for (let i = 0; i < cookies.length; i++) {
//             const cookie = cookies[i].trim();
//             // ตรวจสอบว่าชื่อ Cookie ตรงกับที่ต้องการไหม
//             if (cookie.substring(0, name.length + 1) === (name + '=')) {
//                 cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
//                 break;
//             }
//         }
//     }
//     return cookieValue || ''; // ถ้าหาไม่เจอให้คืนค่าว่าง
// }
//     function getCsrfToken() { return getCookie('csrftoken'); }
//     const alertBox = (() => { const el = () => document.getElementById('alert-box'); function show(msg, type = 'info', t = 3000) { const b = el(); if (!b) return; b.textContent = msg; b.className = 'show'; b.classList.remove('success', 'error', 'warning'); if (type) b.classList.add(type); if (t) { setTimeout(() => { if (b.textContent === msg) { b.textContent = ''; b.className = ''; } }, t); } } return { show }; })();

//     /* ---------- helpers ---------- */
//     function getJsonScript(id) { const el = document.getElementById(id); if (!el) return null; try { return JSON.parse(el.textContent); } catch (e) { return null; } }
//     function qs(id) { return document.getElementById(id); }

//     /* ================= บทนำ ================= */
//     let introData = { paragraphs: [], subnodes: [] };
//     function syncIntroHidden() { const h = qs('intro_body'); if (h) h.value = JSON.stringify(introData); }

//     function refreshIntroButtons() {
//       const btn = qs('btnAddIntroNode');
//       if (btn) {
//         const next = ' 2.' + ((introData.subnodes?.length || 0) + 1);
//         btn.querySelector('span:last-child').textContent = 'เพิ่มหัวข้อย่อยในบทนำ' + next;
//       }
//     }

//     function renderIntroParas() {
//       const mount = qs('intro-paras'); mount.innerHTML = '';
//       if (!introData.paragraphs || introData.paragraphs.length === 0) { mount.className = ''; refreshIntroButtons(); return; }
//       mount.className = 'chapter2-sections-wrapper';
//       introData.paragraphs.forEach((p, i) => {
//         const row = document.createElement('div'); row.className = 'para-row';
//         const ta = document.createElement('textarea'); ta.value = p || ''; ta.placeholder = 'พิมพ์คำอธิบาย...';
//         ta.addEventListener('input', e => { introData.paragraphs[i] = e.target.value; syncIntroHidden(); });
//         const del = document.createElement('button'); del.type = 'button'; del.className = 'del-para-btn danger'; del.textContent = 'ลบ';
//         del.addEventListener('click', () => { introData.paragraphs.splice(i, 1); renderIntroParas(); });
//         row.appendChild(ta); row.appendChild(del); mount.appendChild(row);
//       });
//       refreshIntroButtons();
//       syncIntroHidden();
//     }

//     function renderIntroNodes() {
//       const wrap = qs('intro-nodes'); wrap.innerHTML = '';
//       if (!introData.subnodes || introData.subnodes.length === 0) { wrap.className = ''; refreshIntroButtons(); return; }
//       wrap.className = 'chapter2-sections-wrapper';

//       introData.subnodes.forEach((n, idx) => {
//         const card = document.createElement('div'); card.className = 'chapter-section-card';

//         const head = document.createElement('div'); head.className = 'chapter-head-row';
//         const badge = document.createElement('div'); badge.className = 'badge-no'; badge.textContent = '2.' + (idx + 1);
//         const title = document.createElement('input'); title.type = 'text'; title.className = 'chapter-title-input'; title.placeholder = 'หัวข้อย่อยของบทนำ'; title.value = n.title || '';
//         title.addEventListener('input', e => { n.title = e.target.value; syncIntroHidden(); });
//         const del = document.createElement('button'); del.type = 'button'; del.className = 'mini-btn danger'; del.textContent = 'ลบหัวข้อย่อย';
//         del.addEventListener('click', () => { introData.subnodes.splice(idx, 1); renderIntroNodes(); syncIntroHidden(); });
//         head.appendChild(badge); head.appendChild(title); head.appendChild(del);
//         card.appendChild(head);

//         const paras = document.createElement('div');
//         (n.paragraphs || []).forEach((txt, i) => {
//           const row = document.createElement('div'); row.className = 'para-row';
//           const ta = document.createElement('textarea'); ta.value = txt || ''; ta.placeholder = 'ย่อหน้าในหัวข้อย่อย...';
//           ta.addEventListener('input', e => { n.paragraphs[i] = e.target.value; syncIntroHidden(); });
//           const delp = document.createElement('button'); delp.type = 'button'; delp.className = 'del-para-btn danger'; delp.textContent = 'ลบ';
//           delp.addEventListener('click', () => { n.paragraphs.splice(i, 1); renderIntroNodes(); });
//           row.appendChild(ta); row.appendChild(delp);
//           paras.appendChild(row);
//         });
//         const addp = document.createElement('button'); addp.type = 'button'; addp.className = 'add-para-btn'; addp.textContent = '➕ เพิ่มย่อหน้าในหัวข้อย่อยนี้';
//         addp.addEventListener('click', () => { n.paragraphs.push(''); renderIntroNodes(); });
//         paras.appendChild(addp);

//         card.appendChild(paras);
//         wrap.appendChild(card);
//       });

//       refreshIntroButtons();
//       syncIntroHidden();
//     }

//     document.addEventListener('DOMContentLoaded', () => {
//       try {
//         const raw = qs('intro-body-data');
//         if (raw) {
//           const d = JSON.parse(raw.textContent || '{}');
//           if (d && (Array.isArray(d.paragraphs) || Array.isArray(d.subnodes))) introData = d;
//         }
//       } catch (e) { }
//       renderIntroParas(); renderIntroNodes();

//       qs('btnAddIntroPara').onclick = () => { if (!introData.paragraphs) introData.paragraphs = []; introData.paragraphs.push(''); renderIntroParas(); };
//       qs('btnAddIntroNode').onclick = () => { if (!introData.subnodes) introData.subnodes = []; introData.subnodes.push({ title: '', paragraphs: [] }); renderIntroNodes(); };
//     });

//     /* ================= หัวข้อหลัก (2.x) ================= */
//     function makeNode() { return { text: '', paragraphs: [], pictures: [], captions: [], children: [] }; }
//     function makeSection(no, title) { return { title_no: no, title, body_paragraphs: [], pictures: [], items: [makeNode()] }; }

//     let sectionsState = []; const pendingFiles = {};
//     const masterFileStore = {};
//     function syncSectionsHidden() { const h = qs('sections_json'); if (h) h.value = JSON.stringify(sectionsState); }
//     function buildNodeNumber(no, path) { if (!path || path.length === 0) return no; return no + '.' + path.map(i => i + 1).join('.'); }
//     const THAI_LETTERS = [
//       'ก', 'ข', 'ค', 'ฆ', 'ง', 'จ', 'ฉ', 'ช', 'ซ', 'ฌ',
//       'ญ', 'ฎ', 'ฏ', 'ฐ', 'ฑ', 'ฒ', 'ณ', 'ด', 'ต', 'ถ',
//       'ท', 'ธ', 'น', 'บ', 'ป', 'ผ', 'ฝ', 'พ', 'ฟ', 'ภ',
//       'ม', 'ย', 'ร', 'ล', 'ว', 'ศ', 'ษ', 'ส', 'ห', 'ฬ',
//       'อ', 'ฮ'
//     ];

//     function indexToThai(idx) {
//       return THAI_LETTERS[idx] || '?';
//     }

//     // level: 1 = 2.x, 2 = 2.x.x, 3 = 2.x.x.x, 4 = 2.x.x.x.x, 5 = 2.x.x.x.x.x
//     function getNodeLevel(sectionObj, pathArr) {
//       const baseSegs = (sectionObj.title_no || '').split('.').length || 1; // ปกติ = 2 ("2.x")
//       const depthSegs = baseSegs + (pathArr?.length || 0);
//       return depthSegs - 1;
//     }

//     // เลขที่ใช้ "แสดงผล" (badge) ถ้า level <= 4 ใช้เลข, ถ้า level = 5 ใช้ ก,ข,ค,...
//     function getNodeDisplayNo(sectionObj, pathArr) {
//       const level = getNodeLevel(sectionObj, pathArr);
//       const numeric = buildNodeNumber(sectionObj.title_no, pathArr);

//       if (level <= 4) {
//         return numeric; // ยังเป็นตัวเลขปกติ
//       }

//       // level 5 → ใช้ตัวอักษรไทย ก,ข,ค,... โดยอิง index ของ path segment สุดท้าย
//       const idx = pathArr[pathArr.length - 1] || 0;
//       const thai = indexToThai(idx);
//       return thai + ')';
//     }

//     // label สำหรับปุ่ม "เพิ่มหัวข้อย่อยถัดไป ..."
//     function getNextChildLabel(sectionObj, parentPath, parentLevel, childrenCount) {
//       // ถ้ายังไม่เกิน level 4 → ลูกใหม่เป็นเลขปกติ
//       if (parentLevel < 4) {
//         const newPath = [...parentPath, childrenCount]; // index ใหม่
//         return buildNodeNumber(sectionObj.title_no, newPath);
//       }
//       // parent level = 4 → ลูกใหม่จะกลายเป็น level 5 = ตัวอักษรไทย
//       if (parentLevel === 4) {
//         const thai = indexToThai(childrenCount);
//         return thai + ')';
//       }
//       // parent level >= 5 จะไม่ควรมีลูกแล้ว (เราจะไม่เรียกฟังก์ชันนี้ในกรณีนั้น)
//       return '';
//     }
//     function getNodeByPath(sec, path) { if (path.length === 0) return null; let cur = sec.items[path[0]]; for (let i = 1; i < path.length; i++) { cur = cur.children[path[i]]; } return cur; }
//     function getNextSectionNumber() { if (sectionsState.length === 0) return '2.1'; const last = sectionsState[sectionsState.length - 1].title_no || '2.1'; const idx = parseInt((last.split('.')[1] || '1'), 10) || 1; return '2.' + (idx + 1); }

//     /* ลบโหนดตาม path เสถียร */
//     function removeNodeByPath(sectionObj, pathArr) {
//       if (!Array.isArray(pathArr) || pathArr.length === 0) return false;
//       if (pathArr.length === 1) {
//         if (!Array.isArray(sectionObj.items)) return false;
//         sectionObj.items.splice(pathArr[0], 1);
//         return true;
//       }
//       const parentPath = pathArr.slice(0, -1);
//       const parent = getNodeByPath(sectionObj, parentPath);
//       if (!parent || !Array.isArray(parent.children)) return false;
//       parent.children.splice(pathArr[pathArr.length - 1], 1);
//       return true;
//     }

//     /* จัดการหมายเลขภาพทั้งบท: 2-1, 2-2, ... */
//     function normalizePicNo(x) { if (!x) return x; const m = String(x).match(/^(\d+)(?:\.\d+)*-(\d+)$/); return m ? (m[1] + '-' + m[2]) : x; }
//     function parseSeqFromPicNo(s) { if (!s) return 0; const m = String(s).match(/^(\d+)-(\d+)$/); return m ? parseInt(m[2], 10) : 0; }
//     function collectChapterPicSeqs(ch) {
//       const set = new Set(); function scan(arr) { (arr || []).forEach(p => { const n = normalizePicNo(p && p.pic_no); if (n && String(n).startsWith(ch + '-')) set.add(parseSeqFromPicNo(n)); }); }
//       sectionsState.forEach(sec => { scan(sec.pictures); (sec.items || []).forEach(function walk(n) { scan(n.pictures); (n.children || []).forEach(walk); }); });
//       return set;
//     }
//     function firstFreePicNo(ch) { const used = collectChapterPicSeqs(ch); let i = 1; while (used.has(i)) i++; return ch + '-' + i; }

//     /* ปรับข้อความปุ่มเพิ่มหัวข้อหลัก */
//     function refreshAddSectionButton() {
//       const btn = qs('btnAddSection');
//       if (btn) { btn.querySelector('span:last-child').textContent = 'เพิ่มหัวข้อหลัก ' + getNextSectionNumber(); }
//     }

//     async function postAction(action, extra = {}, fileToUpload = null) {
//       const url = window.location.href;
//       const fd = new FormData(); fd.append('action', action);
//       Object.entries(extra).forEach(([k, v]) => fd.append(k, v));
//       if (fileToUpload) fd.append('pic_file', fileToUpload);
//       const res = await fetch(url, { method: 'POST', headers: { 'X-CSRFToken': getCsrfToken() }, body: fd });
//       const ct = res.headers.get('Content-Type') || ''; if (!res.ok) throw new Error(await res.text());
//       return ct.includes('application/json') ? res.json() : res.text();
//     }

//     function renderImageCaptions(pic, onChange, onMutate) {
//       if (!pic.captions) pic.captions = [];
//       const box = document.createElement('div');
//       const list = document.createElement('div');
//       pic.captions.forEach((cap, i) => {
//         const row = document.createElement('div'); row.className = 'para-row';
//         const ta = document.createElement('textarea'); ta.value = cap || ''; ta.placeholder = 'พิมพ์คำอธิบายรูป(ไม่ต้องพิมพ์ จากรูปที่)';
//         ta.addEventListener('input', e => { pic.captions[i] = e.target.value; onChange && onChange(); });
//         row.appendChild(ta); list.appendChild(row);
//       });
//       const add = document.createElement('button'); add.type = 'button'; add.className = 'add-para-btn'; add.textContent = '➕ เพิ่มคำอธิบายรูป';
//       add.addEventListener('click', () => { pic.captions.push(''); onMutate && onMutate(); });
//       const delLast = document.createElement('button'); delLast.type = 'button'; delLast.className = 'del-para-btn danger'; delLast.textContent = 'ลบคำอธิบายล่าสุด';
//       delLast.addEventListener('click', () => { if (pic.captions.length > 0) { pic.captions.pop(); onMutate && onMutate(); } });
//       box.appendChild(list); box.appendChild(add); box.appendChild(delLast);
//       return box;
//     }

//     function renderPicturesBox(sectionObj, secIndex, pathArr) {
//       // node รูปผูกกับหัวข้อย่อยเท่านั้น ถ้า path ว่างก็ไม่แสดงกล่อง
//       if (!pathArr || pathArr.length === 0) return document.createElement('div');

//       const box = document.createElement('div');
//       box.className = 'pics-box';

//       const node = getNodeByPath(sectionObj, pathArr);
//       if (!node.pictures) node.pictures = [];

//       const nodeNo = buildNodeNumber(sectionObj.title_no, pathArr);
//       const key = secIndex + '|' + pathArr.join('.');

//       // หัวกล่อง
//       const head = document.createElement('div');
//       head.className = 'pics-head';
//       head.textContent = 'รูปภาพของหัวข้อ ' + nodeNo;
//       box.appendChild(head);

//       // ---------- แถวเพิ่มรูป + พรีวิว ----------
//       const addRow = document.createElement('div');
//       addRow.className = 'pics-add-row';

//       const caption = document.createElement('input');
//       caption.type = 'text';
//       caption.className = 'pic-caption-input';
//       caption.placeholder = 'ชื่อรูป (เช่น แผนภาพระบบ)';

//       const pick = document.createElement('button');
//       pick.type = 'button';
//       pick.className = 'mini-btn select-btn';
//       pick.textContent = 'เลือกรูป…';

//       const addBtn = document.createElement('button');
//       addBtn.type = 'button';
//       addBtn.className = 'mini-btn';
//       addBtn.textContent = 'เพิ่มรูป';

//       const label = document.createElement('div');
//       label.style.fontSize = '12px';
//       label.style.color = '#6b7280';

//       const file = document.createElement('input');
//       file.type = 'file';
//       file.accept = 'image/*';
//       file.style.display = 'none';

//       // พรีวิว 128x128 ตอนเลือกไฟล์
//       const previewWrapper = document.createElement('div');
//       previewWrapper.className = 'pic-preview-wrapper';
//       previewWrapper.style.marginTop = '8px';

//       const previewTitle = document.createElement('div');
//       previewTitle.textContent = 'พรีวิวรูป';
//       previewTitle.style.fontSize = '12px';
//       previewTitle.style.color = '#6b7280';

//       const previewImg = document.createElement('img');
//       previewImg.className = 'pic-preview-img';
//       previewImg.style.display = 'none';
//       previewImg.style.width = '128px';
//       previewImg.style.height = '128px';
//       previewImg.style.objectFit = 'cover';
//       previewImg.style.border = '1px solid #e5e7eb';
//       previewImg.style.borderRadius = '4px';

//       previewWrapper.appendChild(previewTitle);
//       previewWrapper.appendChild(previewImg);

//       pick.addEventListener('click', () => file.click());

//       file.addEventListener('change', () => {
//         if (file.files && file.files.length > 0) {
//           const f = file.files[0];
//           pendingFiles[key] = f;
//           label.textContent = 'ไฟล์: ' + f.name;

//           // พรีวิว
//           const reader = new FileReader();
//           reader.onload = (e) => {
//             previewImg.src = e.target.result;
//             previewImg.style.display = 'block';
//           };
//           reader.readAsDataURL(f);
//         } else {
//           delete pendingFiles[key];
//           label.textContent = '';
//           previewImg.src = '';
//           previewImg.style.display = 'none';
//         }
//       });

//       addBtn.addEventListener('click', async () => {
//         const name = (caption.value || '').trim();
//         const f = pendingFiles[key];

//         if (!name) { alertBox.show('กรุณากรอกคำอธิบายรูป', 'warning'); return; }
//         if (!f) { alertBox.show('ยังไม่ได้เลือกรูป', 'warning'); return; }

//         try {
//           // 1. ส่งไปเช็คที่ Server ว่าไฟล์ผ่านเกณฑ์ไหม
//           const res = await postAction('add_picture', {}, f);

//           if (res.status === 'ok') {
//             const picNo = firstFreePicNo('2');
            
//             // 2. เก็บไฟล์จริงลง masterFileStore
//             masterFileStore[f.name] = f;

//             // 3. สร้าง Block รูปภาพด้วย URL ชั่วคราว (ObjectURL)
//             const pushed = {
//                 "pic_no": picNo,
//                 "pic_name": name,
//                 "temp_filename": f.name, // เก็บไว้เพื่อแมปตอน Save
//                 "pic_url": URL.createObjectURL(f), 
//                 "captions": []
//             };

//             node.pictures.push(pushed);
            
//             // ล้างฟอร์ม
//             caption.value = ''; label.textContent = ''; previewImg.src = '';
//             previewImg.style.display = 'none'; file.value = '';
//             delete pendingFiles[key];

//             renderList();
//             syncSectionsHidden();
//             alertBox.show('เพิ่มรูปเข้ารอการบันทึกสำเร็จ', 'success');
//           }
//         } catch (e) {
//           alertBox.show('ตรวจสอบไฟล์ไม่สำเร็จ: ' + e.message, 'error');
//         }
//       });

//       addRow.appendChild(caption);
//       addRow.appendChild(pick);
//       addRow.appendChild(addBtn);
//       addRow.appendChild(label);
//       addRow.appendChild(previewWrapper);
//       addRow.appendChild(file);
//       box.appendChild(addRow);

//       // ---------- รายการรูป + thumbnail ----------
//       const list = document.createElement('div');
//       list.className = 'pic-list';

//       function renderList() {
//         list.innerHTML = '';

//         const arr = (node.pictures || []);
//         if (arr.length === 0) {
//           const d = document.createElement('div');
//           d.className = 'pic-item';
//           d.style.borderStyle = 'dashed';
//           d.textContent = 'ยังไม่มีรูปในหัวข้อนี้';
//           list.appendChild(d);
//           return;
//         }

//         // เรียงลำดับตาม pic_no
//         arr.sort(
//           (a, b) =>
//             parseSeqFromPicNo(normalizePicNo(a.pic_no)) -
//             parseSeqFromPicNo(normalizePicNo(b.pic_no))
//         );

//         arr.forEach((p, idx) => {
//           const shown = normalizePicNo(p.pic_no);

//           const item = document.createElement('div');
//           item.className = 'pic-item';

//           // thumbnail 128x128
//           const thumb = document.createElement('img');
//           thumb.className = 'pic-thumb';
//           thumb.style.width = '128px';
//           thumb.style.height = '128px';
//           thumb.style.objectFit = 'cover';
//           thumb.style.border = '1px solid #e5e7eb';
//           thumb.style.borderRadius = '4px';
//           thumb.style.marginRight = '12px';

//           if (p.pic_url) {
//             thumb.src = p.pic_url;
//           } else if (p.pic_path) {
//             thumb.src = PICTURE_BASE_URL + p.pic_path;
//           } else {
//             thumb.style.display = 'none';
//           }

//           const main = document.createElement('div');
//           main.className = 'pic-main';
//           main.innerHTML =
//             '<strong>ภาพที่ ' +
//             (shown || '-') +
//             '</strong> : ' +
//             (p.pic_name || '') +
//             (p.pic_path
//               ? '<div class="pic-path">' + p.pic_path + '</div>'
//               : '');

//           const topRow = document.createElement('div');
//           topRow.className = 'pic-top-row';
//           topRow.style.display = 'flex';
//           topRow.style.alignItems = 'flex-start';

//           topRow.appendChild(thumb);
//           topRow.appendChild(main);

//           // ย่อหน้าอธิบายใต้รูป (ใช้ logic เดิม)
//           const captionsBox = renderImageCaptions(
//             p,
//             () => syncSectionsHidden(),
//             () => { renderList(); syncSectionsHidden(); }
//           );
//           captionsBox.style.marginTop = '8px';

//           const del = document.createElement('button');
//           del.type = 'button';
//           del.className = 'del-para-btn danger';
//           del.textContent = 'ลบรูป';
//           del.style.marginTop = '8px';
//           del.addEventListener('click', () => {
//             if (!confirm('ยืนยันลบรูปหมายเลข ' + (shown || '-'))) return;
//             node.pictures.splice(idx, 1);
//             renderList();
//             syncSectionsHidden();
//           });

//           item.appendChild(topRow);
//           item.appendChild(captionsBox);
//           item.appendChild(del);

//           list.appendChild(item);
//         });
//       }

//       renderList();
//       box.appendChild(list);
//       return box;
//     }


//     function renderParagraphs(arr, onChange, onMutate) {
//       const wrap = document.createElement('div');
//       arr.forEach((txt, idx) => {
//         const row = document.createElement('div'); row.className = 'para-row';
//         const ta = document.createElement('textarea'); ta.value = txt || ''; ta.placeholder = 'พิมพ์คำอธิบาย...';
//         ta.addEventListener('input', e => { arr[idx] = e.target.value; onChange && onChange(); });
//         const del = document.createElement('button'); del.type = 'button'; del.className = 'del-para-btn danger'; del.textContent = 'ลบ';
//         del.addEventListener('click', () => { arr.splice(idx, 1); onMutate && onMutate(); });
//         row.appendChild(ta); row.appendChild(del); wrap.appendChild(row);
//       });
//       const add = document.createElement('button'); add.type = 'button'; add.className = 'add-para-btn'; add.textContent = '➕ เพิ่มย่อหน้า';
//       add.addEventListener('click', () => { arr.push(''); onMutate && onMutate(); });
//       wrap.appendChild(add);
//       return wrap;
//     }

//     function renderNode(sectionObj, secIndex, nodeObj, pathArr) {
//       const wrap = document.createElement('div');
//       wrap.className = 'node-card';

//       // คำนวณ level + หมายเลขที่ใช้แสดง
//       const level = getNodeLevel(sectionObj, pathArr);
//       const nodeNoDisplay = getNodeDisplayNo(sectionObj, pathArr);

//       const top = document.createElement('div');
//       top.className = 'node-top-row';

//       const badge = document.createElement('div');
//       badge.className = 'node-no-badge';
//       badge.textContent = nodeNoDisplay;

//       const title = document.createElement('textarea');
//       title.className = 'node-title-textarea';
//       title.placeholder = 'พิมพ์ชื่อหัวข้อย่อย…';
//       title.value = nodeObj.text || '';
//       // แก้ event เป็น input (ของเดิมใช้ 'textarea' ซึ่งไม่ถูก)
//       title.addEventListener('input', e => {
//         nodeObj.text = e.target.value;
//         syncSectionsHidden();
//       });

//       const ctr = document.createElement('div');
//       ctr.className = 'node-controls';

//       const delNode = document.createElement('button');
//       delNode.type = 'button';
//       delNode.className = 'mini-btn danger';
//       delNode.textContent = 'ลบหัวข้อ ' + nodeNoDisplay;
//       delNode.addEventListener('click', () => {
//         if (!confirm('ยืนยันลบหัวข้อ ' + nodeNoDisplay + ' ?')) return;
//         const ok = removeNodeByPath(sectionObj, pathArr);
//         if (ok) {
//           redrawSections();
//         } else {
//           alertBox.show('ลบหัวข้อไม่สำเร็จ', 'error');
//         }
//       });

//       ctr.appendChild(delNode);
//       top.appendChild(badge);
//       top.appendChild(title);
//       top.appendChild(ctr);
//       wrap.appendChild(top);

//       // ย่อหน้าของ node
//       if (nodeObj.paragraphs && nodeObj.paragraphs.length) {
//         wrap.appendChild(
//           renderParagraphs(
//             nodeObj.paragraphs,
//             () => syncSectionsHidden(),
//             () => { redrawSections(); }
//           )
//         );
//       } else {
//         const btn = document.createElement('button');
//         btn.type = 'button';
//         btn.className = 'mini-btn';
//         btn.textContent = '➕ เพิ่มย่อหน้า';
//         btn.style.marginBottom = '12px';
//         btn.addEventListener('click', () => {
//           if (!nodeObj.paragraphs) nodeObj.paragraphs = [];
//           nodeObj.paragraphs.push('');
//           redrawSections();
//         });
//         wrap.appendChild(btn);
//       }

//       // กล่องรูปภาพของ node นี้
//       const pics = renderPicturesBox(sectionObj, secIndex, pathArr);
//       pics.style.marginTop = '12px';
//       wrap.appendChild(pics);

//       // children (หัวข้อย่อยลึกลงไป)
//       const children = document.createElement('div');
//       children.className = 'children-block';
//       (nodeObj.children || []).forEach((ch, i) => {
//         children.appendChild(
//           renderNode(sectionObj, secIndex, ch, [...pathArr, i])
//         );
//       });
//       wrap.appendChild(children);

//       // ปุ่มเพิ่มหัวข้อย่อยถัดไป
//       // เงื่อนไข: อนุญาตเพิ่มลูกเฉพาะถ้า level < 5
//       if (level < 5) {
//         const childrenCount = nodeObj.children?.length || 0;
//         const nextChildLabel = getNextChildLabel(
//           sectionObj,
//           pathArr,
//           level,
//           childrenCount
//         );

//         const addChild = document.createElement('button');
//         addChild.type = 'button';
//         addChild.className = 'mini-btn';

//         // ถ้าได้ label ว่าง แสดงเป็น "เพิ่มหัวข้อย่อยถัดไป"เฉยๆ
//         addChild.textContent = nextChildLabel
//           ? ('➕ เพิ่มหัวข้อ ' + nextChildLabel)
//           : '➕ เพิ่มหัวข้อ';

//         addChild.addEventListener('click', () => {
//           if (!nodeObj.children) nodeObj.children = [];
//           nodeObj.children.push(makeNode());
//           redrawSections();
//         });

//         wrap.appendChild(addChild);
//       }
//       // ถ้า level >= 5 จะไม่มีปุ่มเพิ่มหัวข้อย่อย → เป็น level ลึกสุดแล้ว

//       return wrap;
//     }


//     function renderSectionTree(sectionObj, secIndex) {
//       const tree = document.createElement('div'); tree.className = 'tree-wrap';
//       (sectionObj.items || []).forEach((node, idx) => { tree.appendChild(renderNode(sectionObj, secIndex, node, [idx])); });

//       const addRoot = document.createElement('button'); addRoot.type = 'button'; addRoot.className = 'mini-btn';
//       const nextRootNo = sectionObj.title_no + '.' + ((sectionObj.items?.length || 0) + 1);
//       addRoot.textContent = '➕ เพิ่มหัวข้อ ' + nextRootNo;
//       addRoot.addEventListener('click', () => { if (!sectionObj.items) sectionObj.items = []; sectionObj.items.push(makeNode()); redrawSections(); });

//       tree.appendChild(addRoot);
//       return tree;
//     }

//     function renderSectionCard(sectionObj, secIndex) {
//       const card = document.createElement('div'); card.className = 'chapter-section-card';

//       const head = document.createElement('div'); head.className = 'chapter-head-row';
//       const badge = document.createElement('div'); badge.className = 'badge-no'; badge.textContent = sectionObj.title_no;
//       const title = document.createElement('input'); title.type = 'text'; title.className = 'chapter-title-input'; title.placeholder = 'ชื่อหัวข้อหลัก เช่น แนวคิดและทฤษฎีที่เกี่ยวข้อง'; title.value = sectionObj.title || '';
//       title.addEventListener('input', e => { sectionObj.title = e.target.value; syncSectionsHidden(); });
//       const del = document.createElement('button'); del.type = 'button'; del.className = 'mini-btn danger'; del.style.marginLeft = 'auto'; del.textContent = 'ลบหัวข้อ';
//       del.addEventListener('click', () => { if (!confirm('ยืนยันลบหัวข้อหลัก ' + sectionObj.title_no + ' ?')) return; sectionsState.splice(secIndex, 1); redrawSections(); });

//       head.appendChild(badge); head.appendChild(title); head.appendChild(del);
//       card.appendChild(head);

//       const overview = document.createElement('div'); overview.className = 'overview-block';
//       const label = document.createElement('div'); label.className = 'overview-label'; label.textContent = 'อธิบายหัวข้อนี้ (หากต้องการ)';
//       overview.appendChild(label);
//       if (!sectionObj.body_paragraphs) sectionObj.body_paragraphs = [];
//       overview.appendChild(renderParagraphs(sectionObj.body_paragraphs, () => syncSectionsHidden(), () => { redrawSections(); }));
//       card.appendChild(overview);

//       card.appendChild(renderSectionTree(sectionObj, secIndex));
//       return card;
//     }

//     /* ---------- ใหม่: รีเซ็ตหมายเลขหัวข้อหลักตามลำดับใน sectionsState ---------- */
//     function renumberSections(chapterNo = '2') {
//       sectionsState.forEach((sec, i) => { sec.title_no = chapterNo + '.' + (i + 1); });
//     }

//     /* ---------- รีเซ็ตหมายเลขรูปทั้งบทที่ 2 ---------- */
//     // เดินรูปใน section เดียว (รูปใน section.pictures และรูปใน node ต่าง ๆ)
//     function renumberPicturesInSection(sectionObj, chapterNo, state) {
//       function touchPictures(arr) {
//         (arr || []).forEach(p => {
//           p.pic_no = chapterNo + '-' + state.seq;
//           state.seq += 1;
//         });
//       }

//       // รูปที่ผูกกับหัวข้อหลัก (ถ้ามี)
//       touchPictures(sectionObj.pictures);

//       // รูปที่ผูกกับ node ต่าง ๆ
//       (sectionObj.items || []).forEach(function walk(node) {
//         touchPictures(node.pictures);
//         (node.children || []).forEach(walk);
//       });
//     }

//     // ฟังก์ชันหลัก: รีเซ็ตรูปทั้งบท
//     function renumberChapterPictures(chapterNo = '2') {
//       const state = { seq: 1 }; // เริ่มนับจาก 2-1

//       sectionsState.forEach(sec => {
//         renumberPicturesInSection(sec, chapterNo, state);
//       });

//       syncSectionsHidden();
//       redrawSections();
//       alertBox.show('รีเซ็ตลำดับรูปทั้งบทที่ ' + chapterNo + ' เรียบร้อยแล้ว', 'success');
//     }


//     function redrawSections() {
//       const cont = qs('sections-container'); cont.innerHTML = '';
//       if (!sectionsState.length) { cont.className = ''; refreshAddSectionButton(); return; }

//       renumberSections('2'); /* <-- เรียกทุกครั้งก่อนเรนเดอร์ เพื่อแก้เลขค้างหลังลบ/แทรก */

//       cont.className = 'chapter2-sections-wrapper';
//       sectionsState.forEach((s, i) => cont.appendChild(renderSectionCard(s, i)));
//       syncSectionsHidden();
//       refreshAddSectionButton();
//     }

//     /* init */
//     document.addEventListener('DOMContentLoaded', () => {
//       const pre = getJsonScript('chapter2-data');
//       if (pre && Array.isArray(pre) && pre.length) {
//         const remapPic = p => ({
//           ...p,
//           pic_no: normalizePicNo(p.pic_no),
//           captions: Array.isArray(p.captions) ? p.captions : []
//         });
//         const remapNode = n => ({
//           text: n.text || '',
//           paragraphs: Array.isArray(n.paragraphs) ? n.paragraphs.slice() : [],
//           pictures: Array.isArray(n.pictures) ? n.pictures.map(remapPic) : [],
//           captions: [],
//           children: Array.isArray(n.children) ? n.children.map(remapNode) : []
//         });
//         sectionsState = pre.map(sec => ({
//           title_no: sec.title_no || '',
//           title: sec.title || '',
//           body_paragraphs: Array.isArray(sec.body_paragraphs) ? sec.body_paragraphs.slice() : [],
//           pictures: Array.isArray(sec.pictures) ? sec.pictures.map(remapPic) : [],
//           items: Array.isArray(sec.items) ? sec.items.map(remapNode) : []
//         }));
//       }
//       redrawSections();

//       const btnAdd = qs('btnAddSection');
//       if (btnAdd) {
//         btnAdd.addEventListener('click', () => {
//           const no = getNextSectionNumber();
//           sectionsState.push(makeSection(no, ''));
//           redrawSections();
//         });
//       }

//       // >>> ปุ่มใหม่: รีเซ็ตลำดับรูปทั้งบทที่ 2
//       const btnResetPics = qs('btnResetPictures');
//       if (btnResetPics) {
//         btnResetPics.addEventListener('click', () => {
//           if (!sectionsState.length) {
//             alertBox.show('ยังไม่มีข้อมูลหัวข้อในบทที่ 2', 'warning');
//             return;
//           }
//           if (!confirm('ต้องการรีเซ็ตลำดับรูปทั้งหมดในบทที่ 2 ใช่หรือไม่?')) {
//             return;
//           }
//           renumberChapterPictures('2');
//         });
//       }

//       const form = qs('chapter2Form');
//       if (form) {
//         form.addEventListener('submit', async (e) => {
//           e.preventDefault(); // หยุดการส่งแบบปกติเพื่อใช้ FormData
          
//           form.querySelectorAll('textarea').forEach(ta => {
//             ta.value = ta.value.replace(/\r?\n/g, ' ').replace(/\s+/g, ' ').trim();
//           });
//           syncIntroHidden();
//           syncSectionsHidden();

//           // สร้าง FormData จากฟอร์มเดิม
//           const fd = new FormData(form);
//           fd.append('action', 'save');
          
//           // แนบรูปภาพทั้งหมดที่ค้างอยู่ใน masterFileStore ไปด้วย
//           Object.values(masterFileStore).forEach(file => {
//             fd.append('pic_files', file);
//           });

//           try {
//             alertBox.show('กำลังบันทึกและอัปโหลดรูปภาพ...', 'info', 0);
//             const res = await fetch(window.location.href, {
//               method: 'POST',
//               headers: { 'X-CSRFToken': getCsrfToken() },
//               body: fd
//             });
            
//             if (res.ok) { window.location.reload(); } 
//             else { alertBox.show('เกิดข้อผิดพลาดในการบันทึก', 'error'); }
//           } catch (err) {
//             alertBox.show('ไม่สามารถเชื่อมต่อเซิร์ฟเวอร์ได้', 'error');
//           }
//         });
//       }
//     });



/* chapter_2.js - Full Version with Unsaved Changes Warning */

/* chapter_2.js - Full Version with Smart Unsaved Changes Warning */

/* ---------- Unsaved Changes Tracker ---------- */
let isDirty = false;
let isInitializing = true; // ใช้ป้องกันการแจ้งเตือนตอนโหลดข้อมูลเดิมมาแสดง

function markDirty() {
    if (isInitializing) return; // ถ้ากำลังโหลดข้อมูลครั้งแรก ไม่ต้องนับว่ามีการแก้ไข
    isDirty = true;
}

function markClean() {
    isDirty = false;
}

// 1. ดักจับการปิด Browser หรือ Refresh หน้าจอ
window.addEventListener('beforeunload', (e) => {
    if (isDirty) {
        e.preventDefault();
        e.returnValue = ''; // แสดง Popup มาตรฐานของ Browser
    }
});

// 2. ดักจับการคลิกลิงก์ภายในเว็บเพื่อไปหน้าอื่น
document.addEventListener('click', (e) => {
    const link = e.target.closest('a');
    if (link && isDirty) {
        // ยกเว้นลิงก์ที่เป็นคำสั่ง JS, ลิงก์ภายในหน้าเดียว (#), หรือเปิด Tab ใหม่
        if (!link.href || 
            link.href.startsWith('javascript') || 
            link.href.includes('#') || 
            link.getAttribute('target') === '_blank') return;
        
        const confirmLeave = confirm("⚠️ ข้อมูลที่แก้ไขยังไม่ได้บันทึก ต้องการออกจากหน้านี้ใช่หรือไม่?");
        if (!confirmLeave) {
            e.preventDefault();
        }
    }
}, true);

/* ---------- CSRF / alerts ---------- */
function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue || '';
}

function getCsrfToken() { return getCookie('csrftoken'); }

const alertBox = (() => {
    const el = () => document.getElementById('alert-box');
    function show(msg, type = 'info', t = 3000) {
        const b = el();
        if (!b) return;
        b.textContent = msg;
        b.className = 'show';
        b.classList.remove('success', 'error', 'warning');
        if (type) b.classList.add(type);
        if (t) {
            setTimeout(() => {
                if (b.textContent === msg) {
                    b.textContent = '';
                    b.className = '';
                }
            }, t);
        }
    }
    return { show };
})();

/* ---------- helpers / store ---------- */
function getJsonScript(id) { const el = document.getElementById(id); if (!el) return null; try { return JSON.parse(el.textContent); } catch (e) { return null; } }
function qs(id) { return document.getElementById(id); }

const masterFileStore = {}; 
const PICTURE_BASE_URL = '/media/';

/* ================= บทนำ ================= */
let introData = { paragraphs: [], subnodes: [] };
function syncIntroHidden() { 
    const h = qs('intro_body'); 
    if (h) h.value = JSON.stringify(introData); 
    markDirty(); // เรียกใช้ tracker
}

function refreshIntroButtons() {
    const btn = qs('btnAddIntroNode');
    if (btn) {
        const next = ' 2.' + ((introData.subnodes?.length || 0) + 1);
        btn.querySelector('span:last-child').textContent = 'เพิ่มหัวข้อย่อยในบทนำ' + next;
    }
}

function renderIntroParas() {
    const mount = qs('intro-paras'); mount.innerHTML = '';
    if (!introData.paragraphs || introData.paragraphs.length === 0) { mount.className = ''; refreshIntroButtons(); return; }
    mount.className = 'chapter2-sections-wrapper';
    introData.paragraphs.forEach((p, i) => {
        const row = document.createElement('div'); row.className = 'para-row';
        const ta = document.createElement('textarea'); ta.value = p || ''; ta.placeholder = 'พิมพ์คำอธิบาย...';
        ta.addEventListener('input', e => { 
            introData.paragraphs[i] = e.target.value; 
            syncIntroHidden(); 
        });
        const del = document.createElement('button'); del.type = 'button'; del.className = 'del-para-btn danger'; del.textContent = 'ลบ';
        del.addEventListener('click', () => { 
            introData.paragraphs.splice(i, 1); 
            renderIntroParas(); 
        });
        row.appendChild(ta); row.appendChild(del); mount.appendChild(row);
    });
    refreshIntroButtons();
    syncIntroHidden();
}

function renderIntroNodes() {
    const wrap = qs('intro-nodes'); wrap.innerHTML = '';
    if (!introData.subnodes || introData.subnodes.length === 0) { wrap.className = ''; refreshIntroButtons(); return; }
    wrap.className = 'chapter2-sections-wrapper';

    introData.subnodes.forEach((n, idx) => {
        const card = document.createElement('div'); card.className = 'chapter-section-card';
        const head = document.createElement('div'); head.className = 'chapter-head-row';
        const badge = document.createElement('div'); badge.className = 'badge-no'; badge.textContent = '2.' + (idx + 1);
        const title = document.createElement('input'); title.type = 'text'; title.className = 'chapter-title-input'; title.placeholder = 'หัวข้อย่อยของบทนำ'; title.value = n.title || '';
        title.addEventListener('input', e => { n.title = e.target.value; syncIntroHidden(); });
        const del = document.createElement('button'); del.type = 'button'; del.className = 'mini-btn danger'; del.textContent = 'ลบหัวข้อย่อย';
        del.addEventListener('click', () => { 
            introData.subnodes.splice(idx, 1); 
            renderIntroNodes(); 
            syncIntroHidden(); 
        });
        head.appendChild(badge); head.appendChild(title); head.appendChild(del);
        card.appendChild(head);

        const paras = document.createElement('div');
        (n.paragraphs || []).forEach((txt, i) => {
            const row = document.createElement('div'); row.className = 'para-row';
            const ta = document.createElement('textarea'); ta.value = txt || ''; ta.placeholder = 'ย่อหน้าในหัวข้อย่อย...';
            ta.addEventListener('input', e => { n.paragraphs[i] = e.target.value; syncIntroHidden(); });
            const delp = document.createElement('button'); delp.type = 'button'; delp.className = 'del-para-btn danger'; delp.textContent = 'ลบ';
            delp.addEventListener('click', () => { 
                n.paragraphs.splice(i, 1); 
                renderIntroNodes(); 
            });
            row.appendChild(ta); row.appendChild(delp);
            paras.appendChild(row);
        });
        const addp = document.createElement('button'); addp.type = 'button'; addp.className = 'add-para-btn'; addp.textContent = '➕ เพิ่มย่อหน้าในหัวข้อย่อยนี้';
        addp.addEventListener('click', () => { 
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

/* ================= หัวข้อหลัก (2.x) ================= */
function makeNode() { return { text: '', paragraphs: [], pictures: [], captions: [], children: [] }; }
function makeSection(no, title) { return { title_no: no, title, body_paragraphs: [], pictures: [], items: [makeNode()] }; }

let sectionsState = [];
const pendingFiles = {};

function syncSectionsHidden() { 
    const h = qs('sections_json'); 
    if (h) h.value = JSON.stringify(sectionsState); 
    markDirty(); // เรียกใช้ tracker
}

function buildNodeNumber(no, path) { if (!path || path.length === 0) return no; return no + '.' + path.map(i => i + 1).join('.'); }
const THAI_LETTERS = ['ก', 'ข', 'ค', 'ฆ', 'ง', 'จ', 'ฉ', 'ช', 'ซ', 'ฌ', 'ญ', 'ฎ', 'ฏ', 'ฐ', 'ฑ', 'ฒ', 'ณ', 'ด', 'ต', 'ถ', 'ท', 'ธ', 'น', 'บ', 'ป', 'ผ', 'ฝ', 'พ', 'ฟ', 'ภ', 'ม', 'ย', 'ร', 'ล', 'ว', 'ศ', 'ษ', 'ส', 'ห', 'ฬ', 'อ', 'ฮ'];

function indexToThai(idx) { return THAI_LETTERS[idx] || '?'; }
function getNodeLevel(sectionObj, pathArr) { const baseSegs = (sectionObj.title_no || '').split('.').length || 1; return baseSegs + (pathArr?.length || 0) - 1; }
function getNodeDisplayNo(sectionObj, pathArr) { const level = getNodeLevel(sectionObj, pathArr); const numeric = buildNodeNumber(sectionObj.title_no, pathArr); if (level <= 4) return numeric; const idx = pathArr[pathArr.length - 1] || 0; return indexToThai(idx) + ')'; }
function getNextChildLabel(sectionObj, parentPath, parentLevel, childrenCount) { if (parentLevel < 4) { return buildNodeNumber(sectionObj.title_no, [...parentPath, childrenCount]); } if (parentLevel === 4) { return indexToThai(childrenCount) + ')'; } return ''; }
function getNodeByPath(sec, path) { if (path.length === 0) return null; let cur = sec.items[path[0]]; for (let i = 1; i < path.length; i++) { cur = cur.children[path[i]]; } return cur; }
function getNextSectionNumber() { if (sectionsState.length === 0) return '2.1'; const last = sectionsState[sectionsState.length - 1].title_no || '2.1'; const idx = parseInt((last.split('.')[1] || '1'), 10) || 1; return '2.' + (idx + 1); }

function removeNodeByPath(sectionObj, pathArr) {
    if (!Array.isArray(pathArr) || pathArr.length === 0) return false;
    if (pathArr.length === 1) { sectionObj.items.splice(pathArr[0], 1); return true; }
    const parent = getNodeByPath(sectionObj, pathArr.slice(0, -1));
    if (!parent) return false;
    parent.children.splice(pathArr[pathArr.length - 1], 1);
    return true;
}

function normalizePicNo(x) { if (!x) return x; const m = String(x).match(/^(\d+)(?:\.\d+)*-(\d+)$/); return m ? (m[1] + '-' + m[2]) : x; }
function parseSeqFromPicNo(s) { if (!s) return 0; const m = String(s).match(/^(\d+)-(\d+)$/); return m ? parseInt(m[2], 10) : 0; }
function collectChapterPicSeqs(ch) {
    const set = new Set(); function scan(arr) { (arr || []).forEach(p => { const n = normalizePicNo(p && p.pic_no); if (n && String(n).startsWith(ch + '-')) set.add(parseSeqFromPicNo(n)); }); }
    sectionsState.forEach(sec => { scan(sec.pictures); (sec.items || []).forEach(function walk(n) { scan(n.pictures); (n.children || []).forEach(walk); }); });
    return set;
}
function firstFreePicNo(ch) { const used = collectChapterPicSeqs(ch); let i = 1; while (used.has(i)) i++; return ch + '-' + i; }

function refreshAddSectionButton() { const btn = qs('btnAddSection'); if (btn) { btn.querySelector('span:last-child').textContent = 'เพิ่มหัวข้อหลัก ' + getNextSectionNumber(); } }

async function postAction(action, extra = {}, fileToUpload = null) {
    const url = window.location.href;
    const fd = new FormData(); fd.append('action', action);
    Object.entries(extra).forEach(([k, v]) => fd.append(k, v));
    if (fileToUpload) fd.append('pic_file', fileToUpload);
    const res = await fetch(url, { method: 'POST', headers: { 'X-CSRFToken': getCsrfToken() }, body: fd });
    const ct = res.headers.get('Content-Type') || '';
    if (!res.ok) {
        const errText = await res.text();
        try { const errJson = JSON.parse(errText); throw new Error(errJson.message || 'Error'); } catch (e) { throw new Error(errText); }
    }
    return ct.includes('application/json') ? res.json() : res.text();
}

function renderImageCaptions(pic, onChange, onMutate) {
    if (!pic.captions) pic.captions = [];
    const box = document.createElement('div');
    const list = document.createElement('div');
    pic.captions.forEach((cap, i) => {
        const row = document.createElement('div'); row.className = 'para-row';
        const ta = document.createElement('textarea'); ta.value = cap || ''; ta.placeholder = 'พิมพ์คำอธิบายรูป(ไม่ต้องพิมพ์ จากรูปที่)';
        ta.addEventListener('input', e => { pic.captions[i] = e.target.value; onChange && onChange(); });
        row.appendChild(ta); list.appendChild(row);
    });
    const add = document.createElement('button'); add.type = 'button'; add.className = 'add-para-btn'; add.textContent = '➕ เพิ่มคำอธิบายรูป';
    add.addEventListener('click', () => { pic.captions.push(''); onMutate && onMutate(); });
    const delLast = document.createElement('button'); delLast.type = 'button'; delLast.className = 'del-para-btn danger'; delLast.textContent = 'ลบคำอธิบายล่าสุด';
    delLast.addEventListener('click', () => { if (pic.captions.length > 0) { pic.captions.pop(); onMutate && onMutate(); } });
    box.appendChild(list); box.appendChild(add); box.appendChild(delLast);
    return box;
}

function renderPicturesBox(sectionObj, secIndex, pathArr) {
    if (!pathArr || pathArr.length === 0) return document.createElement('div');
    const box = document.createElement('div'); box.className = 'pics-box';
    const node = getNodeByPath(sectionObj, pathArr);
    if (!node.pictures) node.pictures = [];
    const nodeNo = buildNodeNumber(sectionObj.title_no, pathArr);
    const key = secIndex + '|' + pathArr.join('.');

    const head = document.createElement('div'); head.className = 'pics-head'; head.textContent = 'รูปภาพของหัวข้อ ' + nodeNo;
    box.appendChild(head);

    const addRow = document.createElement('div'); addRow.className = 'pics-add-row';
    const caption = document.createElement('input'); caption.type = 'text'; caption.className = 'pic-caption-input'; caption.placeholder = 'ชื่อรูป (เช่น แผนภาพระบบ)';
    const pick = document.createElement('button'); pick.type = 'button'; pick.className = 'mini-btn select-btn'; pick.textContent = 'เลือกรูป…';
    const addBtn = document.createElement('button'); addBtn.type = 'button'; addBtn.className = 'mini-btn'; addBtn.textContent = 'เพิ่มรูป';
    const label = document.createElement('div'); label.style.fontSize = '12px'; label.style.color = '#6b7280';
    const file = document.createElement('input'); file.type = 'file'; file.accept = 'image/*'; file.style.display = 'none';

    const previewWrapper = document.createElement('div'); previewWrapper.className = 'pic-preview-wrapper'; previewWrapper.style.marginTop = '8px';
    const previewImg = document.createElement('img'); previewImg.className = 'pic-preview-img'; previewImg.style.display = 'none'; previewImg.style.width = '128px'; previewImg.style.height = '128px'; previewImg.style.objectFit = 'cover'; previewImg.style.border = '1px solid #e5e7eb'; previewImg.style.borderRadius = '4px';
    previewWrapper.appendChild(previewImg);

    pick.addEventListener('click', () => file.click());
    file.addEventListener('change', () => {
        if (file.files && file.files.length > 0) {
            const f = file.files[0]; pendingFiles[key] = f; label.textContent = 'ไฟล์: ' + f.name;
            const reader = new FileReader(); reader.onload = (e) => { previewImg.src = e.target.result; previewImg.style.display = 'block'; }; reader.readAsDataURL(f);
        } else { delete pendingFiles[key]; label.textContent = ''; previewImg.src = ''; previewImg.style.display = 'none'; }
    });

    addBtn.addEventListener('click', async () => {
        const name = (caption.value || '').trim(); const f = pendingFiles[key];
        if (!name) { alertBox.show('กรุณากรอกคำอธิบายรูป', 'warning'); return; }
        if (!f) { alertBox.show('ยังไม่ได้เลือกรูป', 'warning'); return; }

        try {
            alertBox.show('กำลังตรวจสอบไฟล์...', 'info', 0);
            const res = await postAction('add_picture', {}, f);

            if (res.status === 'ok') {
                const picNo = firstFreePicNo('2');
                masterFileStore[f.name] = f; 

                const pushed = {
                    "type": "picture",
                    "pic_no": picNo,
                    "pic_name": name,
                    "temp_filename": f.name,
                    "pic_url": URL.createObjectURL(f), 
                    "captions": [],
                };
                node.pictures.push(pushed);
                caption.value = ''; label.textContent = ''; previewImg.style.display = 'none'; file.value = ''; delete pendingFiles[key];
                renderList(); 
                syncSectionsHidden(); 
                alertBox.show('เพิ่มรูปเข้ารอการบันทึกสำเร็จ', 'success');
            }
        } catch (e) { alertBox.show('Error: ' + e.message, 'error'); }
    });

    addRow.appendChild(caption); addRow.appendChild(pick); addRow.appendChild(addBtn); addRow.appendChild(label); addRow.appendChild(previewWrapper); addRow.appendChild(file);
    box.appendChild(addRow);
    const list = document.createElement('div'); list.className = 'pic-list';

    function renderList() {
        list.innerHTML = '';
        const arr = (node.pictures || []);
        if (arr.length === 0) { const d = document.createElement('div'); d.className = 'pic-item'; d.style.borderStyle = 'dashed'; d.textContent = 'ยังไม่มีรูปในหัวข้อนี้'; list.appendChild(d); return; }
        arr.forEach((p, idx) => {
            const shown = normalizePicNo(p.pic_no);
            const item = document.createElement('div'); item.className = 'pic-item';
            const thumb = document.createElement('img'); thumb.className = 'pic-thumb'; thumb.style.width = '128px'; thumb.style.height = '128px'; thumb.style.objectFit = 'cover'; thumb.style.border = '1px solid #e5e7eb'; thumb.style.borderRadius = '4px'; thumb.style.marginRight = '12px';
            thumb.src = p.pic_url || (p.pic_path ? PICTURE_BASE_URL + p.pic_path : ''); 

            const main = document.createElement('div'); main.className = 'pic-main'; 
            const pathInfo = p.temp_filename 
                ? '<div class="pic-path" style="color:var(--primary)">(รอกดบันทึกเพื่ออัปโหลด)</div>' 
                : `<div class="pic-path">${p.pic_path || ''}</div>`;
            
            main.innerHTML = '<strong>ภาพที่ ' + (shown || '-') + '</strong> : ' + (p.pic_name || '') + pathInfo;

            const topRow = document.createElement('div'); topRow.className = 'pic-top-row'; topRow.style.display = 'flex'; topRow.style.alignItems = 'flex-start';
            topRow.appendChild(thumb); topRow.appendChild(main);
            const captionsBox = renderImageCaptions(p, () => syncSectionsHidden(), () => { renderList(); syncSectionsHidden(); });
            const del = document.createElement('button'); del.type = 'button'; del.className = 'del-para-btn danger'; del.textContent = 'ลบรูป';
            del.addEventListener('click', () => { if (!confirm('ยืนยันลบรูป?')) return; if(p.temp_filename) delete masterFileStore[p.temp_filename]; node.pictures.splice(idx, 1); renderList(); syncSectionsHidden(); });
            item.appendChild(topRow); item.appendChild(captionsBox); item.appendChild(del);
            list.appendChild(item);
        });
    }
    renderList(); box.appendChild(list); return box;
}

function renderParagraphs(arr, onChange, onMutate) {
    const wrap = document.createElement('div');
    arr.forEach((txt, idx) => {
        const row = document.createElement('div'); row.className = 'para-row';
        const ta = document.createElement('textarea'); ta.value = txt || ''; ta.placeholder = 'พิมพ์คำอธิบาย...';
        ta.addEventListener('input', e => { arr[idx] = e.target.value; onChange && onChange(); });
        const del = document.createElement('button'); del.type = 'button'; del.className = 'del-para-btn danger'; del.textContent = 'ลบ';
        del.addEventListener('click', () => { arr.splice(idx, 1); onMutate && onMutate(); });
        row.appendChild(ta); row.appendChild(del); wrap.appendChild(row);
    });
    const add = document.createElement('button'); add.type = 'button'; add.className = 'add-para-btn'; add.textContent = '➕ เพิ่มย่อหน้า';
    add.addEventListener('click', () => { arr.push(''); onMutate && onMutate(); });
    wrap.appendChild(add); return wrap;
}

function renderNode(sectionObj, secIndex, nodeObj, pathArr) {
    const wrap = document.createElement('div'); wrap.className = 'node-card';
    const level = getNodeLevel(sectionObj, pathArr); const nodeNoDisplay = getNodeDisplayNo(sectionObj, pathArr);
    const top = document.createElement('div'); top.className = 'node-top-row';
    const badge = document.createElement('div'); badge.className = 'node-no-badge'; badge.textContent = nodeNoDisplay;
    const title = document.createElement('textarea'); title.className = 'node-title-textarea'; title.placeholder = 'พิมพ์ชื่อหัวข้อย่อย…'; title.value = nodeObj.text || '';
    title.addEventListener('input', e => { nodeObj.text = e.target.value; syncSectionsHidden(); });
    const ctr = document.createElement('div'); ctr.className = 'node-controls';
    const delNode = document.createElement('button'); delNode.type = 'button'; delNode.className = 'mini-btn danger'; delNode.textContent = 'ลบหัวข้อ ' + nodeNoDisplay;
    delNode.addEventListener('click', () => { if (!confirm('ยืนยันลบหัวข้อ?')) return; if (removeNodeByPath(sectionObj, pathArr)) redrawSections(); });
    ctr.appendChild(delNode); top.appendChild(badge); top.appendChild(title); top.appendChild(ctr); wrap.appendChild(top);
    if (nodeObj.paragraphs && nodeObj.paragraphs.length) { wrap.appendChild(renderParagraphs(nodeObj.paragraphs, () => syncSectionsHidden(), () => redrawSections())); } else {
        const btn = document.createElement('button'); btn.type = 'button'; btn.className = 'mini-btn'; btn.textContent = '➕ เพิ่มย่อหน้า'; btn.addEventListener('click', () => { if (!nodeObj.paragraphs) nodeObj.paragraphs = []; nodeObj.paragraphs.push(''); redrawSections(); }); wrap.appendChild(btn);
    }
    wrap.appendChild(renderPicturesBox(sectionObj, secIndex, pathArr));
    const children = document.createElement('div'); children.className = 'children-block';
    (nodeObj.children || []).forEach((ch, i) => children.appendChild(renderNode(sectionObj, secIndex, ch, [...pathArr, i])));
    wrap.appendChild(children);
    if (level < 5) {
        const childrenCount = nodeObj.children?.length || 0; const nextChildLabel = getNextChildLabel(sectionObj, pathArr, level, childrenCount);
        const addChild = document.createElement('button'); addChild.type = 'button'; addChild.className = 'mini-btn'; addChild.textContent = nextChildLabel ? ('➕ เพิ่มหัวข้อ ' + nextChildLabel) : '➕ เพิ่มหัวข้อ';
        addChild.addEventListener('click', () => { if (!nodeObj.children) nodeObj.children = []; nodeObj.children.push(makeNode()); redrawSections(); }); wrap.appendChild(addChild);
    }
    return wrap;
}

function renderSectionTree(sectionObj, secIndex) {
    const tree = document.createElement('div'); tree.className = 'tree-wrap';
    (sectionObj.items || []).forEach((node, idx) => tree.appendChild(renderNode(sectionObj, secIndex, node, [idx])));
    const addRoot = document.createElement('button'); addRoot.type = 'button'; addRoot.className = 'mini-btn';
    const nextRootNo = sectionObj.title_no + '.' + ((sectionObj.items?.length || 0) + 1);
    addRoot.textContent = '➕ เพิ่มหัวข้อ ' + nextRootNo;
    addRoot.addEventListener('click', () => { if (!sectionObj.items) sectionObj.items = []; sectionObj.items.push(makeNode()); redrawSections(); });
    tree.appendChild(addRoot); return tree;
}

function renderSectionCard(sectionObj, secIndex) {
    const card = document.createElement('div'); card.className = 'chapter-section-card';
    const head = document.createElement('div'); head.className = 'chapter-head-row';
    const badge = document.createElement('div'); badge.className = 'badge-no'; badge.textContent = sectionObj.title_no;
    const title = document.createElement('input'); title.type = 'text'; title.className = 'chapter-title-input'; title.placeholder = 'ชื่อหัวข้อหลัก…'; title.value = sectionObj.title || '';
    title.addEventListener('input', e => { sectionObj.title = e.target.value; syncSectionsHidden(); });
    const del = document.createElement('button'); del.type = 'button'; del.className = 'mini-btn danger'; del.style.marginLeft = 'auto'; del.textContent = 'ลบหัวข้อ';
    del.addEventListener('click', () => { if (!confirm('ลบหัวข้อหลัก?')) return; sectionsState.splice(secIndex, 1); redrawSections(); });
    head.appendChild(badge); head.appendChild(title); head.appendChild(del); card.appendChild(head);
    const overview = document.createElement('div'); overview.className = 'overview-block';
    if (!sectionObj.body_paragraphs) sectionObj.body_paragraphs = [];
    overview.appendChild(renderParagraphs(sectionObj.body_paragraphs, () => syncSectionsHidden(), () => redrawSections()));
    card.appendChild(overview); card.appendChild(renderSectionTree(sectionObj, secIndex)); return card;
}

function renumberSections(chapterNo = '2') { sectionsState.forEach((sec, i) => { sec.title_no = chapterNo + '.' + (i + 1); }); }
function renumberPicturesInSection(sectionObj, chapterNo, state) {
    function touchPictures(arr) { (arr || []).forEach(p => { p.pic_no = chapterNo + '-' + state.seq; state.seq += 1; }); }
    touchPictures(sectionObj.pictures);
    (sectionObj.items || []).forEach(function walk(node) { touchPictures(node.pictures); (node.children || []).forEach(walk); });
}
function renumberChapterPictures(chapterNo = '2') {
    const state = { seq: 1 };
    sectionsState.forEach(sec => renumberPicturesInSection(sec, chapterNo, state));
    syncSectionsHidden(); redrawSections(); alertBox.show('รีเซ็ตลำดับรูปเรียบร้อยแล้ว', 'success');
}

function redrawSections() {
    const cont = qs('sections-container'); cont.innerHTML = '';
    if (!sectionsState.length) { refreshAddSectionButton(); return; }
    renumberSections('2'); cont.className = 'chapter2-sections-wrapper';
    sectionsState.forEach((s, i) => cont.appendChild(renderSectionCard(s, i)));
    syncSectionsHidden(); refreshAddSectionButton();
}

/* ---------- INIT & Event Listeners ---------- */
document.addEventListener('DOMContentLoaded', () => {
    isInitializing = true; // [จุดสำคัญ 1] เริ่มโหมดโหลดข้อมูล

    const pre = getJsonScript('chapter2-data');
    if (pre && Array.isArray(pre)) {
        const remapPic = p => ({ ...p, pic_no: normalizePicNo(p.pic_no), captions: Array.isArray(p.captions) ? p.captions : [] });
        const remapNode = n => ({ text: n.text || '', paragraphs: Array.isArray(n.paragraphs) ? n.paragraphs.slice() : [], pictures: Array.isArray(n.pictures) ? n.pictures.map(remapPic) : [], children: Array.isArray(n.children) ? n.children.map(remapNode) : [] });
        sectionsState = pre.map(sec => ({ title_no: sec.title_no || '', title: sec.title || '', body_paragraphs: Array.isArray(sec.body_paragraphs) ? sec.body_paragraphs.slice() : [], pictures: Array.isArray(sec.pictures) ? sec.pictures.map(remapPic) : [], items: Array.isArray(sec.items) ? sec.items.map(remapNode) : [] }));
    }

    // เรนเดอร์เริ่มต้น (จะไม่ติด dirty เพราะ isInitializing = true)
    renderIntroParas();
    renderIntroNodes();
    redrawSections();

    // [จุดสำคัญ 2] ปิดโหมดโหลดข้อมูลหลังจากเรนเดอร์เสร็จสิ้น
    setTimeout(() => {
        isInitializing = false; 
    }, 500);

    const btnAdd = qs('btnAddSection');
    if (btnAdd) btnAdd.addEventListener('click', () => { 
        sectionsState.push(makeSection(getNextSectionNumber(), '')); 
        redrawSections(); 
    });

    const btnResetPics = qs('btnResetPictures');
    if (btnResetPics) btnResetPics.addEventListener('click', () => { if (!sectionsState.length) return; if (confirm('รีเซ็ตลำดับรูป?')) renumberChapterPictures('2'); });

    const form = qs('chapter2Form');
    if (form) {
        let lastAction = '';
        form.querySelectorAll('button[type="submit"]').forEach(b => {
            b.addEventListener('click', () => {
                const actField = form.querySelector('input[name="action"]');
                if (actField) lastAction = actField.value;
                if (b.value) lastAction = b.value;
                if (b.textContent.includes('สร้างเอกสาร')) lastAction = 'generate_doc';
            });
        });

        form.addEventListener('submit', async (e) => {
            if (lastAction === 'generate_doc') return; // ปล่อยให้ไปทำงานที่ View ปกติ

            e.preventDefault();
            
            // [จุดสำคัญ 3] ทันทีที่กดบันทึก ให้ถือว่าสถานะสะอาด (Mark Clean) เพื่อป้องกัน Popup ตอน reload
            markClean();

            form.querySelectorAll('textarea').forEach(ta => {
                ta.value = ta.value.replace(/\r?\n/g, ' ').replace(/\s+/g, ' ').trim();
            });
            syncIntroHidden(); syncSectionsHidden();

            const fd = new FormData(form);
            fd.set('action', 'save');
            Object.values(masterFileStore).forEach(f => {
                fd.append('pic_files', f);
            });

            try {
                alertBox.show('กำลังบันทึกและอัปโหลดรูปภาพ...', 'info', 0);
                const res = await fetch(window.location.href, {
                    method: 'POST',
                    headers: { 'X-CSRFToken': getCsrfToken() },
                    body: fd
                });
                
                if (res.ok) { 
                    window.location.reload(); 
                } else { 
                    alertBox.show('Error saving data', 'error'); 
                    // หากเซฟไม่สำเร็จ อาจจะตั้งเป็น dirty อีกครั้งเพื่อให้ผู้ใช้ระวัง
                    markDirty();
                }
            } catch(err) { 
                alertBox.show('Connection error', 'error'); 
                markDirty();
            }
        });
    }
});