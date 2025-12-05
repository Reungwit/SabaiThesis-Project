/* ================================
   Utility
================================ */
function q(id){ return document.getElementById(id); }
let nextInternalId = 0;

/* ================================
   Label dictionary (TH / EN)
================================ */
const LABELS = {
  th: {
    ref_type: "ประเภท",
    language: "ภาษา",
    author: "ผู้แต่ง",
    add_author: "+ เพิ่มผู้แต่ง",
    remove_author: "- ลบผู้แต่ง",

    title: "ชื่อเรื่อง",
    url: "URL",
    access_date: "วันที่เข้าถึง",

    book_title: "ชื่อหนังสือ",
    print_count: "ครั้งที่พิมพ์",
    city_print: "เมืองที่พิมพ์",
    publisher: "สำนักพิมพ์",
    y_print: "ปีที่พิมพ์",

    article_author: "ผู้เขียนบทความ",
    article_title: "ชื่อบทความ",
    editor: "บรรณาธิการ",

    pages: "เลขหน้า",

    format: "รูปแบบสื่อ",
    city_prod: "สถานที่ผลิต",
    y_prod: "ปีที่ผลิต",

    journal_name: "ชื่อวารสาร",
    pub_date: "วันที่พิมพ์",
    volume_issue: "ปีที่ / ฉบับที่",

    resource_type: "ประเภททรัพยากร",
    db_update_date: "เดือน/ปี ที่อัปเดตฐานข้อมูล (YYYY-MM)",

    conference_name: "ชื่อการประชุม",
    conference_date: "วันที่ประชุม",
    conference_location: "สถานที่ประชุม",

    presenter: "ผู้นำเสนอ",
    presentation_title: "ชื่อผลงาน",

    newspaper_name: "ชื่อหนังสือพิมพ์",
    section: "คอลัมน์",
    page: "เลขหน้า"
  },

  en: {
    ref_type: "Reference Type",
    language: "Language",
    author: "Author",
    add_author: "+ Add Author",
    remove_author: "- Remove Author",

    title: "Title",
    url: "URL",
    access_date: "Access date",

    book_title: "Book Title",
    print_count: "Edition",
    city_print: "City",
    publisher: "Publisher",
    y_print: "Year",

    article_author: "Article Author",
    article_title: "Article Title",
    editor: "Editor",

    pages: "Pages",

    format: "Format",
    city_prod: "City of Production",
    y_prod: "Year",

    journal_name: "Journal Name",
    pub_date: "Publication Date",
    volume_issue: "Volume / Issue",

    resource_type: "Resource Type",
    db_update_date: "DB updated (YYYY-MM)",

    conference_name: "Conference Name",
    conference_date: "Conference Date",
    conference_location: "Conference Location",

    presenter: "Presenter",
    presentation_title: "Presentation Title",

    newspaper_name: "Newspaper Name",
    section: "Section",
    page: "Page"
  }
};

/* ================================
   Authors block
================================ */
function authorsBlockHTML(idx, lang){
  const l = LABELS[lang];
  return `
    <div id="authors_container_${idx}">
      <div class="field-group">
        <label>${l.author} 1</label>
        <input type="text" class="author-input" data-author-id="1">
      </div>
    </div>

    <div class="author-buttons">
      <button type="button" class="btn btn-text-blue" onclick="addAuthor(${idx})">${l.add_author}</button>
      <button type="button" class="btn btn-text-red" onclick="removeAuthor(${idx})">${l.remove_author}</button>
    </div>
  `;
}

function addAuthor(idx){
  const container = q(`authors_container_${idx}`);
  if(!container) return;

  const count = container.querySelectorAll(".author-input").length + 1;
  const lang = q(`lang_${idx}`).value || "th";
  const l = LABELS[lang];

  const div = document.createElement("div");
  div.className = "field-group";
  div.innerHTML = `
    <label>${l.author} ${count}</label>
    <input type="text" class="author-input" data-author-id="${count}">
  `;
  container.appendChild(div);
}

function removeAuthor(idx){
  const container = q(`authors_container_${idx}`);
  if(!container) return;
  const inputs = container.querySelectorAll(".author-input");
  if(inputs.length > 1){
    container.lastElementChild.remove();
  }
}

function collectAuthors(idx){
  const arr = [];
  const c = q(`authors_container_${idx}`);
  if(!c) return arr;
  c.querySelectorAll(".author-input").forEach(i=>{
    if(i.value.trim() !== "") arr.push(i.value.trim());
  });
  return arr;
}

function setAuthors(idx, authors){
  const container = q(`authors_container_${idx}`);
  const lang = q(`lang_${idx}`).value || "th";
  const l = LABELS[lang];
  if(!container) return;

  container.innerHTML = "";
  if(!authors || !authors.length) authors = [""];

  authors.forEach((a,i)=>{
    const div = document.createElement("div");
    div.className = "field-group";
    div.innerHTML = `
      <label>${l.author} ${i+1}</label>
      <input type="text" class="author-input" data-author-id="${i+1}" value="${a}">
    `;
    container.appendChild(div);
  });
}

/* ================================
   Input builder
================================ */
function createInputField(id, label, type='text'){
  return `
    <div class="field-group">
      <label>${label}</label>
      <input type="${type}" id="${id}" class="field-input">
    </div>
  `;
}

/* ================================
   Render fields by type + language
================================ */
function renderRefFields(idx){
  const typeEl = q(`ref_type_${idx}`);
  const langEl = q(`lang_${idx}`);
  const fields = q(`fields_${idx}`);
  if(!typeEl || !langEl || !fields) return;

  const t = typeEl.value;
  const lang = langEl.value || "th";
  const L = LABELS[lang];

  let html = "";

  // type 1,2 มีผู้แต่งหลายคน
  if(t === "1" || t === "2"){
    html += authorsBlockHTML(idx, lang);
  }

  if(t === "1"){ // Website
    html += createInputField(`title_${idx}`, L.title);
    html += createInputField(`url_${idx}`, L.url);
    html += createInputField(`access_date_${idx}`, L.access_date, "date");
  }
  else if(t === "2"){ // Book
    html += createInputField(`title_${idx}`, L.book_title);
    html += createInputField(`print_count_${idx}`, L.print_count);
    html += createInputField(`city_print_${idx}`, L.city_print);
    html += createInputField(`publisher_${idx}`, L.publisher);
    html += createInputField(`y_print_${idx}`, L.y_print);
  }
  else if(t === "3"){ // Article in Book
    html += createInputField(`article_author_${idx}`, L.article_author);
    html += createInputField(`article_title_${idx}`, L.article_title);
    html += createInputField(`editor_${idx}`, L.editor);
    html += createInputField(`book_title_${idx}`, L.book_title);
    html += createInputField(`city_print_${idx}`, L.city_print);
    html += createInputField(`publisher_${idx}`, L.publisher);
    html += createInputField(`y_print_${idx}`, L.y_print);
    html += createInputField(`pages_${idx}`, L.pages);
  }
  else if(t === "4"){ // Multimedia
    html += createInputField(`author_${idx}`, L.author);
    html += createInputField(`title_${idx}`, L.title);
    html += createInputField(`format_${idx}`, L.format);
    html += createInputField(`city_prod_${idx}`, L.city_prod);
    html += createInputField(`publisher_${idx}`, L.publisher);
    html += createInputField(`y_prod_${idx}`, L.y_prod);
  }
  else if(t === "5"){ // Journal article
    html += createInputField(`author_${idx}`, L.author);
    html += createInputField(`article_title_${idx}`, L.article_title);
    html += createInputField(`journal_name_${idx}`, L.journal_name);
    html += createInputField(`pub_date_${idx}`, L.pub_date, "date");
    html += createInputField(`volume_issue_${idx}`, L.volume_issue);
    html += createInputField(`pages_${idx}`, L.pages);
  }
  else if(t === "6"){ // DB article
    html += createInputField(`author_${idx}`, L.author);
    html += createInputField(`article_title_${idx}`, L.article_title);
    html += createInputField(`journal_name_${idx}`, L.journal_name);
    html += createInputField(`resource_type_${idx}`, L.resource_type);
    html += createInputField(`db_update_date_${idx}`, L.db_update_date, "month");
    html += createInputField(`access_date_${idx}`, L.access_date, "date");
    html += createInputField(`url_${idx}`, L.url);
  }
  else if(t === "7"){ // Conf proceedings
    html += createInputField(`editor_${idx}`, L.editor);
    html += createInputField(`title_${idx}`, L.title);
    html += createInputField(`conference_name_${idx}`, L.conference_name);
    html += createInputField(`conference_date_${idx}`, L.conference_date, "date");
    html += createInputField(`conference_location_${idx}`, L.conference_location);
    html += createInputField(`city_print_${idx}`, L.city_print);
    html += createInputField(`publisher_${idx}`, L.publisher);
    html += createInputField(`y_print_${idx}`, L.y_print);
  }
  else if(t === "8"){ // Conf presentation
    html += createInputField(`presenter_${idx}`, L.presenter);
    html += createInputField(`presentation_title_${idx}`, L.presentation_title);
    html += createInputField(`editor_${idx}`, L.editor);
    html += createInputField(`conference_name_${idx}`, L.conference_name);
    html += createInputField(`conference_date_${idx}`, L.conference_date, "date");
    html += createInputField(`conference_location_${idx}`, L.conference_location);
    html += createInputField(`city_print_${idx}`, L.city_print);
    html += createInputField(`publisher_${idx}`, L.publisher);
    html += createInputField(`y_print_${idx}`, L.y_print);
    html += createInputField(`page_${idx}`, L.page);
  }
  else if(t === "9"){ // Newspaper
    html += createInputField(`author_${idx}`, L.author);
    html += createInputField(`article_title_${idx}`, L.article_title);
    html += createInputField(`newspaper_name_${idx}`, L.newspaper_name);
    html += createInputField(`pub_date_${idx}`, L.pub_date, "date");
    html += createInputField(`section_${idx}`, L.section);
    html += createInputField(`page_${idx}`, L.page);
  }

  fields.innerHTML = html;
}

/* ================================
   Fill data from DB into fields
================================ */
function fillRefFromData(idx, data){
  // set language first (ถ้ามี)
  if(q(`lang_${idx}`) && data.language){
    q(`lang_${idx}`).value = data.language;
  }

  const t = String(data.ref_type);
  const setVal = (id, key)=>{
    const el = q(id);
    if(el && data[key] !== undefined) el.value = data[key];
  };

  if(t === "1" || t === "2"){
    setAuthors(idx, data.authors || []);
  }

  if(t === "1"){
    setVal(`title_${idx}`, "title");
    setVal(`url_${idx}`, "url");
    setVal(`access_date_${idx}`, "access_date");
  }
  else if(t === "2"){
    setVal(`title_${idx}`, "title");
    setVal(`print_count_${idx}`, "print_count");
    setVal(`city_print_${idx}`, "city_print");
    setVal(`publisher_${idx}`, "publisher");
    setVal(`y_print_${idx}`, "y_print");
  }
  else if(t === "3"){
    setVal(`article_author_${idx}`, "article_author");
    setVal(`article_title_${idx}`, "article_title");
    setVal(`editor_${idx}`, "editor");
    setVal(`book_title_${idx}`, "book_title");
    setVal(`city_print_${idx}`, "city_print");
    setVal(`publisher_${idx}`, "publisher");
    setVal(`y_print_${idx}`, "y_print");
    setVal(`pages_${idx}`, "pages");
  }
  else if(t === "4"){
    setVal(`author_${idx}`, "author");
    setVal(`title_${idx}`, "title");
    setVal(`format_${idx}`, "format");
    setVal(`city_prod_${idx}`, "city_prod");
    setVal(`publisher_${idx}`, "publisher");
    setVal(`y_prod_${idx}`, "y_prod");
  }
  else if(t === "5"){
    setVal(`author_${idx}`, "author");
    setVal(`article_title_${idx}`, "article_title");
    setVal(`journal_name_${idx}`, "journal_name");
    setVal(`pub_date_${idx}`, "pub_date");
    setVal(`volume_issue_${idx}`, "volume_issue");
    setVal(`pages_${idx}`, "pages");
  }
  else if(t === "6"){
    setVal(`author_${idx}`, "author");
    setVal(`article_title_${idx}`, "article_title");
    setVal(`journal_name_${idx}`, "journal_name");
    setVal(`resource_type_${idx}`, "resource_type");
    setVal(`db_update_date_${idx}`, "db_update_date");
    setVal(`access_date_${idx}`, "access_date");
    setVal(`url_${idx}`, "url");
  }
  else if(t === "7"){
    setVal(`editor_${idx}`, "editor");
    setVal(`title_${idx}`, "title");
    setVal(`conference_name_${idx}`, "conference_name");
    setVal(`conference_date_${idx}`, "conference_date");
    setVal(`conference_location_${idx}`, "conference_location");
    setVal(`city_print_${idx}`, "city_print");
    setVal(`publisher_${idx}`, "publisher");
    setVal(`y_print_${idx}`, "y_print");
  }
  else if(t === "8"){
    setVal(`presenter_${idx}`, "presenter");
    setVal(`presentation_title_${idx}`, "presentation_title");
    setVal(`editor_${idx}`, "editor");
    setVal(`conference_name_${idx}`, "conference_name");
    setVal(`conference_date_${idx}`, "conference_date");
    setVal(`conference_location_${idx}`, "conference_location");
    setVal(`city_print_${idx}`, "city_print");
    setVal(`publisher_${idx}`, "publisher");
    setVal(`y_print_${idx}`, "y_print");
    setVal(`page_${idx}`, "page");
  }
  else if(t === "9"){
    setVal(`author_${idx}`, "author");
    setVal(`article_title_${idx}`, "article_title");
    setVal(`newspaper_name_${idx}`, "newspaper_name");
    setVal(`pub_date_${idx}`, "pub_date");
    setVal(`section_${idx}`, "section");
    setVal(`page_${idx}`, "page");
  }
}

/* ================================
   Add / Remove reference cards
================================ */
function addReferenceSection(prefill=null){
  nextInternalId++;
  const id = nextInternalId;

  const container = q("references-container");
  const card = document.createElement("div");
  card.className = "reference-item";
  card.dataset.internalId = id;

  const idx = container.querySelectorAll(".reference-item").length + 1;

  card.innerHTML = `
    <div class="reference-header">
      <div class="ref-title">รายการอ้างอิงที่ <span class="ref-number">${idx}</span></div>
      <button type="button" class="btn btn-red-soft btn-remove-single">✕</button>
    </div>

    <div class="field-row-2col">
      <div class="field-group">
        <label>${LABELS.th.ref_type}</label>
        <select id="ref_type_${id}" class="field-select">
          <option value="1">1) เว็บไซต์</option>
          <option value="2">2) หนังสือ</option>
          <option value="3">3) บทความในหนังสือ</option>
          <option value="4">4) สื่อมัลติมีเดีย</option>
          <option value="5">5) บทความวารสาร</option>
          <option value="6">6) บทความฐานข้อมูล</option>
          <option value="7">7) รายงานประชุม</option>
          <option value="8">8) การนำเสนอผลงาน</option>
          <option value="9">9) หนังสือพิมพ์</option>
        </select>
      </div>

      <div class="field-group">
        <label>${LABELS.th.language}</label>
        <select id="lang_${id}" class="field-select">
          <option value="th">ภาษาไทย</option>
          <option value="en">English</option>
        </select>
      </div>
    </div>

    <div id="fields_${id}"></div>
  `;

  container.appendChild(card);

  const typeEl = q(`ref_type_${id}`);
  const langEl = q(`lang_${id}`);

  typeEl.addEventListener("change", ()=> renderRefFields(id));
  langEl.addEventListener("change", ()=> renderRefFields(id));

  // ถ้ามีข้อมูลเก่า
  if(prefill){
    typeEl.value = String(prefill.ref_type);
    langEl.value = prefill.language || "th";
  }

  renderRefFields(id);

  if(prefill){
    fillRefFromData(id, prefill);
  }

  card.querySelector(".btn-remove-single").onclick = () => {
    if (confirm("ต้องการลบรายการอ้างอิงนี้จริงหรือไม่?")) {
        card.remove();
        fullRenumberCards();

        const itemsAfter = q("references-container").querySelectorAll(".reference-item");
        if (itemsAfter.length) {
            itemsAfter[itemsAfter.length - 1].scrollIntoView({
                behavior: "smooth",
                block: "start"
            });
        }
    }
  };


  updateReferenceTitles();
}

function removeLastReferenceSection() {
    const items = q("references-container").querySelectorAll(".reference-item");
    if (!items.length) return;

    // popup confirm
    if (!confirm("ต้องการลบรายการอ้างอิงล่าสุดจริงหรือไม่?")) return;

    // ลบรายการสุดท้าย
    items[items.length - 1].remove();
    fullRenumberCards();

    // หลังลบ → เลื่อนไปหาการ์ดปัจจุบัน (รายการสุดท้ายที่เหลือ)
    const itemsAfter = q("references-container").querySelectorAll(".reference-item");
    if (itemsAfter.length) {
        itemsAfter[itemsAfter.length - 1].scrollIntoView({
            behavior: "smooth",
            block: "start"
        });
    }
}


function updateReferenceTitles(){
  const items = q("references-container").querySelectorAll(".reference-item");
  items.forEach((item,i)=>{
    const num = item.querySelector(".ref-number");
    if(num) num.textContent = i+1;
  });
  q("ref_count").value = items.length;
}

/* ================================
   Collect → JSON
================================ */
function collectRef(card, displayIndex){
  const id = card.dataset.internalId;
  const t  = q(`ref_type_${id}`).value;
  const lang = q(`lang_${id}`).value || "th";

  const get = fid => {
    const el = q(fid);
    return el ? el.value.trim() : "";
  };

  const data = {
    ref_type: t,
    ref_count: displayIndex,
    language: lang
  };

  if(t === "1"){
    data.authors = collectAuthors(id);
    data.title = get(`title_${id}`);
    data.url   = get(`url_${id}`);
    data.access_date = get(`access_date_${id}`);
  }
  else if(t === "2"){
    data.authors = collectAuthors(id);
    data.title = get(`title_${id}`);
    data.print_count = get(`print_count_${id}`);
    data.city_print  = get(`city_print_${id}`);
    data.publisher   = get(`publisher_${id}`);
    data.y_print     = get(`y_print_${id}`);
  }
  else if(t === "3"){
    data.article_author = get(`article_author_${id}`);
    data.article_title  = get(`article_title_${id}`);
    data.editor         = get(`editor_${id}`);
    data.book_title     = get(`book_title_${id}`);
    data.city_print     = get(`city_print_${id}`);
    data.publisher      = get(`publisher_${id}`);
    data.y_print        = get(`y_print_${id}`);
    data.pages          = get(`pages_${id}`);
  }
  else if(t === "4"){
    data.author = get(`author_${id}`);
    data.title  = get(`title_${id}`);
    data.format = get(`format_${id}`);
    data.city_prod = get(`city_prod_${id}`);
    data.publisher = get(`publisher_${id}`);
    data.y_prod    = get(`y_prod_${id}`);
  }
  else if(t === "5"){
    data.author = get(`author_${id}`);
    data.article_title = get(`article_title_${id}`);
    data.journal_name  = get(`journal_name_${id}`);
    data.pub_date      = get(`pub_date_${id}`);
    data.volume_issue  = get(`volume_issue_${id}`);
    data.pages         = get(`pages_${id}`);
  }
  else if(t === "6"){
    data.author = get(`author_${id}`);
    data.article_title = get(`article_title_${id}`);
    data.journal_name  = get(`journal_name_${id}`);
    data.resource_type = get(`resource_type_${id}`);
    data.db_update_date = get(`db_update_date_${id}`);
    data.access_date    = get(`access_date_${id}`);
    data.url            = get(`url_${id}`);
  }
  else if(t === "7"){
    data.editor = get(`editor_${id}`);
    data.title  = get(`title_${id}`);
    data.conference_name = get(`conference_name_${id}`);
    data.conference_date = get(`conference_date_${id}`);
    data.conference_location = get(`conference_location_${id}`);
    data.city_print = get(`city_print_${id}`);
    data.publisher  = get(`publisher_${id}`);
    data.y_print    = get(`y_print_${id}`);
  }
  else if(t === "8"){
    data.presenter = get(`presenter_${id}`);
    data.presentation_title = get(`presentation_title_${id}`);
    data.editor = get(`editor_${id}`);
    data.conference_name = get(`conference_name_${id}`);
    data.conference_date = get(`conference_date_${id}`);
    data.conference_location = get(`conference_location_${id}`);
    data.city_print = get(`city_print_${id}`);
    data.publisher  = get(`publisher_${id}`);
    data.y_print    = get(`y_print_${id}`);
    data.page       = get(`page_${id}`);
  }
  else if(t === "9"){
    data.author = get(`author_${id}`);
    data.article_title = get(`article_title_${id}`);
    data.newspaper_name = get(`newspaper_name_${id}`);
    data.pub_date = get(`pub_date_${id}`);
    data.section  = get(`section_${id}`);
    data.page     = get(`page_${id}`);
  }

  return data;
}

function collectAllReferences(){
  const items = q("references-container").querySelectorAll(".reference-item");
  return Array.from(items).map((c,i)=> collectRef(c,i+1));
}

/* ================================
   Renumber all cards
================================ */
function fullRenumberCards(){
  const container = q("references-container");
  const cards = Array.from(container.querySelectorAll(".reference-item"));
  const snapshot = cards.map((c,i)=> collectRef(c,i+1));

  container.innerHTML = "";
  nextInternalId = 0;

  snapshot.forEach(ref => addReferenceSection(ref));
  updateReferenceTitles();
}

/* ================================
   Initial data from Django
================================ */
const initialRefs = (()=>{
  const raw = '{{ initial_refs_json|default:""|escapejs }}';
  if(!raw) return null;
  try { return JSON.parse(raw); }
  catch { return null; }
})();

/* ================================
   DOM Ready
================================ */
window.addEventListener("DOMContentLoaded", () => {
  // render initial cards
  if(initialRefs && initialRefs.length){
    initialRefs
      .sort((a,b)=>(a.ref_count || 0) - (b.ref_count || 0))
      .forEach(ref => addReferenceSection(ref));
  } else {
    addReferenceSection();
  }
  updateReferenceTitles();

  // buttons
  q("btn-add-ref").addEventListener("click", () => {
    addReferenceSection();
    updateReferenceTitles();
  });

  q("btn-remove-ref").addEventListener("click", () => {
    removeLastReferenceSection();
  });

  // submit
  document.getElementById("referForm").addEventListener("submit", () => {
    fullRenumberCards();
    const refs = collectAllReferences();
    q("references_json").value = JSON.stringify(refs);
  });
});