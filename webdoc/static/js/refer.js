

console.log("refer.js loaded ✔");

let refs = [];
let container = null;

/* ------------------------ Helpers ------------------------ */

function escapeHtml(str) {
    if (str === null || str === undefined) return "";
    return String(str)
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#039;");
}

function loadInitialRefs() {
    const script = document.getElementById("initial-data");
    if (!script) return [];
    try {
        const raw = script.textContent.trim() || "[]";
        const data = JSON.parse(raw);
        return Array.isArray(data) ? data : [];
    } catch (e) {
        console.error("Initial JSON parse error:", e);
        return [];
    }
}

// default object เวลาเพิ่มรายการใหม่
function defaultRef() {
    return {
        ref_type: "1",
        language: "th",
        authors: [""], // มีผู้แต่ง 1 ช่องเปล่าเป็นค่าเริ่มต้น
        title: "",
        url: "",
        access_date: "",
    };
}

/**
 * authors list:
 * - ถ้า array ว่าง ให้สร้าง input เปล่า 1 ช่อง
 */
function buildAuthorsInputs(authors) {
    if (!Array.isArray(authors) || authors.length === 0) {
        authors = [""];
    }
    return authors
        .map(
            (name) =>
                `<input type="text" class="author-input field-input" value="${escapeHtml(
                    name
                )}">`
        )
        .join("");
}

/**
 * ติด event ให้ปุ่มเพิ่ม/ลบผู้แต่ง ในการ์ด 1 ใบ
 */
function setupAuthorButtons(card) {
    const list = card.querySelector(".authors-list");
    if (!list) return;

    const btnAdd = card.querySelector(".btn-add-author");
    const btnRemove = card.querySelector(".btn-remove-author");

    if (btnAdd) {
        btnAdd.addEventListener("click", () => {
            const input = document.createElement("input");
            input.type = "text";
            input.className = "author-input field-input";
            list.appendChild(input);
        });
    }

    if (btnRemove) {
        btnRemove.addEventListener("click", () => {
            const inputs = list.querySelectorAll(".author-input");
            if (inputs.length > 1) {
                list.removeChild(inputs[inputs.length - 1]);
            }
        });
    }
}

/* ------------------------ Body templates per type ------------------------ */

function buildBody(type, ref) {
    ref = ref || {};
    const t = type || String(ref.ref_type || "1");

    switch (t) {
        /* ========== 1) เว็บไซต์ ========== */
        case "1": {
            const authorsHtml = buildAuthorsInputs(ref.authors);
            return `
              <div class="field-group">
                <label>ผู้แต่ง</label>
                <div class="authors-list">${authorsHtml}</div>
                <div class="authors-buttons">
                  <button type="button" class="btn-add-author btn-text-blue">+ เพิ่มผู้แต่ง</button>
                  <button type="button" class="btn-remove-author btn-text-red">- ลบผู้แต่ง</button>
                </div>
              </div>

              <div class="field-group">
                <label>ชื่อเรื่อง</label>
                <input type="text" class="field-input field-title"
                       value="${escapeHtml(ref.title || "")}">
              </div>

              <div class="field-row">
                <div class="field-group half">
                  <label>แหล่งที่มา(URL)</label>
                  <input type="text" class="field-input field-url"
                         value="${escapeHtml(ref.url || "")}">
                </div>
                <div class="field-group half">
                  <label>วันเดือนปีที่สืบค้น</label>
                  <input type="date" class="field-input field-access-date"
                         value="${escapeHtml(ref.access_date || "")}">
                </div>
              </div>
            `;
        }

        /* ========== 2) หนังสือ ========== */
        case "2": {
            const authorsHtml = buildAuthorsInputs(ref.authors);
            return `
              <div class="field-group">
                <label>ชื่อผู้แต่ง</label>
                <div class="authors-list">${authorsHtml}</div>
                <div class="authors-buttons">
                  <button type="button" class="btn-add-author btn-text-blue">+ เพิ่มผู้แต่ง</button>
                  <button type="button" class="btn-remove-author btn-text-red">- ลบผู้แต่ง</button>
                </div>
              </div>

              <div class="field-group">
                <label>ชื่อเรื่อง</label>
                <input type="text" class="field-input field-title"
                       value="${escapeHtml(ref.title || "")}">
              </div>

              <div class="field-row">
                <div class="field-group half">
                  <label>ครั้งที่พิมพ์</label>
                  <input type="number" class="field-input field-print-count"
                         value="${escapeHtml(ref.print_count || "")}">
                </div>
      
              </div>

              <div class="field-row">
                <div class="field-group half">
                  <label>เมืองที่พิมพ์</label>
                  <input type="text" class="field-input field-city-print"
                         value="${escapeHtml(ref.city_print || "")}">
                </div>
                <div class="field-group half">
                  <label>สำนักพิมพ์</label>
                  <input type="text" class="field-input field-publisher"
                         value="${escapeHtml(ref.publisher || "")}">
                </div>
                <div class="field-group half">
                  <label>ปีที่พิมพ์</label>
                  <input type="number" class="field-input field-y-print"
                         value="${escapeHtml(ref.y_print || "")}">
                </div>
              </div>
            `;
        }

        /* ========== 3) บทความในหนังสือ ========== */
        case "3": {
            return `
              <div class="field-group">
                <label>ชื่อผู้เขียนบทความ</label>
                <input type="text" class="field-input field-article-author"
                       value="${escapeHtml(ref.article_author || "")}">
              </div>

              <div class="field-group">
                <label>ชื่อบทความ</label>
                <input type="text" class="field-input field-article-title"
                       value="${escapeHtml(ref.article_title || "")}">
              </div>

              <div class="field-group">
                <label>ชื่อบรรณาธิการ</label>
                <input type="text" class="field-input field-editor"
                       value="${escapeHtml(ref.editor || "")}">
              </div>

              <div class="field-group">
                <label>ชื่อหนังสือ</label>
                <input type="text" class="field-input field-book-title"
                       value="${escapeHtml(ref.book_title || "")}">
              </div>

              <div class="field-row">
                <div class="field-group half">
                  <label>เมืองที่พิมพ์</label>
                  <input type="text" class="field-input field-city-print"
                         value="${escapeHtml(ref.city_print || "")}">
                </div>
                <div class="field-group half">
                  <label>สำนักพิมพ์</label>
                  <input type="text" class="field-input field-publisher"
                         value="${escapeHtml(ref.publisher || "")}">
                </div>
              </div>

              <div class="field-row">
                <div class="field-group half">
                  <label>ปีที่พิมพ์</label>
                  <input type="number" class="field-input field-y-print"
                         value="${escapeHtml(ref.y_print || "")}">
                </div>
                <div class="field-group half">
                  <label>หน้าที่ปรากฏบทความ</label>
                  <input type="text" class="field-input field-pages"
                         value="${escapeHtml(ref.pages || "")}">
                </div>
              </div>
            `;
        }

        /* ========== 4) มัลติมีเดีย ========== */
        case "4": {
            return `
              <div class="field-group">
                <label>ผู้สร้าง/ผู้แต่ง</label>
                <input type="text" class="field-input field-author"
                       value="${escapeHtml(ref.author || "")}">
              </div>

              <div class="field-group">
                <label>ชื่อเรื่อง</label>
                <input type="text" class="field-input field-title"
                       value="${escapeHtml(ref.title || "")}">
              </div>

              <div class="field-row">
                <div class="field-group half">
                  <label>รูปแบบของข้อมูล</label>
                  <input type="text" class="field-input field-format"
                         value="${escapeHtml(ref.format || "")}">
                </div>
                <div class="field-group half">
                  <label>เมืองที่ผลิต</label>
                  <input type="text" class="field-input field-city-prod"
                         value="${escapeHtml(ref.city_prod || "")}">
                </div>
              </div>

              <div class="field-row">
                <div class="field-group half">
                  <label>สำนักพิมพ์</label>
                  <input type="text" class="field-input field-publisher"
                         value="${escapeHtml(ref.publisher || "")}">
                </div>
                <div class="field-group half">
                  <label>ปีที่ผลิต</label>
                  <input type="number" class="field-input field-y-prod"
                         value="${escapeHtml(ref.y_prod)}">
                </div>
              </div>
            `;
        }

        /* ========== 5) บทความวารสาร ========== */
        case "5": {
            return `
              <div class="field-group">
                <label>ผู้แต่ง</label>
                <input type="text" class="field-input field-author"
                       value="${escapeHtml(ref.author || "")}">
              </div>

              <div class="field-group">
                <label>ชื่อบทความ</label>
                <input type="text" class="field-input field-article-title"
                       value="${escapeHtml(ref.article_title || "")}">
              </div>

              <div class="field-group">
                <label>ชื่อวารสาร</label>
                <input type="text" class="field-input field-journal-name"
                       value="${escapeHtml(ref.journal_name || "")}">
              </div>

              <div class="field-row">
                <div class="field-group half">
                  <label>ปี เดือน ที่พิมพ์</label>
                  <input type="text" class="field-input field-pub-date"
                         value="${escapeHtml(ref.pub_date || "")}">
                </div>
                <div class="field-group half">
                  <label>ปีที่(ฉบับที่)</label>
                  <input type="text" class="field-input field-volume-issue"
                         value="${escapeHtml(ref.volume_issue || "")}">
                </div>
              </div>

              <div class="field-group">
                <label>เลขหน้า</label>
                <input type="text" class="field-input field-pages"
                       value="${escapeHtml(ref.pages || "")}">
              </div>
            `;
        }

        /* ========== 6) บทความฐานข้อมูลออนไลน์ ========== */
        case "6": {
            return `
              <div class="field-group">
                <label>ผู้แต่ง</label>
                <input type="text" class="field-input field-author"
                       value="${escapeHtml(ref.author || "")}">
              </div>

              <div class="field-group">
                <label>ชื่อบทความ</label>
                <input type="text" class="field-input field-article-title"
                       value="${escapeHtml(ref.article_title || "")}">
              </div>

              <div class="field-group">
                <label>ชื่อวารสาร</label>
                <input type="text" class="field-input field-journal-name"
                       value="${escapeHtml(ref.journal_name || "")}">
              </div>

              <div class="field-row">
                <div class="field-group half">
                  <label>ชนิดของรายการทรัพยากร</label>
                  <input type="text" class="field-input field-resource-type"
                         value="${escapeHtml(ref.resource_type || "")}">
                </div>
                <div class="field-group half">
                  <label>เดือนปีที่ฐานข้อมูลปรับปรุงครั้งล่าสุด</label>
                  <input type="text" class="field-input field-db-update-date"
                         value="${escapeHtml(ref.db_update_date || "")}">
                </div>
              </div>

              <div class="field-row">
                <div class="field-group half">
                  <label>วันที่เข้าถึง</label>
                  <input type="date" class="field-input field-access-date"
                         value="${escapeHtml(ref.access_date || "")}">
                </div>
                <div class="field-group half">
                  <label>URL</label>
                  <input type="text" class="field-input field-url"
                         value="${escapeHtml(ref.url || "")}">
                </div>
              </div>
            `;
        }

        /* ========== 7) รายงานการประชุม (Proceedings) ========== */
        case "7": {
            return `
              <div class="field-group">
                <label>ชื่อบรรณาธิการ</label>
                <input type="text" class="field-input field-editor"
                       value="${escapeHtml(ref.editor || "")}">
              </div>

              <div class="field-group">
                <label>ชื่อเรื่อง</label>
                <input type="text" class="field-input field-title"
                       value="${escapeHtml(ref.title || "")}">
              </div>

              <div class="field-group">
                <label>ชื่อการประชุม</label>
                <input type="text" class="field-input field-conference-name"
                       value="${escapeHtml(ref.conference_name || "")}">
              </div>

              <div class="field-row">
                <div class="field-group half">
                  <label>วัน เดือน ปี ที่จัดประชุม</label>
                  <input type="text" class="field-input field-conference-date"
                         value="${escapeHtml(ref.conference_date || "")}">
                </div>
                <div class="field-group half">
                  <label>สถานที่ประชุม</label>
                  <input type="text" class="field-input field-conference-location"
                         value="${escapeHtml(ref.conference_location || "")}">
                </div>
              </div>

              <div class="field-row">
                <div class="field-group half">
                  <label>เมืองที่พิมพ์</label>
                  <input type="text" class="field-input field-city-print"
                         value="${escapeHtml(ref.city_print || "")}">
                </div>
                <div class="field-group half">
                  <label>สำนักพิมพ์</label>
                  <input type="text" class="field-input field-publisher"
                         value="${escapeHtml(ref.publisher || "")}">
                </div>
              </div>

              <div class="field-group">
                <label>ปีที่พิมพ์</label>
                <input type="number" class="field-input field-y-print"
                       value="${escapeHtml(ref.y_print || "")}">
              </div>
            `;
        }

        /* ========== 8) การนำเสนอในการประชุม ========== */
        case "8": {
            return `
              <div class="field-group">
                <label>ชื่อผู้นำเสนอผลงาน</label>
                <input type="text" class="field-input field-presenter"
                       value="${escapeHtml(ref.presenter || "")}">
              </div>

              <div class="field-group">
                <label>ชื่อเรื่องที่นำเสนอ</label>
                <input type="text" class="field-input field-presentation-title"
                       value="${escapeHtml(ref.presentation_title || "")}">
              </div>

              <div class="field-group">
                <label>บรรณาธิการ</label>
                <input type="text" class="field-input field-editor"
                       value="${escapeHtml(ref.editor || "")}">
              </div>

              <div class="field-group">
                <label>ชื่อการประชุม</label>
                <input type="text" class="field-input field-conference-name"
                       value="${escapeHtml(ref.conference_name || "")}">
              </div>

              <div class="field-row">
                <div class="field-group half">
                  <label>วันเดือนปี ที่ประชุม</label>
                  <input type="text" class="field-input field-conference-date"
                         value="${escapeHtml(ref.conference_date || "")}">
                </div>
                <div class="field-group half">
                  <label>สถานที่จัดประชุม</label>
                  <input type="text" class="field-input field-conference-location"
                         value="${escapeHtml(ref.conference_location || "")}">
                </div>
              </div>

              <div class="field-row">
                <div class="field-group half">
                  <label>เมืองที่พิมพ์</label>
                  <input type="text" class="field-input field-city-print"
                         value="${escapeHtml(ref.city_print || "")}">
                </div>
                <div class="field-group half">
                  <label>สำนักพิมพ์</label>
                  <input type="text" class="field-input field-publisher"
                         value="${escapeHtml(ref.publisher || "")}">
                </div>
              </div>

              <div class="field-row">
                <div class="field-group half">
                  <label>ปีที่พิมพ์</label>
                  <input type="number" class="field-input field-y-print"
                         value="${escapeHtml(ref.y_print || "")}">
                </div>
                <div class="field-group half">
                  <label>เลขหน้า</label>
                  <input type="text" class="field-input field-page"
                         value="${escapeHtml(ref.page || "")}">
                </div>
              </div>
            `;
        }

        /* ========== 9) บทความหนังสือพิมพ์ ========== */
        case "9": {
            return `
              <div class="field-group">
                <label>ชื่อผู้แต่ง</label>
                <input type="text" class="field-input field-author"
                       value="${escapeHtml(ref.author || "")}">
              </div>

              <div class="field-group">
                <label>ชื่อบทความ</label>
                <input type="text" class="field-input field-article-title"
                       value="${escapeHtml(ref.article_title || "")}">
              </div>

              <div class="field-group">
                <label>ชื่อหนังสือพิมพ์</label>
                <input type="text" class="field-input field-newspaper-name"
                       value="${escapeHtml(ref.newspaper_name || "")}">
              </div>

              <div class="field-row">
                <div class="field-group half">
                  <label>วัน เดือน ปี</label>
                  <input type="date" class="field-input field-pub-date"
                         value="${escapeHtml(ref.pub_date || "")}">
                </div>
                <div class="field-group half">
                  <label>ภาคตอน</label>
                  <input type="text" class="field-input field-section"
                         value="${escapeHtml(ref.section || "")}">
                </div>
              </div>

              <div class="field-group">
                <label>เลขหน้า</label>
                <input type="text" class="field-input field-page"
                       value="${escapeHtml(ref.page || "")}">
              </div>
            `;
        }

        default:
            return "";
    }
}


/* ---------------------------------------------------
   🟢 AUTO-SCROLL ไปยังรายการสุดท้าย
--------------------------------------------------- */
function scrollToLastCard() {
    const cards = document.querySelectorAll(".reference-item");
    if (cards.length === 0) return;

    const last = cards[cards.length - 1];
    last.scrollIntoView({ behavior: "instant", block: "start" });
}

/* ฟังก์ชันไว้ใช้หลัง reload หลังบันทึก */
function scrollAfterReloadIfNeeded() {
    const flag = sessionStorage.getItem("scrollToLastRef");
    if (flag === "1") {
        sessionStorage.removeItem("scrollToLastRef");
        setTimeout(scrollToLastCard, 300);
    }
}
/* --------------------------------------------------- */


// ------------------------ สร้างการ์ดแต่ละใบ ------------------------

function createCard(ref, index) {
    const card = document.createElement("div");
    card.className = "reference-item";
    card.dataset.index = index;

    const type = String(ref.ref_type || "1");
    const lang = (ref.language || "th").toLowerCase();

    card.innerHTML = `
      <div class="reference-header">

        <div class="field-group">
          <span class="ref-number">รายการที่ ${index}</span>
        </div>

        <div class="field-group">
          <label>ประเภทอ้างอิง</label>
          <select class="field-select ref-type">
            <option value="1">เว็บไซต์</option>
            <option value="2">หนังสือ</option>
            <option value="3">บทความในหนังสือ</option>
            <option value="4">มัลติมีเดีย</option>
            <option value="5">บทความวารสาร</option>
            <option value="6">บทความฐานข้อมูล</option>
            <option value="7">รายงานการประชุม</option>
            <option value="8">การนำเสนอ</option>
            <option value="9">บทความหนังสือพิมพ์</option>
          </select>
        </div>

        <div class="field-group">
          <label>ภาษา</label>
          <select class="field-select ref-language">
            <option value="th">ไทย</option>
            <option value="en">อังกฤษ</option>
          </select>
        </div>

        <!-- 🟥 ADD: ปุ่มลบเฉพาะรายการ -->
        <button type="button" class="btn-delete-ref btn-red-soft">
            ลบรายการนี้
        </button>

      </div>

      <div class="reference-body"></div>
    `;

    const typeSelect = card.querySelector(".ref-type");
    const langSelect = card.querySelector(".ref-language");
    const body = card.querySelector(".reference-body");

    typeSelect.value = type;
    langSelect.value = lang === "en" ? "en" : "th";

    body.innerHTML = buildBody(type, ref);
    setupAuthorButtons(card);

    // เปลี่ยนประเภท → ฟอร์มใหม่ (รีเซ็ตฟิลด์ของประเภทนั้น)
    typeSelect.addEventListener("change", () => {
        const newType = typeSelect.value;
        body.innerHTML = buildBody(newType, {
            ref_type: newType,
            language: langSelect.value,
        });
        setupAuthorButtons(card);
    });

    /* 🟥 ADD: event ลบรายการเฉพาะรายการนี้ */
    const btnDelete = card.querySelector(".btn-delete-ref");

    btnDelete.addEventListener("click", () => {
        if (confirm(`ต้องการลบรายการที่ ${index} จริงหรือไม่?`)) {
            refs.splice(index - 1, 1);
            renderAll();
            scrollToLastCard(); // 🟢 AUTO SCROLL AFTER DELETE
        }
    });

    return card;
}

/* ------------------------ Render & Collect ------------------------ */

function renderAll() {
    container.innerHTML = "";
    refs.forEach((ref, idx) => {
        const card = createCard(ref, idx + 1);
        container.appendChild(card);
    });

    scrollToLastCard();     // 🟢 AUTO SCROLL ทุกครั้งหลัง render
}

function collectFromUI() {
    const result = [];
    document.querySelectorAll(".reference-item").forEach((card) => {
        const type = card.querySelector(".ref-type").value;
        const lang = card.querySelector(".ref-language").value;

        const obj = {
            ref_type: type,
            language: lang,
        };

        // authors list สำหรับ type 1,2
        const authorInputs = card.querySelectorAll(".author-input");
        const authors = [];
        authorInputs.forEach((i) => {
            const v = i.value.trim();
            if (v) authors.push(v);
        });

        switch (type) {
            case "1": // Website
                obj.authors = authors;
                obj.title = card.querySelector(".field-title").value || "";
                obj.url = card.querySelector(".field-url").value || "";
                obj.access_date =
                    card.querySelector(".field-access-date").value || "";
                break;

            case "2": // Book
                obj.authors = authors;
                obj.title = card.querySelector(".field-title").value || "";
                obj.print_count =
                    card.querySelector(".field-print-count").value || "";
                obj.city_print =
                    card.querySelector(".field-city-print").value || "";
                obj.publisher =
                    card.querySelector(".field-publisher").value || "";
                obj.y_print =
                    card.querySelector(".field-y-print").value || "";
                break;

            case "3": // Article in book
                obj.article_author =
                    card.querySelector(".field-article-author").value || "";
                obj.article_title =
                    card.querySelector(".field-article-title").value || "";
                obj.editor = card.querySelector(".field-editor").value || "";
                obj.book_title =
                    card.querySelector(".field-book-title").value || "";
                obj.city_print =
                    card.querySelector(".field-city-print").value || "";
                obj.publisher =
                    card.querySelector(".field-publisher").value || "";
                obj.y_print =
                    card.querySelector(".field-y-print").value || "";
                obj.pages = card.querySelector(".field-pages").value || "";
                break;

            case "4": // Multimedia
                obj.author = card.querySelector(".field-author").value || "";
                obj.title = card.querySelector(".field-title").value || "";
                obj.format = card.querySelector(".field-format").value || "";
                obj.city_prod =
                    card.querySelector(".field-city-prod").value || "";
                obj.publisher =
                    card.querySelector(".field-publisher").value || "";
                obj.y_prod =
                    card.querySelector(".field-y-prod").value || "";
                break;

            case "5": // Journal article
                obj.author = card.querySelector(".field-author").value || "";
                obj.article_title =
                    card.querySelector(".field-article-title").value || "";
                obj.journal_name =
                    card.querySelector(".field-journal-name").value || "";
                obj.pub_date =
                    card.querySelector(".field-pub-date").value || "";
                obj.volume_issue =
                    card.querySelector(".field-volume-issue").value || "";
                obj.pages = card.querySelector(".field-pages").value || "";
                break;

            case "6": // DB article
                obj.author = card.querySelector(".field-author").value || "";
                obj.article_title =
                    card.querySelector(".field-article-title").value || "";
                obj.journal_name =
                    card.querySelector(".field-journal-name").value || "";
                obj.resource_type =
                    card.querySelector(".field-resource-type").value || "";
                obj.db_update_date =
                    card.querySelector(".field-db-update-date").value || "";
                obj.access_date =
                    card.querySelector(".field-access-date").value || "";
                obj.url = card.querySelector(".field-url").value || "";
                break;

            case "7": // Conf proceedings
                obj.editor = card.querySelector(".field-editor").value || "";
                obj.title = card.querySelector(".field-title").value || "";
                obj.conference_name =
                    card.querySelector(".field-conference-name").value || "";
                obj.conference_date =
                    card.querySelector(".field-conference-date").value || "";
                obj.conference_location =
                    card.querySelector(
                        ".field-conference-location"
                    ).value || "";
                obj.city_print =
                    card.querySelector(".field-city-print").value || "";
                obj.publisher =
                    card.querySelector(".field-publisher").value || "";
                obj.y_print =
                    card.querySelector(".field-y-print").value || "";
                break;

            case "8": // Conf presentation
                obj.presenter =
                    card.querySelector(".field-presenter").value || "";
                obj.presentation_title =
                    card.querySelector(
                        ".field-presentation-title"
                    ).value || "";
                obj.editor = card.querySelector(".field-editor").value || "";
                obj.conference_name =
                    card.querySelector(".field-conference-name").value || "";
                obj.conference_date =
                    card.querySelector(".field-conference-date").value || "";
                obj.conference_location =
                    card.querySelector(
                        ".field-conference-location"
                    ).value || "";
                obj.city_print =
                    card.querySelector(".field-city-print").value || "";
                obj.publisher =
                    card.querySelector(".field-publisher").value || "";
                obj.y_print =
                    card.querySelector(".field-y-print").value || "";
                obj.page = card.querySelector(".field-page").value || "";
                break;

            case "9": // Newspaper article
                obj.author = card.querySelector(".field-author").value || "";
                obj.article_title =
                    card.querySelector(".field-article-title").value || "";
                obj.newspaper_name =
                    card.querySelector(".field-newspaper-name").value || "";
                obj.pub_date =
                    card.querySelector(".field-pub-date").value || "";
                obj.section = card.querySelector(".field-section").value || "";
                obj.page = card.querySelector(".field-page").value || "";
                break;
        }

        result.push(obj);
    });

    return result;
}

/* ------------------------ Init ------------------------ */

document.addEventListener("DOMContentLoaded", () => {
    container = document.getElementById("references-container");

    refs = loadInitialRefs();
    if (!refs.length) {
        refs.push(defaultRef());
    }

    renderAll();

    // กดเพิ่มรายการ → เก็บค่าปัจจุบันก่อน แล้วค่อยเพิ่ม
    document
        .getElementById("btn-add-ref")
        .addEventListener("click", () => {
            refs = collectFromUI();
            refs.push(defaultRef());
            renderAll();
            scrollToLastCard();  // 🟢 SCROLL หลังเพิ่มรายการ
        });


    // ก่อน submit → อัพเดต references_json
    document
        .getElementById("referForm")
        .addEventListener("submit", () => {
            const data = collectFromUI();
            document.getElementById("references_json").value =
                JSON.stringify(data);

            // ตั้ง flag ให้ scroll ลงหลัง reload
            sessionStorage.setItem("scrollToLastRef", "1");
        });

    // scroll ลงหลัง reload ถ้ามี flag
   setTimeout(() => {
      scrollAfterReloadIfNeeded();

      // เรียกซ้ำอีกรอบหลัง DOM เสถียรจริง
      setTimeout(() => {
          scrollAfterReloadIfNeeded();
      }, 300);

  }, 300);

});
