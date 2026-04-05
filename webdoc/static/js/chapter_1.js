/* ========= Helpers ========= */

function getJsonScript(id){
  const el = document.getElementById(id);
  if(!el) return null;
  try { return JSON.parse(el.textContent); }
  catch(e){ console.error('JSON Script Error:', e); return null; }
}
function qs(id) { return document.getElementById(id); }

/* ========= บทนำ ========= */
let introData = { paragraphs: [] }; 
function syncIntroHidden() {
  const h = qs('intro_body'); 
  if (h) h.value = JSON.stringify(introData); 
}
function renderIntroParas() {
  const mount = qs('intro-paras');
  mount.innerHTML = '';
  if (!introData.paragraphs) { introData.paragraphs = []; }
  if (introData.paragraphs.length === 0) { introData.paragraphs.push(""); }
  mount.className = 'paras-wrap'; 
  introData.paragraphs.forEach((p, i) => {
    const row = document.createElement('div');
    row.className = 'para-row para-row-intro'; 
    const ta = document.createElement('textarea');
    ta.value = p || '';
    ta.placeholder = 'พิมพ์คำอธิบาย...';
    ta.className = 'clean-textarea'; 
    ta.addEventListener('input', e => {
      introData.paragraphs[i] = e.target.value;
      syncIntroHidden();
    });
    const del = document.createElement('button');
    del.type = 'button';
    del.className = 'del-para-btn mini-btn-danger'; 
    del.textContent = 'ลบย่อหน้า'; 
    del.addEventListener('click', () => {
      introData.paragraphs.splice(i, 1);
      renderIntroParas(); 
    });
    row.appendChild(ta);
    row.appendChild(del);
    mount.appendChild(row);
  });
  syncIntroHidden();
}

/* ========= โครงสร้างข้อมูลหัวข้อหลัก (N-Level) ========= */

let chapter1State = [];
const CHAPTER_NO = 1;

function makeNode(text = '', children = []) {
  return { text: text, children: children };
}
function makeSection(title = '', body = '', items = null) {
  return { title: title, body: body, items: items || [] };
}

function getThaiLetter(index) {
  const letters = ['ก','ข','ค','ง','จ','ฉ','ช','ซ','ฌ','ญ','ฎ','ฏ','ฐ','ฑ','ฒ','ณ','ด','ต','ถ','ท','ธ','น','บ','ป','ผ','ฝ','พ','ฟ','ภ','ม','ย','ร','ล','ว','ศ','ษ','ส','ห','ฬ','อ','ฮ'];
  if (index < letters.length) return letters[index] + ')';
  return (index + 1) + ')';
}
function getInnerListNumber(index) {
  return '(' + (index + 1) + ')';
}

function buildNodeNumber_Chapter1(sectionNo, pathArr) {
  if (!pathArr || pathArr.length === 0) return sectionNo;
  const depth = pathArr.length;
  if (depth <= 2) {
    return sectionNo + '.' + pathArr.map(i => i + 1).join('.');
  }
  // ระดับ 5 ขึ้นไป (depth >= 3) ใช้ deep_format
  const formatEl = document.querySelector('input[name="deep_format"]:checked');
  const format = formatEl ? formatEl.value : 'numbered';
  const lastIndex = pathArr[pathArr.length - 1];

  if (format === 'dash') {
    return '-';
  } else if (format === 'thai_alpha') {
    // ระดับ 5 (depth=3): 1.1.1.1.1 แสดงเป็นตัวเลขปกติ
    if (depth === 3) {
      return sectionNo + '.' + pathArr.map(i => i + 1).join('.');
    }
    return getThaiLetter(lastIndex);
  } else {
    // default/numbered: 1. 2. 3. -> x.1 x.2 x.3
    const deepSegments = pathArr.slice(2);
    if (deepSegments.length === 1) {
      return (deepSegments[0] + 1) + ".";
    } else if (deepSegments.length === 2) {
      return (deepSegments[0] + 1) + "." + (deepSegments[1] + 1);
    }
    return (lastIndex + 1) + ".";
  }
}

function getNextSectionNumber(){
  if (chapter1State.length === 0) return `${CHAPTER_NO}.1`;
  const mainSections = chapter1State.filter((s, i) => i > 0);
  if (mainSections.length === 0) return `${CHAPTER_NO}.2`;
  
  const lastSec = mainSections[mainSections.length - 1];
  const parts = (lastSec.title_no || `${CHAPTER_NO}.1`).split('.');
  const lastNum = parseInt(parts[1] || "1", 10);
  return `${CHAPTER_NO}.${lastNum + 1}`;
}

function getNodeByPath(sectionObj, pathArr) {
  if (!pathArr || pathArr.length === 0) return null;
  if (!sectionObj || !Array.isArray(sectionObj.items)) return null;
  let cur = sectionObj.items[pathArr[0]];
  for (let i = 1; i < pathArr.length; i++) {
    if (!cur || !Array.isArray(cur.children)) return null;
    cur = cur.children[pathArr[i]];
  }
  return cur;
}

function getParentAndIndex(sectionObj, pathArr) {
  if (!pathArr || pathArr.length === 0) return null;
  if (pathArr.length === 1) {
    return { listRef: sectionObj.items, idx: pathArr[0] };
  }
  const parentPath = pathArr.slice(0, -1);
  const parent = getNodeByPath(sectionObj, parentPath);
  if (!parent || !Array.isArray(parent.children)) return null;
  return { listRef: parent.children, idx: pathArr[pathArr.length - 1] };
}

function renderNode_Chapter1(sectionObj, secIndex, nodeObj, pathArr) {
  const nodeEl = document.createElement("div");
  nodeEl.className = "node-card";

  const topRow = document.createElement("div");
  topRow.className = "node-top-row";
  
  const nodeNo = buildNodeNumber_Chapter1(sectionObj.title_no, pathArr);
  const badge = document.createElement("div");
  badge.className = "node-no-badge";
  badge.textContent = nodeNo;

  const titleInput = document.createElement("textarea");
  titleInput.className = "node-title-textarea";
  titleInput.placeholder = "พิมพ์หัวข้อย่อย...";
  titleInput.value = nodeObj.text || "";
  titleInput.rows = 1;
  titleInput.addEventListener("input", (e) => {
    nodeObj.text = e.target.value;
  });

  const controls = document.createElement("div");
  controls.className = "node-controls";
  
  const btnDelNode = document.createElement("button");
  btnDelNode.type = "button";
  btnDelNode.className = "mini-btn mini-btn-danger";
  btnDelNode.textContent = "ลบ";
  btnDelNode.title = `ลบหัวข้อ ${nodeNo}`;
  btnDelNode.addEventListener("click", () => {
    const ref = getParentAndIndex(sectionObj, pathArr);
    if (ref && confirm("ยืนยันลบหัวข้อ " + nodeNo + " ?")) {
      ref.listRef.splice(ref.idx, 1);
      redrawSections();
    }
  });
  controls.appendChild(btnDelNode);
  
  topRow.appendChild(badge);
  topRow.appendChild(titleInput);
  topRow.appendChild(controls);
  nodeEl.appendChild(topRow);

  const childrenWrap = document.createElement("div");
  childrenWrap.className = "children-block";
  
  (nodeObj.children || []).forEach((childNode, childIdx) => {
    const childPath = [...pathArr, childIdx];
    childrenWrap.appendChild(
      renderNode_Chapter1(sectionObj, secIndex, childNode, childPath)
    );
  });
  nodeEl.appendChild(childrenWrap);
  
  const currentDepth = pathArr.length;
  if (currentDepth < 4) {
    const btnAddChild = document.createElement("button");
    btnAddChild.type = "button";
    btnAddChild.className = "mini-btn";
    btnAddChild.style.marginTop = '8px';
    
    const nextChildIndex = (nodeObj.children?.length || 0);
    const nextChildPath = [...pathArr, nextChildIndex];
    const nextChildNo = buildNodeNumber_Chapter1(sectionObj.title_no, nextChildPath);
    
    btnAddChild.textContent = `➕ เพิ่ม ${nextChildNo}`;
    btnAddChild.addEventListener("click", () => {
      if (!nodeObj.children) nodeObj.children = [];
      nodeObj.children.push(makeNode());
      redrawSections();
    });
    nodeEl.appendChild(btnAddChild);
  }

  return nodeEl;
}

function renderSectionTree_Chapter1(sectionObj, secIndex) {
  const treeWrap = document.createElement("div");
  treeWrap.className = "tree-wrap";
  
  (sectionObj.items || []).forEach((node, idx) => {
    const pathArr = [idx];
    treeWrap.appendChild(
      renderNode_Chapter1(sectionObj, secIndex, node, pathArr)
    );
  });

  const addRootBtn = document.createElement("button");
  addRootBtn.type = "button";
  addRootBtn.className = "mini-btn";
  addRootBtn.style.marginTop = '8px';
  
  const nextRootIndex = (sectionObj.items?.length || 0);
  const nextRootNo = buildNodeNumber_Chapter1(sectionObj.title_no, [nextRootIndex]);
  
  addRootBtn.textContent = `➕ เพิ่ม ${nextRootNo}`;
  addRootBtn.addEventListener("click", () => {
    if (!sectionObj.items) sectionObj.items = [];
    sectionObj.items.push(makeNode());
    redrawSections();
  });
  
  treeWrap.appendChild(addRootBtn);
  return treeWrap;
}

function renderSectionCard_Chapter1(sectionObj, secIndex) {
  const wrap = document.createElement("div");
  wrap.className = "chapter-section-card";

  const headRow = document.createElement("div");
  headRow.className = "chapter-head-row";

  const badge = document.createElement("div");
  badge.className = "badge-no";
  badge.textContent = sectionObj.title_no;

  const titleInput = document.createElement("input");
  titleInput.type = "text";
  titleInput.className = "chapter-title-input";
  titleInput.placeholder = "ชื่อหัวข้อหลัก เช่น วัตถุประสงค์";
  titleInput.value = sectionObj.title || "";
  titleInput.addEventListener("input", (e) => {
    sectionObj.title = e.target.value;
  });
  
  const headControls = document.createElement("div");
  headControls.className = "node-controls";
  const btnDelSection = document.createElement("button");
  btnDelSection.type = "button";
  btnDelSection.className = "mini-btn mini-btn-danger";
  btnDelSection.textContent = `ลบหัวข้อ ${sectionObj.title_no}`;
  btnDelSection.addEventListener("click", () => {
    chapter1State.splice(secIndex, 1);
    redrawSections(); 
  });
  headControls.appendChild(btnDelSection);
  
  headRow.appendChild(badge);
  headRow.appendChild(titleInput);
  headRow.appendChild(headControls);
  wrap.appendChild(headRow);

  const overBlock = document.createElement("div");
  overBlock.className = "overview-block";
  const overLabel = document.createElement("div");
  overLabel.className = "overview-label";
  overLabel.textContent = "อธิบายหัวข้อนี้ (หากต้องการ):";
  const bodyTA = document.createElement("textarea");
  bodyTA.className = "clean-textarea";
  bodyTA.rows = 4;
  bodyTA.placeholder = "พิมพ์เนื้อหาโดยสรุปของหัวข้อนี้...";
  bodyTA.value = sectionObj.body || "";
  bodyTA.addEventListener("input", e => {
    sectionObj.body = e.target.value;   
  });
  overBlock.appendChild(overLabel);
  overBlock.appendChild(bodyTA);
  wrap.appendChild(overBlock);

  wrap.appendChild(renderSectionTree_Chapter1(sectionObj, secIndex));

  return wrap;
}

/* ========= หัวข้อ 1.1 ========= */
function renderParagraphs(arr, onChangeContent, onAddOrRemove) {
  const wrap = document.createElement("div");
  wrap.className = "paras-wrap";
  arr.forEach((txt, idx) => {
    const row = document.createElement("div");
    row.className = "para-row";
    const ta = document.createElement("textarea");
    ta.classList.add("clean-textarea");
    ta.value = txt || "";
    ta.placeholder = "พิมพ์คำอธิบาย . . .";
    ta.addEventListener("input", (e) => {
      arr[idx] = e.target.value;
      if (onChangeContent) onChangeContent();
    });
    const del = document.createElement("button");
    del.type = "button";
    del.className = "del-para-btn mini-btn-danger";
    del.textContent = "ลบย่อหน้า";
    del.addEventListener("click", () => {
      arr.splice(idx,1);
      if (onAddOrRemove) onAddOrRemove();
    });
    row.appendChild(ta);
    row.appendChild(del);
    wrap.appendChild(row);
  });
  const addBtn = document.createElement("button");
  addBtn.type = "button";
  addBtn.className = "add-para-btn";
  addBtn.textContent = "➕ เพิ่มย่อหน้า";
  addBtn.addEventListener("click", () => {
    arr.push("");
    if (onAddOrRemove) onAddOrRemove();
  });
  wrap.appendChild(addBtn);
  return wrap;
}
function renderParagraphOnlyCard(secObj, secIndex) {
  const wrap = document.createElement("div");
  wrap.className = "chapter-section-card";
  const headRow = document.createElement("div");
  headRow.className = "chapter-head-row";
  const badge = document.createElement("div");
  badge.className = "badge-no";
  badge.textContent = secObj.title_no; // "1.1"
  const titleInput = document.createElement("input");
  titleInput.type = "text";
  titleInput.className = "chapter-title-input";
  titleInput.placeholder = "ชื่อหัวข้อหลัก เช่น ความเป็นมาและความสำคัญของปัญหา";
  titleInput.value = secObj.title || "";
  titleInput.addEventListener("input", (e) => { secObj.title = e.target.value; });
  headRow.appendChild(badge);
  headRow.appendChild(titleInput);
  wrap.appendChild(headRow);
  const label = document.createElement("div");
  label.className = "overview-label";
  label.textContent = "ย่อหน้าในหัวข้อ 1.1:";
  wrap.appendChild(label);
  if (!Array.isArray(secObj.paragraphs) || secObj.paragraphs.length === 0) {
    secObj.paragraphs = [""];
  }
  wrap.appendChild(
    renderParagraphs(
      secObj.paragraphs,
      () => {},
      () => { redrawSections(); }
    )
  );
  return wrap;
}

/* ========= Render/Sync ========= */
function refreshAddSectionButton(){
  const btn = document.getElementById("btnAddSection");
  if (!btn) return;
  btn.innerHTML = `➕ เพิ่มหัวข้อใหญ่ (${getNextSectionNumber()})`;
}

function renumberSections(chapterNo = '1') {
  if (chapter1State[0]) {
    chapter1State[0].title_no = `${chapterNo}.1`;
  }
  chapter1State.forEach((sec, i) => {
    if (i > 0) {
      sec.title_no = `${chapterNo}.${i + 1}`;
    }
  });
}

function redrawSections() {
  const container = document.getElementById("sections-container");
  if (!container) return;
  container.innerHTML = "";
  
  renumberSections('1');

  chapter1State.forEach((secObj, secIndex) => {
    if (secIndex === 0) {
      container.appendChild(renderParagraphOnlyCard(secObj, secIndex));
    } else {
      container.appendChild(renderSectionCard_Chapter1(secObj, secIndex));
    }
  });
  
  refreshAddSectionButton();
  syncHiddenField();
}

function syncHiddenField() {
  const hidden = document.getElementById("chapter1_json");
  if (!hidden) return;
  
  const clean = chapter1State.map((sec, idx) => {
    if (idx === 0) {
      const paras = (sec.paragraphs || []).map(s => String(s||"").trim()).filter(Boolean);
      return { title: sec.title || "", paragraphs: paras, items: [] };
    } else {
      function cleanNode(node) {
        return {
          text: String(node.text || "").trim(),
          children: Array.isArray(node.children) ? node.children.map(cleanNode) : []
        };
      }
      const items = Array.isArray(sec.items) ? sec.items.map(cleanNode) : [];
      return { 
        title: String(sec.title || "").trim(), 
        body: String(sec.body || "").trim(), 
        items: items 
      };
    }
  });
  
  hidden.value = JSON.stringify(clean);
}

/* ========= ปุ่มเพิ่มหัวข้อใหญ่ ========= */
function wireButtons() {
  const btnAddSection = document.getElementById("btnAddSection");
  if (btnAddSection) {
    btnAddSection.addEventListener("click", () => {
      const nextNo = getNextSectionNumber();
      chapter1State.push(makeSection());
      redrawSections(); 
    });
  }

  // เพิ่ม Event Listener ให้กับ Radio Buttons เพื่ออัปเดต UI ทันที
  document.querySelectorAll('input[name="deep_format"]').forEach(radio => {
    radio.addEventListener('change', () => {
      redrawSections();
    });
  });
}



/* ========= Init ========= */
document.addEventListener("DOMContentLoaded", () => {

  // โหลดบทนำ
  let introLoaded = false;
  try {
    const rawJson = getJsonScript('intro-body-data');
    if (rawJson) {
      const d = (typeof rawJson === 'string') ? JSON.parse(rawJson) : rawJson;
      if (d && Array.isArray(d.paragraphs)) { 
        introData = { paragraphs: d.paragraphs };
        introLoaded = true;
      }
    }
  } catch (e) { console.warn('Could not parse intro-body-data', e); }
  if (!introLoaded) {
    try {
      const legacyBody = getJsonScript('legacy-intro-body-data');
      if (typeof legacyBody === 'string' && legacyBody.trim()) {
        const paras = legacyBody.trim().split(/\r?\n+/).map(s => s.trim()).filter(Boolean);
        introData.paragraphs = paras.length ? paras : [];
      } else { introData.paragraphs = []; }
    } catch (e) { introData.paragraphs = []; }
  }
  renderIntroParas();
  const btnAddIntro = qs('btnAddIntroPara');
  if (btnAddIntro) {
    btnAddIntro.onclick = () => {
      if (!introData.paragraphs) introData.paragraphs = [];
      introData.paragraphs.push('');
      renderIntroParas();
    };
  }

  // โหลดหัวข้อหลัก (1.1–1.7)
  const pre = getJsonScript('chapter1-data');
  
  function loadAndMigrateData(data) {
    let defaults = [
      { title: 'ความเป็นมาและความสำคัญของปัญหา', paragraphs: [""], title_no: "1.1" },
      makeSection("วัตถุประสงค์ของการวิจัย", "", []),
      makeSection("สมมติฐานของการวิจัย", "", []),
      makeSection("ขอบเขตของการวิจัย", "", []),
      makeSection("ข้อตกลงเบื้องต้น", "", []),
      makeSection("นิยามศัพท์เฉพาะ", "", []),
      makeSection("ประโยชน์ที่คาดว่าจะได้รับ", "", [])
    ];

    if (!data || !Array.isArray(data) || data.length === 0) {
      return defaults;
    }

    let result = defaults.map((defaultItem, idx) => {
      const s = data[idx];

      if (!s) {
        return defaultItem;
      }

      if (idx === 0) {
        const paras = (Array.isArray(s.paragraphs) && s.paragraphs.length > 0) ? s.paragraphs : [""];
        return { 
          title: s.title || defaultItem.title, 
          paragraphs: paras, 
          title_no: s.title_no || "1.1" 
        };
      }
      
      let migratedSection;

      if (Array.isArray(s.items) && s.items.length > 0) {
        migratedSection = { 
          title: s.title || defaultItem.title, 
          body: s.body || defaultItem.body, 
          items: s.items, 
          title_no: s.title_no || `1.${idx+1}` 
        };
      } else if (Array.isArray(s.points) && s.points.length > 0) {
        const newItems = s.points.map(p => {
          const newChildren = (p.subs || []).map(subText => makeNode(subText));
          return makeNode(p.main || "", newChildren);
        });
        migratedSection = { 
          title: s.title || defaultItem.title, 
          body: s.body || defaultItem.body, 
          items: newItems, 
          title_no: s.title_no || `1.${idx+1}` 
        };
      } else {
        migratedSection = makeSection(s.title || defaultItem.title, s.body || defaultItem.body, []);
      }
      
      return migratedSection;
    });

    if (data.length > defaults.length) {
      data.slice(defaults.length).forEach((s, i) => {
        const idx = defaults.length + i;
        if (Array.isArray(s.items) && s.items.length > 0) {
          result.push({ title: s.title || "", body: s.body || "", items: s.items, title_no: s.title_no || `1.${idx+1}` });
        } else if (Array.isArray(s.points) && s.points.length > 0) {
          const newItems = s.points.map(p => {
            const newChildren = (p.subs || []).map(subText => makeNode(subText));
            return makeNode(p.main || "", newChildren);
          });
          result.push({ title: s.title || "", body: s.body || "", items: newItems, title_no: s.title_no || `1.${idx+1}` });
        } else {
          result.push(makeSection(s.title || "", s.body || "", []));
        }
      });
    }

    return result;
  }
  
  chapter1State = loadAndMigrateData(pre);

  redrawSections();
  wireButtons();

  const form = document.getElementById("chapter1Form");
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
      
      syncHiddenField();
      syncIntroHidden();
    });
  } else {
    console.warn("ไม่พบ <form id='chapter1Form'>");
  }
});