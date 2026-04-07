
/* ---------- ป้องกันการกดย้อนกลับ (Prevent Browser Back) ---------- */
function preventBack() {
    // ผลักดัน State ปัจจุบันเข้าสู่ History ซ้ำๆ
    window.history.pushState(null, null, window.location.href);
    
    window.onpopstate = function() {
        // เมื่อมีการกดย้อนกลับ (popstate) ให้ดันกลับไปข้างหน้า 1 step
        window.history.pushState(null, null, window.location.href);
        
        // (Option) แสดงแจ้งเตือนสั้นๆ ผ่าน alertBox ที่คุณมีอยู่แล้ว
        if (typeof alertBox !== 'undefined') {
            alertBox.show("ไม่อนุญาตให้กดย้อนกลับในขณะใช้งานระบบ", "warning", 2000);
        }
    };
}

// เรียกใช้งานทันทีเมื่อโหลดหน้าเว็บ
document.addEventListener('DOMContentLoaded', function() {
    preventBack();
});

document.addEventListener('DOMContentLoaded', function() {
    const sidebar = document.getElementById('sidebar');
    const mainNavigation = document.getElementById('main-navigation');
    const chapterOutline = document.getElementById('chapter-outline');
    const chapterNavigation = document.getElementById('chapter-navigation');
    const workingArea = document.getElementById('working-area');

    // === ปุ่มยุบ/ขยาย sidebar ทั้งแถบ ===
    const sidebarToggleButtons = document.querySelectorAll('.sidebar-toggle');

    sidebarToggleButtons.forEach(btn => {
        btn.addEventListener('click', function (e) {
            e.stopPropagation();
            sidebar.classList.toggle('collapsed');
        });
    });

    // === 1. ข้อมูลโครงสร้างบทพร้อม Keywords สำหรับค้นหา ===
    const chapterOutlines = {
        1: [
            { title: "บทที่ 1 - บทนำ", type: "main", keywords: ["บทที่ 1", "บทนำ"] },
            { title: "1.1 ความเป็นมาและความสำคัญของปัญหา", type: "section", keywords: ["1.1", "ความเป็นมา"] },
            { title: "1.2 วัตถุประสงค์ของการวิจัย", type: "section", keywords: ["1.2", "วัตถุประสงค์"] },
            { title: "1.3 สมมติฐานของการวิจัย", type: "section", keywords: ["1.3", "สมมติฐาน"] },
            { title: "1.4 ขอบเขตของการวิจัย", type: "section", keywords: ["1.4", "ขอบเขต"] },
            { title: "1.5 ข้อตกลงเบื้องต้น", type: "section", keywords: ["1.5", "ข้อตกลง"] },
            { title: "1.6 นิยามศัพท์เฉพาะ", type: "section", keywords: ["1.6", "นิยาม"] },
            { title: "1.7 ประโยชน์ที่คาดว่าจะได้รับ", type: "section", keywords: ["1.7", "ประโยชน์"] }
        ],
        2: [
            { title: "บทที่ 2 - ทฤษฎีและงานที่เกี่ยวข้อง", type: "main", keywords: ["บทที่ 2", "ทฤษฎี"] },
            { title: "2.1 ทฤษฎีพื้นฐาน", type: "section", keywords: ["2.1"] },
            { title: "2.2 งานวิจัยที่เกี่ยวข้อง", type: "section", keywords: ["2.2"] },
            { title: "2.3 สรุป", type: "section", keywords: ["2.3", "สรุป"] }
        ],
        3: [
            { title: "บทที่ 3 - วิธีการดำเนินงาน", type: "main", keywords: ["บทที่ 3", "วิธี"] },
            { title: "3.1 วิธีการวิจัย", type: "section", keywords: ["3.1"] },
            { title: "3.2 เครื่องมือที่ใช้", type: "section", keywords: ["3.2", "เครื่องมือ"] },
            { title: "3.3 ขั้นตอนการดำเนินงาน", type: "section", keywords: ["3.3", "ขั้นตอน"] }
        ],
        4: [
            { title: "บทที่ 4 - ผลการดำเนินงาน", type: "main", keywords: ["บทที่ 4", "ผลการดำเนินงาน"] },
            { title: "4.1 ผลการทดสอบ", type: "section", keywords: ["4.1", "ผลการทดสอบ"] },
            { title: "4.2 การวิเคราะห์ผล", type: "section", keywords: ["4.2", "วิเคราะห์"] },
            { title: "4.3 การประเมินผล", type: "section", keywords: ["4.3", "ประเมิน"] }
        ],
        5: [
            { title: "บทที่ 5 - สรุปและข้อเสนอแนะ", type: "main", keywords: ["บทที่ 5", "สรุป"] },
            { title: "5.1 สรุปผลการดำเนินงาน", type: "section", keywords: ["5.1", "สรุปผล"] },
            { title: "5.2 อภิปรายผล", type: "section", keywords: ["5.2", "อภิปราย"] },
            { title: "5.3 ข้อเสนอแนะ", type: "section", keywords: ["5.3", "ข้อเสนอแนะ"] }
        ]
    };

    // === จัดการการคลิกเมนูหลัก (Main Navigation) ===
    mainNavigation.addEventListener('click', function (e) {
        const navItem = e.target.closest('.nav-item');
        if (!navItem) return;

        const url = navItem.dataset.url;
        const type = navItem.dataset.type;
        const chapter = navItem.dataset.chapter;

        // ลบคลาส active เดิม
        document.querySelectorAll('.nav-item').forEach(item => {
            item.classList.remove('active');
        });

        // ใส่คลาส active ให้ตัวที่เลือก
        navItem.classList.add('active');

        if (type === 'chapter') {
            showChapterOutline(chapter);
            loadChapterContent(url, chapter);
        } else {
            chapterOutline.style.display = 'none';
            loadMainContent(url);
        }
    });

    // === Event listener สำหรับคลิกหัวข้อย่อย (ใช้ event delegation ครั้งเดียว) ===
    chapterNavigation.addEventListener('click', function(e) {
        const outlineItem = e.target.closest('.outline-item');
        if (!outlineItem) return;

        e.preventDefault();
        e.stopPropagation();

        // ลบ active class จากทุก item
        document.querySelectorAll('.outline-item').forEach(item => {
            item.classList.remove('active');
        });

        // เพิ่ม active class ให้ item ที่คลิก
        outlineItem.classList.add('active');

        // ดึง keywords จาก dataset
        const keywords = outlineItem.dataset.keywords;
        console.log('Clicked outline item with keywords:', keywords);
        
        if (keywords) {
            enhancedScrollToSection(keywords);
        } else {
            console.warn('No keywords found for outline item');
        }
    });

    // === 2. ฟังก์ชันดึงข้อมูลหัวข้อจริงจาก DOM (เหมือน views_contents.py) ===
    function extractChapterOutlineFromDOM(iframeDoc, chapter) {
        const outline = [];
        
        try {
            // เพิ่มหัวข้อหลัก (บทที่ X)
            const chapterTitle = `บทที่ ${chapter}`;
            outline.push({
                title: chapterTitle,
                type: 'main',
                keywords: [`บทที่ ${chapter}`, chapterTitle]
            });

            // ดึงข้อมูลเฉพาะจาก main sections container (ไม่รวม intro sections)
            // สำหรับบทที่ 1: ใช้ #sections-container
            // สำหรับบทอื่น: ใช้ #sections-container หรือ container หลัก
            const mainContainer = iframeDoc.querySelector('#sections-container, .chapter1-sections-wrapper, .sections-container');
            
            // ถ้าไม่เจอ container หลัก ให้ใช้ body แต่ข้าม intro area
            let sectionCards;
            if (mainContainer) {
                // ดึงเฉพาะจาก container หลัก
                sectionCards = mainContainer.querySelectorAll('.chapter-section-card');
                console.log(`Found main container, extracting ${sectionCards.length} sections`);
            } else {
                // ดึงทั้งหมดแต่จะกรอง intro sections ออก
                const allCards = iframeDoc.querySelectorAll('.chapter-section-card');
                const introArea = iframeDoc.querySelector('.intro-content-wrapper, .intro-nodes, #intro-paras, #intro-nodes');
                
                sectionCards = Array.from(allCards).filter(card => {
                    // ข้าม cards ที่อยู่ใน intro area
                    if (introArea && introArea.contains(card)) {
                        return false;
                    }
                    // ข้าม cards ที่อยู่ใน intro section
                    const introSection = card.closest('.section-card-outer');
                    if (introSection) {
                        const sectionTitle = introSection.querySelector('.section-title-head');
                        if (sectionTitle && sectionTitle.textContent.includes('บทนำ')) {
                            return false;
                        }
                    }
                    return true;
                });
                console.log(`No main container found, filtering ${sectionCards.length} main sections from ${allCards.length} total`);
            }
            
            // เก็บข้อมูล sections พร้อม badge number เพื่อตรวจสอบซ้ำ
            const sectionsMap = new Map(); // key: badgeNo, value: {card, title, keywords}
            
            sectionCards.forEach((card) => {
                const badge = card.querySelector('.badge-no');
                const titleInput = card.querySelector('.chapter-title-input');
                
                if (badge) {
                    const badgeText = badge.textContent.trim();
                    let titleText = '';
                    
                    // ดึง title จาก input value หรือ placeholder
                    if (titleInput) {
                        titleText = titleInput.value.trim();
                        if (!titleText) {
                            titleText = titleInput.placeholder || '';
                        }
                    }
                    
                    // ถ้าไม่มี title ให้ใช้ default title จาก badge number
                    if (!titleText && badgeText) {
                        const defaultItem = (chapterOutlines[chapter] || []).find(item => 
                            item.keywords && item.keywords[0] === badgeText
                        );
                        if (defaultItem) {
                            titleText = defaultItem.title.replace(badgeText + ' ', '');
                        }
                    }
                    
                    if (badgeText) {
                        // สร้าง keywords จาก badge number และ title
                        const keywords = [badgeText];
                        if (titleText && titleText !== titleInput?.placeholder) {
                            const titleWords = titleText.split(/\s+/).slice(0, 3).filter(w => w.length > 0);
                            keywords.push(...titleWords);
                        }
                        
                        const displayTitle = titleText ? `${badgeText} ${titleText}` : badgeText;
                        
                        // ตรวจสอบว่ามี badge number ซ้ำหรือไม่
                        if (sectionsMap.has(badgeText)) {
                            // ถ้าซ้ำ ให้เลือก card ที่อยู่ใน main container (ไม่ใช่ intro)
                            const existing = sectionsMap.get(badgeText);
                            const existingIsIntro = existing.card.closest('.intro-content-wrapper, .intro-nodes, #intro-paras') !== null;
                            const currentIsIntro = card.closest('.intro-content-wrapper, .intro-nodes, #intro-paras') !== null;
                            
                            // เลือก card ที่ไม่ใช่ intro (main section)
                            if (currentIsIntro && !existingIsIntro) {
                                // existing เป็น main section ดีกว่า ไม่ต้องเปลี่ยน
                                return;
                            } else if (!currentIsIntro && existingIsIntro) {
                                // current เป็น main section ดีกว่า ใช้ตัวนี้แทน
                                sectionsMap.set(badgeText, {
                                    card: card,
                                    title: displayTitle,
                                    keywords: keywords,
                                    badgeNo: badgeText
                                });
                            } else {
                                // ทั้งคู่เป็น main หรือทั้งคู่เป็น intro ให้ใช้ตัวที่เจอก่อน (existing)
                                // หรือถ้า current อยู่ใน main container ให้ใช้ current
                                if (mainContainer && mainContainer.contains(card) && !mainContainer.contains(existing.card)) {
                                    sectionsMap.set(badgeText, {
                                        card: card,
                                        title: displayTitle,
                                        keywords: keywords,
                                        badgeNo: badgeText
                                    });
                                }
                            }
                        } else {
                            // ยังไม่มี ให้เพิ่มเข้าไป
                            sectionsMap.set(badgeText, {
                                card: card,
                                title: displayTitle,
                                keywords: keywords,
                                badgeNo: badgeText
                            });
                        }
                    }
                }
            });

            // แปลง Map เป็น Array และเรียงตาม badge number
            const sectionsArray = Array.from(sectionsMap.values()).sort((a, b) => {
                // เรียงตาม badge number (เช่น "3.1" < "3.2" < "3.10")
                const aParts = a.badgeNo.split('.').map(Number);
                const bParts = b.badgeNo.split('.').map(Number);
                
                for (let i = 0; i < Math.max(aParts.length, bParts.length); i++) {
                    const aVal = aParts[i] || 0;
                    const bVal = bParts[i] || 0;
                    if (aVal !== bVal) {
                        return aVal - bVal;
                    }
                }
                return 0;
            });

            // เพิ่ม sections เข้า outline
            sectionsArray.forEach(section => {
                outline.push({
                    title: section.title,
                    type: 'section',
                    keywords: section.keywords,
                    badgeNo: section.badgeNo
                });
            });

            // ถ้าไม่พบข้อมูลจาก DOM ให้ใช้ default outline
            if (outline.length <= 1) {
                console.warn('No sections found in DOM, using default outline');
                return chapterOutlines[chapter] || [];
            }

            console.log(`Extracted ${outline.length - 1} unique main sections from DOM for chapter ${chapter}`);
            return outline;
        } catch (e) {
            console.error('Error extracting outline from DOM:', e);
            // Fallback to default outline
            return chapterOutlines[chapter] || [];
        }
    }

    // === 3. ฟังก์ชันแสดงเมนูย่อยของบท (ดึงข้อมูลจริงจาก DOM) ===
    function showChapterOutline(chapter) {
        // เริ่มต้นด้วย default outline (แสดงทันที)
        const defaultOutline = chapterOutlines[chapter] || [];
        renderOutline(defaultOutline);

        // พยายามดึงข้อมูลจริงจาก iframe
        const iframe = workingArea.querySelector('iframe');
        if (iframe) {
            try {
                const iframeDoc = iframe.contentDocument || iframe.contentWindow.document;
                if (iframeDoc && iframeDoc.body) {
                    // รอให้ DOM พร้อม
                    setTimeout(() => {
                        const realOutline = extractChapterOutlineFromDOM(iframeDoc, chapter);
                        if (realOutline.length > 1) { // มีข้อมูลมากกว่าแค่หัวข้อหลัก
                            renderOutline(realOutline);
                        }
                    }, 1000); // รอให้ js สร้าง DOM เสร็จ
                }
            } catch (e) {
                console.warn('Cannot access iframe to extract outline:', e);
            }
        }
    }

    // === ฟังก์ชัน render outline ===
    function renderOutline(outline) {
        if (!outline || outline.length === 0) return;

        chapterNavigation.innerHTML = '';

        outline.forEach((item) => {
            const outlineItem = document.createElement('div');
            outlineItem.className = 'outline-item';
            
            // เก็บ keywords ไว้ใน attribute
            outlineItem.dataset.keywords = item.keywords.join(',');
            if (item.badgeNo) {
                outlineItem.dataset.badgeNo = item.badgeNo;
            }

            if (item.type === 'main') {
                outlineItem.className += ' outline-main';
                outlineItem.innerHTML = `<span>${item.title}</span>`;
            } else if (item.type === 'section') {
                outlineItem.className += ' outline-section';
                outlineItem.innerHTML = `<span>${item.title}</span>`;
            }

            chapterNavigation.appendChild(outlineItem);
        });

        chapterOutline.style.display = 'block';
    }

    function loadChapterContent(url, chapter) {
        workingArea.innerHTML = `
            <div class="loading-message">
                <div class="spinner"></div>
                <p>กำลังโหลดเนื้อหาบทที่ ${chapter}...</p>
            </div>
        `;
        
        // แสดง outline เริ่มต้นก่อน
        showChapterOutline(chapter);
        
        setTimeout(() => {
            createIframe(url, chapter);
        }, 700);
    }

    function loadMainContent(url) {
        workingArea.innerHTML = `
            <div class="loading-message">
                <div class="spinner"></div>
                <p>กำลังโหลดเนื้อหา...</p>
            </div>
        `;
        setTimeout(() => {
            createIframe(url, null);
        }, 500);
    }

    function createIframe(url, chapter) {
        const iframe = document.createElement('iframe');
        iframe.src = url;
        iframe.id = 'content-iframe';
        iframe.style.width = '100%';
        iframe.style.minHeight = '800px';
        iframe.style.border = 'none';
        iframe.scrolling = 'yes';
        
        // เมื่อ iframe โหลดเสร็จ
        iframe.onload = function() {
            adjustIframeHeight(this);
            
            // ปิด Loading ทันทีเมื่อ iframe โหลดหน้าใหม่เสร็จ
            hideLoader();
            
            // ตั้งค่าดักจับปุ่มภายใน iframe (เช่นปุ่มดาวน์โหลด)
            setupIframeInterceptors(this);
            
            // ถ้าเป็น chapter ให้ดึงข้อมูล outline จริง
            if (chapter) {
                // รอให้ script ใน iframe รันเสร็จก่อนดึง outline
                setTimeout(() => {
                    try {
                        const iframeDoc = this.contentDocument || this.contentWindow.document;
                        if (iframeDoc && iframeDoc.body) {
                            const realOutline = extractChapterOutlineFromDOM(iframeDoc, chapter);
                            if (realOutline.length > 1) {
                                renderOutline(realOutline);
                                console.log('Updated outline from DOM:', realOutline);
                            }
                        }
                    } catch (e) {
                        console.warn('Cannot update outline from iframe:', e);
                    }
                }, 1500); // รอให้ chapter_1.js สร้าง DOM เสร็จ
            }
        };
        
        workingArea.innerHTML = '';
        workingArea.appendChild(iframe);
    }

    // ==========================================
    // 3. ฟังก์ชันเลื่อนหาหัวข้อ (ฉบับแก้ไขรองรับ chapter_1.js)
    // ==========================================
    
    function enhancedScrollToSection(keywords) {
        const iframe = workingArea.querySelector('iframe');
        if (!iframe) {
            showScrollIndicator('กรุณาโหลดบทก่อน');
            console.warn('No iframe found');
            return;
        }

        showScrollIndicator('กำลังค้นหาหัวข้อ...');
        console.log('Starting scroll to section with keywords:', keywords);

        // ฟังก์ชันตรวจสอบว่า iframe พร้อมหรือยัง
        let checkCount = 0;
        const maxChecks = 30;
        
        function checkIframeReady() {
            checkCount++;
            
            try {
                const iframeDoc = iframe.contentDocument || iframe.contentWindow.document;
                
                if (!iframeDoc || !iframeDoc.body) {
                    if (checkCount < maxChecks) {
                        setTimeout(checkIframeReady, 300);
                    } else {
                        console.error('Iframe not ready after max checks');
                        showScrollIndicator('เนื้อหายังไม่พร้อม');
                    }
                    return;
                }
                
                if (iframeDoc.readyState === 'complete' || iframeDoc.readyState === 'interactive') {
                    // ตรวจสอบว่ามี badge-no หรือยัง (แสดงว่า chapter_1.js รันเสร็จแล้ว)
                    const badges = iframeDoc.querySelectorAll('.badge-no');
                    
                    if (badges.length > 0 || checkCount > 10) {
                        console.log(`Iframe ready! Found ${badges.length} badges. Starting scroll...`);
                        setTimeout(() => {
                            attemptScroll(iframe, keywords, 0);
                        }, 500);
                    } else {
                        if (checkCount < maxChecks) {
                            setTimeout(checkIframeReady, 300);
                        } else {
                            console.warn('Timeout waiting for badges, attempting scroll anyway');
                            attemptScroll(iframe, keywords, 0);
                        }
                    }
                } else {
                    if (checkCount < maxChecks) {
                        setTimeout(checkIframeReady, 300);
                    } else {
                        console.error('Iframe document not ready');
                        showScrollIndicator('เนื้อหายังไม่พร้อม');
                    }
                }
            } catch (e) {
                console.warn('Error checking iframe:', e);
                if (checkCount < maxChecks) {
                    setTimeout(checkIframeReady, 500);
                } else {
                    console.error('Cannot access iframe after multiple attempts');
                    showScrollIndicator('ไม่สามารถเข้าถึงเนื้อหาได้');
                }
            }
        }

        // เริ่มตรวจสอบ
        checkIframeReady();
    }

    function attemptScroll(iframe, keywordsString, attemptCount) {
        const maxAttempts = 20;
        let iframeDoc;
        
        try {
            iframeDoc = iframe.contentDocument || iframe.contentWindow.document;
        } catch (e) {
            console.warn('Cannot access iframe content:', e);
            if (attemptCount < maxAttempts) {
                setTimeout(() => {
                    attemptScroll(iframe, keywordsString, attemptCount + 1);
                }, 300);
            }
            return;
        }
        
        // ตรวจสอบว่า iframe document พร้อมหรือยัง
        if (!iframeDoc || !iframeDoc.body) {
            console.log(`Attempt ${attemptCount + 1}: Iframe not ready yet`);
            if (attemptCount < maxAttempts) {
                setTimeout(() => {
                    attemptScroll(iframe, keywordsString, attemptCount + 1);
                }, 300);
            }
            return;
        }

        const keywords = keywordsString.split(',').map(k => k.trim());
        const targetNumber = keywords[0];
        const searchText = keywords.length > 1 ? keywords[1] : null;
        
        console.log(`Attempt ${attemptCount + 1}: Searching for "${targetNumber}"${searchText ? ` (${searchText})` : ''}`);
        
        let targetElement = null;

        // --- วิธีที่ 1: ค้นหาจาก Badge Number (แม่นยำที่สุด) ---
        // ตรวจสอบชื่อซ้ำและเลือกหัวข้อหลักจริงๆ (ไม่ใช่ intro section)
        try {
            const badges = iframeDoc.querySelectorAll('.badge-no');
            console.log(`Found ${badges.length} badges`);
            
            const mainContainer = iframeDoc.querySelector('#sections-container, .chapter1-sections-wrapper, .sections-container');
            const introArea = iframeDoc.querySelector('.intro-content-wrapper, .intro-nodes, #intro-paras, #intro-nodes');
            
            const matchingElements = [];
            
            for (let badge of badges) {
                const badgeText = badge.textContent.trim();
                console.log(`Checking badge: "${badgeText}"`);
                
                if (badgeText === targetNumber) {
                    const card = badge.closest('.chapter-section-card') || 
                                badge.closest('.section-card-outer') ||
                                badge.closest('.para-row') || 
                                badge.parentElement;
                    
                    if (card) {
                        // ตรวจสอบว่าเป็น intro section หรือ main section
                        const isIntro = introArea && introArea.contains(card);
                        const isInMainContainer = mainContainer && mainContainer.contains(card);
                        
                        // ตรวจสอบจาก parent section
                        const sectionCard = card.closest('.section-card-outer');
                        let isIntroSection = false;
                        if (sectionCard) {
                            const sectionTitle = sectionCard.querySelector('.section-title-head');
                            if (sectionTitle && sectionTitle.textContent.includes('บทนำ')) {
                                isIntroSection = true;
                            }
                        }
                        
                        matchingElements.push({
                            element: card,
                            isIntro: isIntro || isIntroSection,
                            isInMainContainer: isInMainContainer,
                            priority: isInMainContainer ? 2 : (isIntro ? 0 : 1) // main container = สูงสุด, intro = ต่ำสุด
                        });
                    }
                }
            }
            
            // ถ้าเจอหลายตัว ให้เลือกตัวที่มี priority สูงสุด (main section)
            if (matchingElements.length > 0) {
                // เรียงตาม priority (สูงสุดก่อน)
                matchingElements.sort((a, b) => b.priority - a.priority);
                
                targetElement = matchingElements[0].element;
                
                if (matchingElements.length > 1) {
                    console.log(`Found ${matchingElements.length} elements with badge "${targetNumber}", selecting main section (priority: ${matchingElements[0].priority})`);
                    console.log('All matches:', matchingElements.map(m => ({
                        isIntro: m.isIntro,
                        isInMainContainer: m.isInMainContainer,
                        priority: m.priority
                    })));
                } else {
                    console.log('Found element by badge:', targetElement);
                }
            }
        } catch (e) {
            console.warn('Error searching badges:', e);
        }

        // --- วิธีที่ 2: ถ้าไม่เจอ Badge ให้หาจาก Input Title (ชื่อหัวข้อ) ---
        if (!targetElement && searchText) {
            try {
                const titleInputs = iframeDoc.querySelectorAll('.chapter-title-input');
                console.log(`Found ${titleInputs.length} title inputs`);
                
                for (let input of titleInputs) {
                    const inputValue = input.value.trim();
                    console.log(`Checking input: "${inputValue}"`);
                    
                    if (inputValue.includes(searchText)) {
                        targetElement = input.closest('.chapter-section-card') || 
                                       input.closest('.section-card-outer') ||
                                       input.parentElement;
                        console.log('Found element by input:', targetElement);
                        break;
                    }
                }
            } catch (e) {
                console.warn('Error searching inputs:', e);
            }
        }

        // --- วิธีที่ 3: หาจาก Badge ที่ใกล้เคียง (กรณีเลขไม่ตรงเป๊ะ) ---
        if (!targetElement) {
            try {
                const badges = iframeDoc.querySelectorAll('.badge-no');
                for (let badge of badges) {
                    const badgeText = badge.textContent.trim();
                    if (badgeText.startsWith(targetNumber + '.') || badgeText === targetNumber) {
                        targetElement = badge.closest('.chapter-section-card') || 
                                       badge.closest('.section-card-outer') ||
                                       badge.parentElement;
                        console.log('Found element by partial badge match:', targetElement);
                        break;
                    }
                }
            } catch (e) {
                console.warn('Error searching partial badges:', e);
            }
        }

        // --- วิธีที่ 4: หาจาก Text Content (เผื่อเป็นหน้า View โหมดอ่าน) ---
        if (!targetElement) {
            try {
                const allElements = iframeDoc.querySelectorAll('h1, h2, h3, h4, h5, span, div, legend, strong, .section-title-head');
                for (let el of allElements) {
                    if (el.tagName === 'SCRIPT' || el.tagName === 'STYLE') continue;
                    
                    const text = el.textContent.trim();
                    if (text.includes(targetNumber) || (searchText && text.includes(searchText))) {
                        targetElement = el.closest('.chapter-section-card') || 
                                       el.closest('.section-card-outer') ||
                                       el.closest('section') ||
                                       el;
                        console.log('Found element by text content:', targetElement);
                        break;
                    }
                }
            } catch (e) {
                console.warn('Error searching text content:', e);
            }
        }

        // === ตรวจสอบผลลัพธ์ ===
        if (targetElement) {
            console.log('Element found! Scrolling to:', targetElement);
            
            try {
                const iframeWindow = iframe.contentWindow;
                const iframeDoc = iframe.contentDocument || iframeWindow.document;
                
                // วิธีหลัก: ใช้ scrollTo โดยคำนวณตำแหน่งจาก getBoundingClientRect
                // getBoundingClientRect ให้ตำแหน่งเทียบกับ viewport ของ iframe
                const elementRect = targetElement.getBoundingClientRect();
                const currentScrollY = iframeWindow.scrollY || iframeWindow.pageYOffset || 0;
                const currentScrollX = iframeWindow.scrollX || iframeWindow.pageXOffset || 0;
                
                // คำนวณตำแหน่ง scroll: current scroll + element position - offset (80px)
                // ใช้ 80px เพื่อให้ element อยู่ใกล้ด้านบนแต่ไม่ชิดเกินไป
                const scrollPosition = currentScrollY + elementRect.top - 80;
                
                console.log('Scroll calculation:', {
                    currentScrollY: currentScrollY,
                    elementTop: elementRect.top,
                    elementBottom: elementRect.bottom,
                    viewportHeight: iframeWindow.innerHeight,
                    calculatedPosition: scrollPosition,
                    finalPosition: Math.max(0, scrollPosition)
                });
                
                // ตรวจสอบว่า element อยู่ใน viewport หรือไม่
                const isInViewport = elementRect.top >= 0 && 
                                    elementRect.top < iframeWindow.innerHeight &&
                                    elementRect.bottom > 0;
                
                if (!isInViewport || Math.abs(elementRect.top) > 50) {
                    // เลื่อนไปยังตำแหน่งที่คำนวณได้
                    iframeWindow.scrollTo({
                        top: Math.max(0, scrollPosition),
                        left: currentScrollX,
                        behavior: 'smooth'
                    });
                    
                    console.log('Scrolling to position:', Math.max(0, scrollPosition));
                } else {
                    console.log('Element already in good position, no scroll needed');
                }
                
                // ตรวจสอบว่า scroll ทำงานจริงหรือไม่
                setTimeout(() => {
                    const scrollAfter = iframeWindow.scrollY || iframeWindow.pageYOffset || 0;
                    const newElementRect = targetElement.getBoundingClientRect();
                    const isInViewport = newElementRect.top >= 0 && 
                                        newElementRect.top < iframeWindow.innerHeight &&
                                        newElementRect.bottom > 0;
                    
                    console.log('After scroll check:', {
                        scrollAfter: scrollAfter,
                        elementTopAfter: newElementRect.top,
                        scrollDiff: scrollAfter - currentScrollY,
                        isInViewport: isInViewport,
                        viewportHeight: iframeWindow.innerHeight
                    });
                    
                    // ถ้ายังไม่อยู่ใน viewport ให้ลองวิธีอื่น
                    if (!isInViewport || Math.abs(newElementRect.top) > 100) {
                        console.warn('Element still not in good position, trying alternative methods...');
                        
                        // วิธีที่ 1: ใช้ scrollIntoView
                        try {
                            targetElement.scrollIntoView({
                                behavior: 'smooth',
                                block: 'start',
                                inline: 'nearest'
                            });
                            
                            // รออีกนิดแล้วตรวจสอบอีกครั้ง
                            setTimeout(() => {
                                const finalRect = targetElement.getBoundingClientRect();
                                const finalScroll = iframeWindow.scrollY || iframeWindow.pageYOffset || 0;
                                console.log('After scrollIntoView:', {
                                    finalScroll: finalScroll,
                                    elementTop: finalRect.top,
                                    isInViewport: finalRect.top >= 0 && finalRect.top < iframeWindow.innerHeight
                                });
                                
                                highlightElement(targetElement);
                                showScrollIndicator(`เจอหัวข้อ ${targetNumber} แล้ว`);
                            }, 400);
                            
                        } catch (e) {
                            console.error('scrollIntoView failed:', e);
                            
                            // วิธีที่ 2: ใช้ scrollTo อีกครั้งด้วยตำแหน่งที่คำนวณใหม่
                            const newScrollPos = (iframeWindow.scrollY || 0) + newElementRect.top - 100;
                            iframeWindow.scrollTo({
                                top: Math.max(0, newScrollPos),
                                behavior: 'smooth'
                            });
                            
                            setTimeout(() => {
                                highlightElement(targetElement);
                                showScrollIndicator(`เจอหัวข้อ ${targetNumber} แล้ว`);
                            }, 400);
                        }
                    } else {
                        // Element อยู่ใน viewport แล้ว
                        highlightElement(targetElement);
                        showScrollIndicator(`เจอหัวข้อ ${targetNumber} แล้ว`);
                    }
                }, 600);
                
                console.log('Successfully initiated scroll to:', targetNumber);
                
            } catch (e) {
                console.error('Error scrolling with scrollTo:', e);
                
                // Fallback: ใช้ scrollIntoView
                try {
                    targetElement.scrollIntoView({
                        behavior: 'smooth',
                        block: 'start',
                        inline: 'nearest'
                    });
                    
                    setTimeout(() => {
                        highlightElement(targetElement);
                        showScrollIndicator(`เจอหัวข้อ ${targetNumber} แล้ว`);
                    }, 500);
                    
                } catch (e2) {
                    console.error('scrollIntoView also failed:', e2);
                    
                    // วิธีสุดท้าย: ใช้ offsetTop
                    try {
                        const iframeWindow = iframe.contentWindow;
                        const iframeDoc = iframe.contentDocument || iframeWindow.document;
                        
                        let offsetTop = 0;
                        let element = targetElement;
                        
                        while (element && element !== iframeDoc.body && element !== iframeDoc.documentElement) {
                            offsetTop += element.offsetTop;
                            element = element.offsetParent;
                        }
                        
                        const scrollPosition = Math.max(0, offsetTop - 100);
                        iframeWindow.scrollTo({
                            top: scrollPosition,
                            behavior: 'smooth'
                        });
                        
                        setTimeout(() => {
                            highlightElement(targetElement);
                            showScrollIndicator(`เจอหัวข้อ ${targetNumber} แล้ว`);
                        }, 500);
                        
                        console.log('Successfully scrolled using offsetTop:', scrollPosition);
                        
                    } catch (e3) {
                        console.error('All scroll methods failed:', e3);
                        // แค่ highlight แม้ scroll ไม่ได้
                        highlightElement(targetElement);
                        showScrollIndicator(`พบหัวข้อแต่ไม่สามารถเลื่อนได้`);
                    }
                }
            }
            
        } else {
            // ยังไม่เจอ... ลองใหม่ถ้ายังไม่ครบจำนวนครั้ง
            if (attemptCount < maxAttempts) {
                console.log(`Attempt ${attemptCount + 1}/${maxAttempts}: Element not found, retrying...`);
                setTimeout(() => {
                    attemptScroll(iframe, keywordsString, attemptCount + 1);
                }, 500);
            } else {
                console.warn('Give up searching for:', keywordsString);
                const badges = iframeDoc.querySelectorAll('.badge-no');
                console.log('Available badges:', Array.from(badges).map(b => b.textContent.trim()));
                showScrollIndicator(`ไม่พบหัวข้อ "${targetNumber}"`);
            }
        }
    }

    function highlightElement(element) {
        const originalTransition = element.style.transition;
        const originalBg = element.style.backgroundColor;
        const originalBorder = element.style.border;

        element.style.transition = 'all 0.5s ease';
        element.style.backgroundColor = 'rgba(255, 235, 59, 0.2)'; // เหลืองอ่อน
        element.style.border = '2px solid #f1c40f'; // ขอบเหลือง
        element.style.borderRadius = '8px';

        setTimeout(() => {
            element.style.backgroundColor = originalBg || 'transparent';
            element.style.border = originalBorder || 'none';
            // ไม่ลบ border-radius ทิ้งทันทีเผื่อ layout พัง
            setTimeout(() => {
                element.style.transition = originalTransition;
            }, 500);
        }, 2000);
    }

    // === ฟังก์ชันแสดง Scroll Indicator ===
    function showScrollIndicator(message) {
        let indicator = document.querySelector('.scroll-indicator');
        if (!indicator) {
            indicator = document.createElement('div');
            indicator.className = 'scroll-indicator';
            document.body.appendChild(indicator);
        }
        
        indicator.textContent = message;
        indicator.classList.add('show');
        
        setTimeout(() => {
            indicator.classList.remove('show');
        }, 2000);
    }

    // === ฟังก์ชันปรับความสูง iframe ===
    window.adjustIframeHeight = function(iframe) {
        try {
            const iframeDoc = iframe.contentDocument || iframe.contentWindow.document;
            const height = Math.max(
                iframeDoc.body.scrollHeight,
                iframeDoc.body.offsetHeight,
                iframeDoc.documentElement.clientHeight,
                iframeDoc.documentElement.scrollHeight,
                iframeDoc.documentElement.offsetHeight
            );
            iframe.style.height = Math.max(height + 50, 800) + 'px';
            iframe.style.minHeight = '800px';
        } catch (e) {
            iframe.style.height = '800px';
            iframe.style.minHeight = '800px';
        }
    };
})

// ==========================================
// ฟังก์ชันเลื่อนไปยังปุ่ม Action (บันทึก/สร้างเอกสาร) - ฉบับปรับปรุง
// ==========================================
function scrollToCreateDoc() {
    const iframe = document.getElementById('content-iframe');
    const fabBtn = document.getElementById('btn-scroll-bottom');

    // 1. กรณีไม่มี Iframe (อาจจะอยู่ที่หน้า Dashboard หรือหน้าอื่น)
    if (!iframe) {
        console.log('[parent] no iframe, scrolling parent window to bottom');
        window.scrollTo({ top: document.body.scrollHeight, behavior: 'smooth' });
        return;
    }

    // 2. พยายามเข้าถึง Iframe Document
    let iframeWin, iframeDoc;
    try {
        iframeWin = iframe.contentWindow;
        iframeDoc = iframe.contentDocument || iframeWin.document;
    } catch (err) {
        console.warn('[parent] cannot access iframe (cross-origin?)', err);
        return;
    }

    // --- รายชื่อ Selector และคำค้นหาที่ครอบคลุมทั้ง "สร้าง" และ "บันทึก" ---
    const selectors = [
        'button[type="submit"]',        // ปุ่ม Submit ทุกประเภท (สำคัญสำหรับหน้า Setup)
        '.btn-primary',                 // ปุ่มหลัก (สีน้ำเงิน)
        '#create-document', 
        '.btn-create-doc', 
        '.create-doc-btn', 
        '[data-action="create-doc"]', 
        '[data-action="save"]'
    ];
    
    const texts = [
        'บันทึก',       // รองรับคำว่า "บันทึกข้อมูล"
        'save', 
        'สร้างเอกสาร', 
        'สร้าง ไฟล์', 
        'create', 
        'generate',
        'submit'
    ];

    function findTarget(doc) {
        // หาจาก Selector ก่อน
        for (const s of selectors) {
            const els = doc.querySelectorAll(s);
            // เลือกตัวสุดท้ายที่เจอ (มักจะเป็นปุ่มบันทึกด้านล่างสุด)
            if (els.length > 0) return els[els.length - 1]; 
        }
        
        // ถ้าไม่เจอ ให้หาจาก Text ในปุ่ม
        const buttons = doc.querySelectorAll('button, a.btn');
        for (let i = buttons.length - 1; i >= 0; i--) { // วนลูปจากล่างขึ้นบน
            const b = buttons[i];
            const t = (b.textContent || '').trim().toLowerCase();
            for (const check of texts) {
                if (t.includes(check.toLowerCase())) return b;
            }
        }
        return null;
    }

    // Retry Loop: รอให้ Iframe Render เสร็จ
    let attempts = 0;
    const maxAttempts = 15;
    const interval = 200;

    const tryFindAndScroll = () => {
        attempts++;
        let target = null;
        try {
            target = findTarget(iframeDoc);
        } catch (e) {
            target = null;
        }

        if (target) {
            console.log('[parent] Found action button:', target);
            
            // Highlight ปุ่มให้เห็นชัดๆ
            const originalTransition = target.style.transition;
            const originalOutline = target.style.outline;
            
            target.style.transition = 'all 0.3s ease';
            target.style.outline = '4px solid rgba(255, 193, 7, 0.8)'; // สีเหลืองทอง
            
            setTimeout(() => {
                target.style.outline = originalOutline || 'none';
                target.style.transition = originalTransition;
            }, 1500);

            // คำนวณตำแหน่งและเลื่อน
            // ใช้ scrollIntoView เป็นหลักเพราะแม่นยำกว่าใน Iframe
            try {
                target.scrollIntoView({ behavior: 'smooth', block: 'center' });
            } catch (e) {
                // Fallback ถ้า scrollIntoView ไม่ทำงาน
                const top = target.getBoundingClientRect().top + iframeWin.scrollY;
                iframeWin.scrollTo({ top: top - 100, behavior: 'smooth' });
            }

        } else {
            // ถ้าหาปุ่มไม่เจอ และพยายามครบแล้ว -> เลื่อนลงล่างสุดของ Iframe แทน (Fallback สุดท้าย)
            if (attempts >= maxAttempts) {
                console.log('[parent] Button not found, scrolling to bottom of Iframe');
                const scrollHeight = iframeDoc.body.scrollHeight || iframeDoc.documentElement.scrollHeight;
                iframeWin.scrollTo({ top: scrollHeight, behavior: 'smooth' });
            } else {
                // ยังไม่ครบจำนวนครั้ง ลองใหม่
                setTimeout(tryFindAndScroll, interval);
            }
        }
    };

    tryFindAndScroll();
}

// === ระบบ Loading Overlay ส่วนกลาง ===
let loadingTimeout = null;

function showLoader(message = "กำลังประมวลผล โปรดรอสักครู่...") {
    const overlay = document.getElementById('loading-overlay');
    const text = document.getElementById('loading-text');
    if (overlay && text) {
        text.textContent = message;
        overlay.style.display = 'flex';
        document.body.classList.add('loading-active');
        
        // ระบบ Timeout 30 วินาที ป้องกันหน้าจอค้าง
        clearTimeout(loadingTimeout);
        loadingTimeout = setTimeout(() => {
            console.warn('[Loader] Timeout reached (30s), hiding loader automatically.');
            hideLoader();
        }, 30000);
    }
}

function hideLoader() {
    const overlay = document.getElementById('loading-overlay');
    if (overlay) {
        overlay.style.display = 'none';
        document.body.classList.remove('loading-active');
        clearTimeout(loadingTimeout);
    }
}

// === ฟังก์ชันสำหรับดักจับปุ่มภายใน Iframe (เช่น ปุ่มสร้างเอกสาร) ===
function setupIframeInterceptors(iframe) {
    try {
        const iframeDoc = iframe.contentDocument || iframe.contentWindow.document;
        
        // ดักจับการ Click ทั้งหมดใน Iframe
        iframeDoc.addEventListener('click', async (e) => {
            const target = e.target.closest('button, a');
            if (!target) return;
            
            // ตรวจว่าเป็นปุ่มสร้างเอกสารหรือไม่ (สังเกตจาก value="generate_docx" หรือ "generate_doc")
            const isDownload = target.getAttribute('value') === 'generate_docx' || 
                             target.getAttribute('value') === 'generate_doc' ||
                             target.id === 'create-document';
                             
            if (isDownload && target.form) {
                const path = iframe.contentWindow.location.pathname.toLowerCase();
                // เฉพาะหน้าที่มีคำว่า 'chapter_' เท่านั้นที่ต้องการใช้ handleFetchDownload (บทที่ 1-5)
                // ส่วนหน้าอื่นๆ เช่น contents, researcher, abstract_ack, refer, certificate จะให้ Submit ปกติ
                const isChapterPage = path.includes('chapter_');
                
                console.log(`[Iframe Interceptor] Path: ${path}, isChapterPage: ${isChapterPage}`);

                if (isChapterPage) {
                    e.preventDefault();
                    console.log('[Iframe Interceptor] Chapter download detected, using Fetch...');
                    handleFetchDownload(target.form, target.getAttribute('value'));
                } else {
                    console.log('[Iframe Interceptor] Non-chapter download, bypassing Fetch (standard download used).');
                    // ไม่ต้อง e.preventDefault() ปล่อยให้ Submit ปกติ เพื่อดาวน์โหลดผ่าน Browser โดยตรง
                }
            }
        });
    } catch (err) {
        console.warn('[index.js] Cannot setup interceptors (maybe cross-origin content):', err);
    }
}

// === ฟังก์ชันจัดการ Download ด้วย Fetch + Blob (เพื่อให้รู้ว่า Promise คืนค่าตอนไหน) ===
async function handleFetchDownload(form, actionValue) {
    showLoader("ระบบกำลังสร้างเอกสาร และจะดาวน์โหลดให้ทันทีเมื่อเสร็จ...");
    
    // ดึง URL จากแอตทริบิวต์ action ของฟอร์มโดยตรง (ป้องกันการชนกับ input name="action")
    const actionUrl = form.getAttribute('action') || window.location.href;
    const formData = new FormData(form);
    formData.append('action', actionValue); // ระบุ action ที่ต้องการ

    try {
        const response = await fetch(actionUrl, {
            method: 'POST',
            body: formData,
            headers: {
                'X-CSRFToken': formData.get('csrfmiddlewaretoken') // ดึง CSRF จากฟอร์ม
            }
        });

        if (!response.ok) throw new Error(`Server returned ${response.status}`);

        // รับข้อมูลเป็น Blob
        const blob = await response.blob();
        if (blob.size === 0) throw new Error("Empty file returned");

        // สร้าง Link ดาวน์โหลด
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        
        // พยายามหาชื่อไฟล์จาก header หรือตั้งชื่อตาม Action
        let filename = 'document.docx';
        const disposition = response.headers.get('Content-Disposition');
        
        if (disposition && disposition.includes('filename=')) {
            // ปรับปรุงการดึงชื่อไฟล์ให้แม่นยำขึ้น
            const matches = /filename[^;=\n]*=((['"]).*?\2|[^;\n]*)/.exec(disposition);
            if (matches != null && matches[1]) {
                filename = matches[1].replace(/['"]/g, '');
            }
        } else {
            // Fallback ถ้าระบุชื่อไฟล์ไม่ได้: อิงตาม URL หรือ Action ที่ส่งไป
            const urlPath = window.location.pathname;
            if (urlPath.includes('contents')) {
                filename = 'contents.docx';
            } else if (urlPath.includes('researcher')) {
                filename = 'researcher.docx';
            } else if (urlPath.includes('chapter')) {
                const match = urlPath.match(/chapter(\d+)/);
                if (match) filename = `chapter_${match[1]}.docx`;
            }
        }
        
        a.download = filename;
        document.body.appendChild(a);
        a.click();
        window.URL.revokeObjectURL(url);
        document.body.removeChild(a);
        
        console.log('[Download] Success');
    } catch (err) {
        console.error('[Download] Failed:', err);
        alert(`การสร้างเอกสารล้มเหลว: ${err.message}`);
    } finally {
        hideLoader();
    }
}

// === ฟังก์ชันกดบันทึกข้อมูลใน Iframe ทันที ===
function saveIframeForm() {
    const iframe = document.getElementById('content-iframe');
    if (!iframe) {
        console.log('[parent] no iframe, nothing to save');
        return;
    }
    
    try {
        const iframeWin = iframe.contentWindow;
        const iframeDoc = iframe.contentDocument || iframeWin.document;
        
        const saveBtn = iframeDoc.querySelector('button[type="submit"][value="save"]') || 
                       iframeDoc.querySelector('button[type="submit"]') ||
                       iframeDoc.getElementById('create-document');
                       
        if (saveBtn) {
            console.log('[parent] Action button found, clicking now:', saveBtn);
            
            // แสดง Loading (จะถูกปิดเมื่อ iframe.onload ทำงาน)
            showLoader("กำลังบันทึกข้อมูล โปรดรอสักครู่...");
            
            // เอฟเฟกต์กะพริบที่ปุ่ม
            const fab = document.getElementById('btn-save-fab');
            if (fab) {
                fab.style.transform = 'scale(0.9)';
                setTimeout(() => fab.style.transform = 'scale(1.1)', 100);
                setTimeout(() => fab.style.transform = 'scale(1)', 200);
            }
            
            saveBtn.click();
        } else {
            console.warn('[parent] No save button found in iframe');
            scrollToCreateDoc();
        }
    } catch (e) {
        console.error('[parent] Cannot access iframe for saving:', e);
        alert("ไม่สามารถบันทึกข้อมูลได้ในขณะนี้");
        hideLoader();
    }
}

// Attach Event Handler (รันครั้งเดียว)
if (!window.fabHandlersAttached) {
    const attachFabHandlers = () => {
            const scrollBtn = document.getElementById('btn-scroll-bottom');
            if (scrollBtn) {
                const newScrollBtn = scrollBtn.cloneNode(true);
                scrollBtn.parentNode.replaceChild(newScrollBtn, scrollBtn);
                newScrollBtn.addEventListener('click', (e) => {
                    e.preventDefault();
                    scrollToCreateDoc();
                });
                console.log('FAB Scroll Bottom attached');
            }

            const saveBtn = document.getElementById('btn-save-fab');
            if (saveBtn) {
                const newSaveBtn = saveBtn.cloneNode(true);
                saveBtn.parentNode.replaceChild(newSaveBtn, saveBtn);
                newSaveBtn.addEventListener('click', (e) => {
                    e.preventDefault();
                    saveIframeForm();
                });
                console.log('FAB Save attached');
            }
    };

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', attachFabHandlers);
    } else {
        attachFabHandlers();
    }
    window.fabHandlersAttached = true;
}