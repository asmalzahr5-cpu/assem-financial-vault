from flask import Flask, render_template_string, request, jsonify
import sqlite3
from datetime import datetime

app = Flask(__name__)
app.secret_key = "assem_zaher_ultimate_financial_2027"

DB_NAME = "assem_master_vault_2027.db"

DEFAULT_DAYS = [
    ('السبت', 70, 0, 0, 0, 'بيش', 0),
    ('الأحد', 70, 0, 0, 0, 'لاحد', 0),
    ('الإثنين', 80, 0, 0, 0, 'صامطة', 0),
    ('الثلاثاء', 70, 0, 0, 0, 'نخلان', 0),
    ('الأربعاء', 100, 0, 0, 0, 'أبو عريش', 0),
    ('الخميس', 80, 0, 0, 0, 'الدرب', 0),
    ('الجمعة', 70, 0, 0, 0, 'الحقو', 0),
]

def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db():
    conn = get_db_connection()
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS files (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    file_name TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )''')
    c.execute('''CREATE TABLE IF NOT EXISTS file_records (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    file_id INTEGER NOT NULL,
                    day_name TEXT NOT NULL,
                    price REAL DEFAULT 0,
                    market_count INTEGER DEFAULT 0,
                    total_amount REAL DEFAULT 0,
                    withdrawal REAL DEFAULT 0,
                    location TEXT DEFAULT '',
                    remaining REAL DEFAULT 0,
                    FOREIGN KEY(file_id) REFERENCES files(id) ON DELETE CASCADE
                )''')
    conn.commit()

    c.execute("SELECT COUNT(*) FROM files")
    if c.fetchone()[0] == 0:
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M")
        c.execute("INSERT INTO files (file_name, created_at) VALUES (?, ?)", ("سجل الأسبوع الأول - عاصم زاهر", now_str))
        file_id = c.lastrowid
        rows = [(file_id, *d) for d in DEFAULT_DAYS]
        c.executemany("""INSERT INTO file_records
                         (file_id, day_name, price, market_count, total_amount, withdrawal, location, remaining)
                         VALUES (?, ?, ?, ?, ?, ?, ?, ?)""", rows)
        conn.commit()
    conn.close()

init_db()

HTML_TEMPLATE = """
<!DOCTYPE html>
<html dir="rtl" lang="ar">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>منظومة عاصم زاهر المالية — إصدار 2027</title>
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.0/css/all.min.css">
    <style>
        :root {
            --bg-deep: #04060d;
            --bg-glass: rgba(12, 18, 34, 0.78);
            --bg-glass-strong: rgba(10, 15, 28, 0.94);
            --cyan: #00f0ff;
            --magenta: #ff1e7a;
            --emerald: #00ff88;
            --gold: #ffd000;
            --violet: #9d4edd;
            --border-subtle: rgba(0, 240, 255, 0.22);
            --glow-cyan: 0 0 18px rgba(0, 240, 255, 0.35);
            --glow-emerald: 0 0 18px rgba(0, 255, 136, 0.35);
            --glow-magenta: 0 0 18px rgba(255, 30, 122, 0.35);
        }

        * { box-sizing: border-box; }

        body {
            margin: 0;
            padding: 0;
            min-height: 100vh;
            background:
                radial-gradient(circle at 15% 15%, rgba(0, 240, 255, 0.09), transparent 40%),
                radial-gradient(circle at 85% 20%, rgba(157, 78, 221, 0.11), transparent 45%),
                radial-gradient(circle at 50% 90%, rgba(0, 255, 136, 0.07), transparent 45%),
                var(--bg-deep);
            color: #f1f5f9;
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            display: flex;
            flex-direction: column;
            overflow-x: hidden;
        }

        /* شاشة إقلاع 2027 */
        #splash-screen {
            position: fixed;
            inset: 0;
            background: #03050a;
            display: flex;
            flex-direction: column;
            justify-content: center;
            align-items: center;
            z-index: 99999;
            transition: opacity 0.6s ease, visibility 0.6s ease;
        }
        #splash-screen.hidden {
            opacity: 0;
            visibility: hidden;
        }
        .boot-badge {
            font-size: 11px;
            letter-spacing: 3px;
            color: var(--emerald);
            background: rgba(0, 255, 136, 0.1);
            border: 1px solid rgba(0, 255, 136, 0.35);
            padding: 4px 12px;
            border-radius: 999px;
            margin-bottom: 14px;
        }
        .fancy-title {
            color: #fff;
            font-size: 26px;
            font-weight: 800;
            text-shadow: 0 0 20px rgba(0, 240, 255, 0.6);
            margin-bottom: 22px;
            text-align: center;
            padding: 0 16px;
        }
        .fancy-title span { color: var(--cyan); }
        .progress-container {
            width: 320px;
            max-width: 85vw;
            height: 8px;
            background: rgba(255, 255, 255, 0.06);
            border: 1px solid var(--border-subtle);
            border-radius: 999px;
            overflow: hidden;
        }
        #progress-bar {
            width: 0%;
            height: 100%;
            background: linear-gradient(90deg, var(--cyan), var(--violet), var(--emerald));
            transition: width 0.12s ease;
        }

        /* الهيدر */
        header {
            background: var(--bg-glass);
            backdrop-filter: blur(16px);
            border-bottom: 1px solid var(--border-subtle);
            padding: 14px 22px;
            display: flex;
            flex-wrap: wrap;
            gap: 10px;
            justify-content: space-between;
            align-items: center;
            position: sticky;
            top: 0;
            z-index: 500;
        }
        .brand-wrap {
            display: flex;
            align-items: center;
            gap: 12px;
        }
        .brand-icon {
            width: 38px;
            height: 38px;
            border-radius: 10px;
            background: linear-gradient(135deg, rgba(0,240,255,0.2), rgba(157,78,221,0.25));
            border: 1px solid var(--cyan);
            display: flex;
            align-items: center;
            justify-content: center;
            color: var(--cyan);
            box-shadow: var(--glow-cyan);
        }
        header h1 {
            margin: 0;
            font-size: 17px;
            font-weight: 700;
            color: #fff;
        }
        .status-pill {
            font-size: 12px;
            color: var(--emerald);
            background: rgba(0, 255, 136, 0.08);
            border: 1px solid rgba(0, 255, 136, 0.3);
            padding: 5px 12px;
            border-radius: 999px;
            display: inline-flex;
            align-items: center;
            gap: 6px;
        }

        .main-container {
            flex: 1;
            padding: 22px;
            max-width: 1240px;
            margin: 0 auto;
            width: 100%;
        }

        /* قائمة الملفات */
        #files-view { display: block; }
        .files-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 22px;
            padding-bottom: 12px;
            border-bottom: 1px solid rgba(148, 163, 184, 0.16);
        }
        .files-grid {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
            gap: 16px;
        }
        .file-card {
            background: var(--bg-glass);
            backdrop-filter: blur(14px);
            border: 1px solid var(--border-subtle);
            border-radius: 14px;
            padding: 20px;
            cursor: pointer;
            transition: all 0.25s ease;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
            position: relative;
        }
        .file-card:hover {
            border-color: var(--cyan);
            transform: translateY(-4px);
            box-shadow: var(--glow-cyan);
        }
        .file-card h3 {
            color: var(--gold);
            margin: 0 0 8px 0;
            font-size: 16px;
            padding-left: 26px;
        }
        .file-card p {
            color: #94a3b8;
            font-size: 12px;
            margin: 0;
        }
        .delete-file-btn {
            position: absolute;
            top: 14px;
            left: 14px;
            background: rgba(255, 30, 122, 0.12);
            border: 1px solid rgba(255, 30, 122, 0.35);
            color: var(--magenta);
            width: 30px;
            height: 30px;
            border-radius: 8px;
            cursor: pointer;
            display: inline-flex;
            align-items: center;
            justify-content: center;
            transition: 0.2s;
        }
        .delete-file-btn:hover {
            background: var(--magenta);
            color: #fff;
        }

        .fab-add {
            background: linear-gradient(135deg, rgba(0,255,136,0.2), rgba(0,240,255,0.15));
            border: 1.5px solid var(--emerald);
            color: var(--emerald);
            width: 46px;
            height: 46px;
            border-radius: 12px;
            display: inline-flex;
            align-items: center;
            justify-content: center;
            font-size: 20px;
            cursor: pointer;
            box-shadow: var(--glow-emerald);
            transition: 0.25s;
        }
        .fab-add:hover {
            background: var(--emerald);
            color: #04100a;
            transform: scale(1.05);
        }

        /* واجهة الجدول */
        #editor-view { display: none; }
        .editor-top-bar {
            display: flex;
            flex-wrap: wrap;
            justify-content: space-between;
            align-items: center;
            gap: 12px;
            margin-bottom: 18px;
        }
        .btn {
            border-radius: 10px;
            padding: 9px 16px;
            font-weight: 600;
            font-size: 13px;
            cursor: pointer;
            display: inline-flex;
            align-items: center;
            gap: 8px;
            transition: 0.2s;
            border: 1px solid transparent;
            font-family: inherit;
        }
        .btn-back {
            background: rgba(255, 30, 122, 0.1);
            border-color: rgba(255, 30, 122, 0.45);
            color: #ff6aa6;
        }
        .btn-back:hover {
            background: var(--magenta);
            color: #fff;
            box-shadow: var(--glow-magenta);
        }
        .btn-add-100 {
            background: linear-gradient(135deg, rgba(0, 240, 255, 0.18), rgba(157, 78, 221, 0.22));
            border-color: var(--cyan);
            color: var(--cyan);
            box-shadow: var(--glow-cyan);
        }
        .btn-add-100:hover {
            background: var(--cyan);
            color: #031018;
        }
        .btn-add-one {
            background: rgba(255, 208, 0, 0.12);
            border-color: rgba(255, 208, 0, 0.45);
            color: var(--gold);
        }
        .btn-add-one:hover {
            background: var(--gold);
            color: #111;
        }
        .btn-export {
            background: rgba(148, 163, 184, 0.12);
            border-color: rgba(148, 163, 184, 0.35);
            color: #e2e8f0;
        }
        .btn-export:hover {
            background: rgba(148, 163, 184, 0.25);
        }

        .summary-cards {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(190px, 1fr));
            gap: 14px;
            margin-bottom: 18px;
        }
        .card {
            background: var(--bg-glass);
            backdrop-filter: blur(14px);
            border: 1px solid var(--border-subtle);
            border-radius: 14px;
            padding: 15px;
            text-align: center;
        }
        .card h4 {
            margin: 0 0 8px 0;
            color: #94a3b8;
            font-size: 13px;
            font-weight: 600;
        }
        .card p {
            margin: 0;
            font-size: 20px;
            font-weight: 800;
            color: var(--emerald);
        }

        .toolbar-filter {
            display: flex;
            flex-wrap: wrap;
            justify-content: space-between;
            align-items: center;
            gap: 10px;
            margin-bottom: 12px;
        }
        .search-box {
            background: var(--bg-glass);
            border: 1px solid var(--border-subtle);
            border-radius: 10px;
            padding: 8px 14px;
            color: #fff;
            width: 280px;
            max-width: 100%;
            outline: none;
            font-family: inherit;
        }
        .search-box:focus {
            border-color: var(--cyan);
            box-shadow: var(--glow-cyan);
        }
        .rows-counter {
            font-size: 12px;
            color: #94a3b8;
        }

        .table-responsive {
            overflow-x: auto;
            max-height: 62vh;
            border: 1px solid var(--border-subtle);
            border-radius: 14px;
            background: var(--bg-glass-strong);
            backdrop-filter: blur(14px);
            margin-bottom: 18px;
        }
        table {
            width: 100%;
            border-collapse: collapse;
            text-align: center;
            font-size: 13px;
        }
        thead th {
            position: sticky;
            top: 0;
            z-index: 10;
            background: #0b1224;
            color: var(--cyan);
            padding: 12px 8px;
            border-bottom: 1px solid var(--border-subtle);
            border-left: 1px solid rgba(148, 163, 184, 0.12);
            white-space: nowrap;
        }
        tbody td {
            padding: 8px 6px;
            border-bottom: 1px solid rgba(148, 163, 184, 0.1);
            border-left: 1px solid rgba(148, 163, 184, 0.08);
        }
        tbody tr:hover {
            background: rgba(0, 240, 255, 0.04);
        }
        td input {
            background: rgba(4, 7, 15, 0.85);
            border: 1px solid rgba(0, 240, 255, 0.28);
            color: #fff;
            text-align: center;
            padding: 6px 8px;
            border-radius: 7px;
            font-family: inherit;
            font-size: 13px;
            outline: none;
            transition: 0.15s;
        }
        td input.num-inp { width: 82px; }
        td input.txt-inp { width: 125px; }
        td input:focus {
            border-color: var(--emerald);
            box-shadow: 0 0 0 2px rgba(0, 255, 136, 0.2);
        }
        .del-row-btn {
            background: transparent;
            border: 1px solid rgba(255, 30, 122, 0.35);
            color: #ff6aa6;
            border-radius: 6px;
            padding: 4px 8px;
            cursor: pointer;
            font-size: 12px;
        }
        .del-row-btn:hover {
            background: var(--magenta);
            color: #fff;
        }

        .save-btn {
            background: linear-gradient(135deg, rgba(0, 255, 136, 0.22), rgba(0, 240, 255, 0.18));
            border: 1.5px solid var(--emerald);
            color: var(--emerald);
            padding: 12px 30px;
            border-radius: 12px;
            font-weight: 700;
            font-size: 15px;
            cursor: pointer;
            box-shadow: var(--glow-emerald);
            transition: 0.25s;
            display: inline-flex;
            align-items: center;
            gap: 10px;
        }
        .save-btn:hover {
            background: var(--emerald);
            color: #04100a;
        }
        .save-actions-wrap {
            display: flex;
            justify-content: center;
            gap: 12px;
            flex-wrap: wrap;
            margin-top: 10px;
        }

        /* مودال إنشاء ملف */
        #newFileModal {
            position: fixed;
            inset: 0;
            background: rgba(2, 5, 12, 0.82);
            backdrop-filter: blur(8px);
            display: none;
            align-items: center;
            justify-content: center;
            z-index: 2000;
        }
        .modal-content {
            background: var(--bg-glass-strong);
            border: 1px solid var(--cyan);
            padding: 26px;
            border-radius: 16px;
            width: 340px;
            max-width: 90vw;
            text-align: center;
            box-shadow: var(--glow-cyan);
        }
        .modal-content input {
            width: 100%;
            background: #050811;
            border: 1px solid var(--border-subtle);
            color: #fff;
            padding: 11px;
            margin: 16px 0;
            border-radius: 8px;
            text-align: center;
            outline: none;
            font-family: inherit;
        }
        .modal-content input:focus { border-color: var(--cyan); }

        /* Toast إشعارات 2027 */
        #toast-box {
            position: fixed;
            bottom: 22px;
            left: 22px;
            z-index: 9999;
            display: flex;
            flex-direction: column;
            gap: 10px;
        }
        .toast {
            background: rgba(10, 18, 35, 0.95);
            border: 1px solid var(--emerald);
            color: #fff;
            padding: 12px 18px;
            border-radius: 10px;
            font-size: 13px;
            box-shadow: var(--glow-emerald);
            display: flex;
            align-items: center;
            gap: 10px;
            animation: slideUp 0.25s ease;
        }
        @keyframes slideUp {
            from { transform: translateY(15px); opacity: 0; }
            to { transform: translateY(0); opacity: 1; }
        }
    </style>
</head>
<body>

    <div id="splash-screen">
        <div class="boot-badge">CORE ENGINE V2027.1</div>
        <div class="fancy-title">النظام المالي لـ <span>عاصم زاهر</span></div>
        <div class="progress-container">
            <div id="progress-bar"></div>
        </div>
        <p id="loading-text" style="color:#94a3b8; margin-top:14px; font-size:13px;">جاري تهيئة الخزينة المحلية وقاعدة البيانات...</p>
    </div>

    <header>
        <div class="brand-wrap">
            <div class="brand-icon"><i class="fas fa-vault"></i></div>
            <h1>إدارة الحسابات والأسواق — عاصم زاهر</h1>
        </div>
        <div class="status-pill"><i class="fas fa-shield-halved"></i> حفظ محلي دائم • بدون نت</div>
    </header>

    <div class="main-container">
        <!-- واجهة الملفات -->
        <div id="files-view">
            <div class="files-header">
                <h3 style="margin:0; color:var(--gold); font-size:17px;">
                    <i class="fas fa-layer-group"></i> الملفات والجداول المحفوظة
                </h3>
                <button class="fab-add" onclick="openNewFileModal()" title="إنشاء جدول جديد">+</button>
            </div>
            <div class="files-grid" id="files-list-container"></div>
        </div>

        <!-- واجهة المحرر -->
        <div id="editor-view">
            <div class="editor-top-bar">
                <button class="btn btn-back" onclick="backToFiles()">
                    <i class="fas fa-arrow-right"></i> عودة للملفات
                </button>
                <div style="display:flex; flex-wrap:wrap; gap:8px;">
                    <button class="btn btn-add-one" onclick="addBulkRows(1)">
                        <i class="fas fa-plus"></i> إضافة خانة/سحب
                    </button>
                    <button class="btn btn-add-100" onclick="addBulkRows(100)">
                        <i class="fas fa-bolt"></i> إضافة 100 خانة سحب/إدخال دفعة واحدة
                    </button>
                    <button class="btn btn-export" onclick="exportCurrentFileJSON()">
                        <i class="fas fa-download"></i> تصدير JSON
                    </button>
                </div>
            </div>

            <h2 id="current-file-title" style="color:var(--cyan); margin:0 0 16px 0; font-size:17px;"></h2>

            <div class="summary-cards">
                <div class="card">
                    <h4>إجمالي المبلغ</h4>
                    <p id="total-sum">0.00</p>
                </div>
                <div class="card">
                    <h4>إجمالي السحبية</h4>
                    <p id="total-withdrawal" style="color: var(--magenta);">0.00</p>
                </div>
                <div class="card">
                    <h4>إجمالي الباقي</h4>
                    <p id="total-remaining" style="color: var(--cyan);">0.00</p>
                </div>
            </div>

            <div class="toolbar-filter">
                <input type="text" id="search-input" class="search-box" placeholder="بحث سريع في اليوم، السحب، أو الموقع..." oninput="filterRows()">
                <span class="rows-counter" id="rows-counter-text">عدد الصفوف: 0</span>
            </div>

            <div class="table-responsive">
                <table>
                    <thead>
                        <tr>
                            <th>#</th>
                            <th>اليوم / البيان</th>
                            <th>السعر</th>
                            <th>عدد الأسواق</th>
                            <th>المبلغ</th>
                            <th>السحبية</th>
                            <th>الموقع / السوق</th>
                            <th>الباقي</th>
                            <th>إجراء</th>
                        </tr>
                    </thead>
                    <tbody id="records-table-body"></tbody>
                </table>
            </div>

            <div class="save-actions-wrap">
                <button class="save-btn" onclick="saveCurrentFile()">
                    <i class="fas fa-floppy-disk"></i> حفظ التعديلات نهائياً في القاعدة
                </button>
            </div>
        </div>
    </div>

    <!-- نافذة إنشاء ملف جديد -->
    <div id="newFileModal">
        <div class="modal-content">
            <h3 style="color:var(--cyan); margin-top:0;">إنشاء جدول مالي جديد</h3>
            <input type="text" id="new-file-name" placeholder="مثال: سجل الأسبوع الثاني">
            <div style="display:flex; gap:10px; justify-content:center;">
                <button class="btn" onclick="createNewFile()" style="background:var(--emerald); color:#04100a;">إنشاء</button>
                <button class="btn btn-back" onclick="closeNewFileModal()">إلغاء</button>
            </div>
        </div>
    </div>

    <div id="toast-box"></div>

    <script>
        let currentActiveFileId = null;
        let currentFileName = "";
        let currentRecordsCache = [];

        function showToast(msg, isError = false) {
            const box = document.getElementById('toast-box');
            const el = document.createElement('div');
            el.className = 'toast';
            if (isError) {
                el.style.borderColor = 'var(--magenta)';
                el.style.boxShadow = 'var(--glow-magenta)';
            }
            el.innerHTML = `<i class="fas ${isError ? 'fa-circle-exclamation' : 'fa-circle-check'}" style="color:${isError ? 'var(--magenta)' : 'var(--emerald)'}"></i><span>${msg}</span>`;
            box.appendChild(el);
            setTimeout(() => {
                el.style.opacity = '0';
                el.style.transform = 'translateY(10px)';
                el.style.transition = '0.25s';
                setTimeout(() => el.remove(), 250);
            }, 2800);
        }

        // إقلاع شاشة التحميل
        (function runSplash() {
            let p = 0;
            const bar = document.getElementById('progress-bar');
            const splash = document.getElementById('splash-screen');
            const txt = document.getElementById('loading-text');
            const timer = setInterval(() => {
                p += 20;
                if (p >= 100) {
                    p = 100;
                    clearInterval(timer);
                    bar.style.width = '100%';
                    txt.innerText = "اكتمل التحميل — أهلاً بك يا عاصم زاهر";
                    setTimeout(() => splash.classList.add('hidden'), 300);
                } else {
                    bar.style.width = p + '%';
                }
            }, 90);
        })();

        async function loadFilesList() {
            const res = await fetch('/get_files');
            const files = await res.json();
            const container = document.getElementById('files-list-container');
            container.innerHTML = '';

            if (files.length === 0) {
                container.innerHTML = '<p style="color:#94a3b8;">لا توجد ملفات بعد. اضغط على (+) لإنشاء جدول جديد.</p>';
                return;
            }

            files.forEach(f => {
                const card = document.createElement('div');
                card.className = 'file-card';
                card.innerHTML = `
                    <button class="delete-file-btn" title="حذف الملف" onclick="event.stopPropagation(); deleteFile(${f.id})">
                        <i class="fas fa-trash"></i>
                    </button>
                    <div>
                        <h3><i class="fas fa-folder-open"></i> ${escapeHtml(f.file_name)}</h3>
                        <p>تاريخ الإنشاء: ${escapeHtml(f.created_at)}</p>
                    </div>
                    <div style="margin-top:16px; color:var(--emerald); font-size:12px; font-weight:700;">
                        دخول وإدارة الجدول <i class="fas fa-arrow-left"></i>
                    </div>
                `;
                card.onclick = () => openFile(f.id, f.file_name);
                container.appendChild(card);
            });
        }

        function escapeHtml(str) {
            return String(str || '').replace(/[&<>"']/g, m => ({
                '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
            }[m]));
        }

        async function deleteFile(fileId) {
            if (!confirm('هل أنت متأكد من حذف هذا الملف وجميع بياناته نهائياً؟')) return;
            const res = await fetch('/delete_file', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({file_id: fileId})
            });
            const data = await res.json();
            if (data.status === 'success') {
                showToast('تم حذف الملف بنجاح');
                loadFilesList();
            }
        }

        async function openFile(fileId, fileName) {
            currentActiveFileId = fileId;
            currentFileName = fileName;
            document.getElementById('current-file-title').innerText = "الملف الحالي: " + fileName;
            document.getElementById('files-view').style.display = 'none';
            document.getElementById('editor-view').style.display = 'block';
            document.getElementById('search-input').value = '';

            const res = await fetch(`/get_records?file_id=${fileId}`);
            const records = await res.json();
            currentRecordsCache = records;
            renderTable(records);
        }

        function backToFiles() {
            document.getElementById('editor-view').style.display = 'none';
            document.getElementById('files-view').style.display = 'block';
            loadFilesList();
        }

        function createRowElement(r, index) {
            const amount = (parseFloat(r.price) || 0) * (parseFloat(r.market_count) || 0);
            const remaining = amount - (parseFloat(r.withdrawal) || 0);
            const tr = document.createElement('tr');
            tr.dataset.recordId = r.id;
            tr.innerHTML = `
                <td class="row-num" style="color:#94a3b8;">${index + 1}</td>
                <td><input type="text" class="txt-inp inp-day" value="${escapeHtml(r.day_name)}" oninput="filterRows()"></td>
                <td><input type="number" step="any" class="num-inp inp-price" value="${r.price}" oninput="calculateRow(this)"></td>
                <td><input type="number" step="any" class="num-inp inp-count" value="${r.market_count}" oninput="calculateRow(this)"></td>
                <td class="cell-amount" style="color:var(--emerald); font-weight:700;">${amount.toFixed(2)}</td>
                <td><input type="number" step="any" class="num-inp inp-withdrawal" value="${r.withdrawal}" oninput="calculateRow(this)"></td>
                <td><input type="text" class="txt-inp inp-location" value="${escapeHtml(r.location)}" oninput="filterRows()"></td>
                <td class="cell-remaining" style="color:var(--cyan); font-weight:700;">${remaining.toFixed(2)}</td>
                <td><button class="del-row-btn" title="حذف الصف" onclick="deleteRow(this)"><i class="fas fa-xmark"></i></button></td>
            `;
            return tr;
        }

        function renderTable(records) {
            const tbody = document.getElementById('records-table-body');
            tbody.innerHTML = '';
            const frag = document.createDocumentFragment();
            records.forEach((r, idx) => frag.appendChild(createRowElement(r, idx)));
            tbody.appendChild(frag);
            refreshRowNumbers();
            updateGlobalTotals();
        }

        function refreshRowNumbers() {
            const rows = document.querySelectorAll('#records-table-body tr');
            rows.forEach((tr, i) => {
                tr.querySelector('.row-num').innerText = i + 1;
            });
            document.getElementById('rows-counter-text').innerText = `إجمالي الصفوف: ${rows.length}`;
        }

        async function addBulkRows(count) {
            if (!currentActiveFileId) return;
            const res = await fetch('/add_rows', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({file_id: currentActiveFileId, count: count})
            });
            const data = await res.json();
            if (data.status === 'success') {
                const tbody = document.getElementById('records-table-body');
                const startIdx = tbody.querySelectorAll('tr').length;
                const frag = document.createDocumentFragment();
                data.added_records.forEach((r, i) => frag.appendChild(createRowElement(r, startIdx + i)));
                tbody.appendChild(frag);
                refreshRowNumbers();
                updateGlobalTotals();
                showToast(`تمت إضافة ${count} صف/خانة بنجاح وحفظها في القاعدة`);
            }
        }

        async function deleteRow(btn) {
            const tr = btn.closest('tr');
            const recId = tr.dataset.recordId;
            const res = await fetch('/delete_record', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({record_id: recId, file_id: currentActiveFileId})
            });
            const data = await res.json();
            if (data.status === 'success') {
                tr.remove();
                refreshRowNumbers();
                updateGlobalTotals();
                showToast('تم حذف الصف');
            }
        }

        function calculateRow(element) {
            const tr = element.closest('tr');
            const price = parseFloat(tr.querySelector('.inp-price').value) || 0;
            const count = parseFloat(tr.querySelector('.inp-count').value) || 0;
            const withdrawal = parseFloat(tr.querySelector('.inp-withdrawal').value) || 0;
            const amount = price * count;
            const remaining = amount - withdrawal;

            tr.querySelector('.cell-amount').innerText = amount.toFixed(2);
            tr.querySelector('.cell-remaining').innerText = remaining.toFixed(2);
            updateGlobalTotals();
        }

        function updateGlobalTotals() {
            const rows = document.querySelectorAll('#records-table-body tr');
            let sumTotal = 0, sumWithdrawal = 0, sumRemaining = 0;

            rows.forEach(tr => {
                sumTotal += parseFloat(tr.querySelector('.cell-amount').innerText) || 0;
                sumWithdrawal += parseFloat(tr.querySelector('.inp-withdrawal').value) || 0;
                sumRemaining += parseFloat(tr.querySelector('.cell-remaining').innerText) || 0;
            });

            document.getElementById('total-sum').innerText = sumTotal.toFixed(2);
            document.getElementById('total-withdrawal').innerText = sumWithdrawal.toFixed(2);
            document.getElementById('total-remaining').innerText = sumRemaining.toFixed(2);
        }

        function filterRows() {
            const q = document.getElementById('search-input').value.trim().toLowerCase();
            const rows = document.querySelectorAll('#records-table-body tr');
            rows.forEach(tr => {
                const day = tr.querySelector('.inp-day').value.toLowerCase();
                const loc = tr.querySelector('.inp-location').value.toLowerCase();
                const w = tr.querySelector('.inp-withdrawal').value.toLowerCase();
                const match = !q || day.includes(q) || loc.includes(q) || w.includes(q);
                tr.style.display = match ? '' : 'none';
            });
        }

        async function saveCurrentFile() {
            const rows = document.querySelectorAll('#records-table-body tr');
            const recordsData = [];

            rows.forEach(tr => {
                recordsData.push({
                    id: parseInt(tr.dataset.recordId),
                    day_name: tr.querySelector('.inp-day').value.trim() || 'بند/سحب',
                    price: parseFloat(tr.querySelector('.inp-price').value) || 0,
                    market_count: parseFloat(tr.querySelector('.inp-count').value) || 0,
                    withdrawal: parseFloat(tr.querySelector('.inp-withdrawal').value) || 0,
                    location: tr.querySelector('.inp-location').value
                });
            });

            const res = await fetch('/save_records', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({file_id: currentActiveFileId, records: recordsData})
            });
            const result = await res.json();
            if (result.status === 'success') {
                showToast('تم حفظ جميع التعديلات والسحبيات نهائياً في قاعدة البيانات');
            }
        }

        function exportCurrentFileJSON() {
            const rows = document.querySelectorAll('#records-table-body tr');
            const exportRows = [];
            rows.forEach((tr, idx) => {
                exportRows.push({
                    index: idx + 1,
                    day_name: tr.querySelector('.inp-day').value,
                    price: parseFloat(tr.querySelector('.inp-price').value) || 0,
                    market_count: parseFloat(tr.querySelector('.inp-count').value) || 0,
                    total_amount: parseFloat(tr.querySelector('.cell-amount').innerText) || 0,
                    withdrawal: parseFloat(tr.querySelector('.inp-withdrawal').value) || 0,
                    location: tr.querySelector('.inp-location').value,
                    remaining: parseFloat(tr.querySelector('.cell-remaining').innerText) || 0
                });
            });
            const blob = new Blob([JSON.stringify({file_name: currentFileName, exported_at: new Date().toISOString(), records: exportRows}, null, 2)], {type: 'application/json'});
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `${currentFileName || 'financial_vault'}.json`;
            a.click();
            URL.revokeObjectURL(url);
            showToast('تم تصدير النسخة الاحتياطية JSON');
        }

        function openNewFileModal() {
            document.getElementById('newFileModal').style.display = 'flex';
            setTimeout(() => document.getElementById('new-file-name').focus(), 50);
        }
        function closeNewFileModal() { document.getElementById('newFileModal').style.display = 'none'; }

        async function createNewFile() {
            const nameInput = document.getElementById('new-file-name');
            const fileName = nameInput.value.trim();
            if (!fileName) { showToast('الرجاء إدخال اسم الملف', true); return; }

            const res = await fetch('/create_file', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({file_name: fileName})
            });
            const result = await res.json();
            if (result.status === 'success') {
                nameInput.value = '';
                closeNewFileModal();
                loadFilesList();
                showToast('تم إنشاء الملف الجديد بنجاح');
            }
        }

        window.onload = loadFilesList;
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/get_files')
def get_files():
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("SELECT id, file_name, created_at FROM files ORDER BY id DESC")
    rows = c.fetchall()
    conn.close()
    return jsonify([{"id": r[0], "file_name": r[1], "created_at": r[2]} for r in rows])

@app.route('/create_file', methods=['POST'])
def create_file():
    data = request.get_json()
    file_name = (data.get('file_name') or '').strip()
    if not file_name:
        return jsonify({"status": "error", "message": "اسم الملف مطلوب"}), 400

    created_at = datetime.now().strftime("%Y-%m-%d %H:%M")
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("INSERT INTO files (file_name, created_at) VALUES (?, ?)", (file_name, created_at))
    file_id = c.lastrowid

    rows = [(file_id, *d) for d in DEFAULT_DAYS]
    c.executemany("""INSERT INTO file_records
                     (file_id, day_name, price, market_count, total_amount, withdrawal, location, remaining)
                     VALUES (?, ?, ?, ?, ?, ?, ?, ?)""", rows)
    conn.commit()
    conn.close()
    return jsonify({"status": "success", "file_id": file_id})

@app.route('/delete_file', methods=['POST'])
def delete_file():
    data = request.get_json()
    file_id = data.get('file_id')
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("DELETE FROM files WHERE id = ?", (file_id,))
    conn.commit()
    conn.close()
    return jsonify({"status": "success"})

@app.route('/get_records')
def get_records():
    file_id = request.args.get('file_id')
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("""SELECT id, day_name, price, market_count, total_amount, withdrawal, location, remaining
                 FROM file_records WHERE file_id = ? ORDER BY id ASC""", (file_id,))
    rows = c.fetchall()
    conn.close()

    return jsonify([{
        "id": r[0],
        "day_name": r[1],
        "price": r[2],
        "market_count": r[3],
        "total_amount": r[4],
        "withdrawal": r[5],
        "location": r[6],
        "remaining": r[7]
    } for r in rows])

@app.route('/add_rows', methods=['POST'])
def add_rows():
    data = request.get_json()
    file_id = data.get('file_id')
    count = int(data.get('count', 1))
    count = max(1, min(count, 500))

    conn = get_db_connection()
    c = conn.cursor()

    c.execute("SELECT COUNT(*) FROM file_records WHERE file_id = ?", (file_id,))
    current_count = c.fetchone()[0]

    added = []
    for i in range(count):
        label = f"سحب / بند #{current_count + i + 1}"
        c.execute("""INSERT INTO file_records
                     (file_id, day_name, price, market_count, total_amount, withdrawal, location, remaining)
                     VALUES (?, ?, 0, 0, 0, 0, '', 0)""", (file_id, label))
        added.append({
            "id": c.lastrowid,
            "day_name": label,
            "price": 0,
            "market_count": 0,
            "total_amount": 0,
            "withdrawal": 0,
            "location": "",
            "remaining": 0
        })

    conn.commit()
    conn.close()
    return jsonify({"status": "success", "added_records": added})

@app.route('/delete_record', methods=['POST'])
def delete_record():
    data = request.get_json()
    rec_id = data.get('record_id')
    file_id = data.get('file_id')
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("DELETE FROM file_records WHERE id = ? AND file_id = ?", (rec_id, file_id))
    conn.commit()
    conn.close()
    return jsonify({"status": "success"})

@app.route('/save_records', methods=['POST'])
def save_records():
    req_data = request.get_json()
    file_id = req_data.get('file_id')
    records = req_data.get('records', [])

    conn = get_db_connection()
    c = conn.cursor()

    for item in records:
        day_name = str(item.get('day_name') or 'بند/سحب')
        p = float(item.get('price') or 0)
        cnt = float(item.get('market_count') or 0)
        w = float(item.get('withdrawal') or 0)
        loc = str(item.get('location') or '')
        tot = p * cnt
        rem = tot - w

        c.execute("""UPDATE file_records
                     SET day_name = ?, price = ?, market_count = ?, total_amount = ?, withdrawal = ?, location = ?, remaining = ?
                     WHERE id = ? AND file_id = ?""",
                  (day_name, p, cnt, tot, w, loc, rem, item.get('id'), file_id))

    conn.commit()
    conn.close()
    return jsonify({"status": "success"})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)

